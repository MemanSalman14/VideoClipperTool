"""
Main entry point for the automated video clipping system.

This script processes videos and their transcripts to automatically generate
short clips based on LLM-analyzed important segments.
"""
import os
import sys
import argparse
import yaml
from pathlib import Path
from typing import List, Dict
from dotenv import load_dotenv

# Add src to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.transcript.parser import parse_transcript_file, get_full_transcript_text
from src.transcript.validator import validate_transcript_segments
from src.video.clipper import select_and_adjust_clips, validate_clips
from src.video.ffmpeg_wrapper import trim_video, check_ffmpeg_installed, get_video_duration

# Load environment variables
load_dotenv()


def load_config(config_path: str = "config/config.yaml") -> Dict:
    """Load configuration from YAML file."""
    try:
        with open(config_path, 'r') as f:
            config = yaml.safe_load(f)
        return config
    except FileNotFoundError:
        print(f"⚠️  Config file not found: {config_path}")
        print("Using default configuration...")
        return get_default_config()
    except Exception as e:
        print(f"❌ Error loading config: {e}")
        sys.exit(1)


def get_default_config() -> Dict:
    """Return default configuration."""
    return {
        'clip_duration': {'min': 30, 'max': 40, 'target': 35},
        'clips_per_video': 4,
        'paths': {
            'input_videos': 'input_videos',
            'input_transcripts': 'input_videos',
            'output_clips': 'output_clips'
        },
        'ffmpeg': {
            'codec': 'libx264',
            'preset': 'fast',
            'crf': 23,
            'audio_codec': 'aac'
        },
        'processing': {'batch_size': 5, 'parallel': False, 'dry_run': False}
    }


def find_transcript_for_video(video_path: str, transcript_dir: str) -> str:
    """Find the corresponding transcript file for a video."""
    video_name = Path(video_path).stem
    
    # Try common extensions
    for ext in ['.json', '.txt']:
        transcript_path = os.path.join(transcript_dir, f"{video_name}{ext}")
        if os.path.exists(transcript_path):
            return transcript_path
    
    raise FileNotFoundError(f"No transcript found for video: {video_name}")


def process_single_video(video_path: str, config: Dict, 
                        dry_run: bool = False) -> Dict:
    """
    Process a single video: select and generate clips.
    
    Returns:
        Dictionary with processing results and statistics
    """
    video_name = Path(video_path).stem
    print(f"\n{'='*60}")
    print(f"🎬 Processing: {video_name}")
    print(f"{'='*60}")
    
    try:
        # 1. Find and parse transcript
        transcript_path = find_transcript_for_video(
            video_path, 
            config['paths']['input_transcripts']
        )
        print(f"📄 Transcript: {os.path.basename(transcript_path)}")
        
        transcript_segments = parse_transcript_file(transcript_path)
        print(f"✓ Parsed {len(transcript_segments)} transcript segments")
        
        # 2. Validate transcript
        validate_transcript_segments(transcript_segments)
        print(f"✓ Transcript validation passed")
        
        # 3. Select clips evenly distributed across the video
        print(f"✂️  Selecting clips from transcript...")
        
        total_duration = transcript_segments[-1]['end']
        clips_count = config['clips_per_video']
        target_duration = config['clip_duration']['target']
        
        # Evenly distribute clips across the video
        segment_length = total_duration / clips_count
        selected_clips = []
        
        for i in range(clips_count):
            start = i * segment_length
            end = min(start + target_duration, (i + 1) * segment_length, total_duration)
            selected_clips.append({
                'start': start,
                'end': end,
                'reason': f'Segment {i+1} of {clips_count}',
                'summary': f'Clip from {start:.1f}s to {end:.1f}s'
            })
        
        print(f"✓ Selected {len(selected_clips)} evenly distributed segments")
        
        # 4. Adjust clip durations (if needed)
        print(f"⚙️  Finalizing clip selections...")
        
        # Use clips from LLM directly if they're already adjusted
        if selected_clips and all('duration' in clip for clip in selected_clips):
            valid_clips = selected_clips
        else:
            # Fallback: use the old adjustment method
            adjusted_clips = select_and_adjust_clips(
                selected_clips,
                transcript_segments,
                min_duration=config['clip_duration']['min'],
                max_duration=config['clip_duration']['max'],
                target_duration=config['clip_duration']['target']
            )
            valid_clips = validate_clips(adjusted_clips, transcript_segments)
        
        print(f"✓ {len(valid_clips)} clips ready for generation")
        
        # 5. Generate video clips
        output_dir = config['paths']['output_clips']
        os.makedirs(output_dir, exist_ok=True)
        
        generated_clips = []
        
        for clip in valid_clips:
            clip_number = clip.get('clip_number', valid_clips.index(clip) + 1)
            clip_filename = f"{video_name}_clip_{clip_number}.mp4"
            clip_output_path = os.path.join(output_dir, clip_filename)
            
            print(f"\n  📹 Clip {clip_number}/{len(valid_clips)}:")
            print(f"     Time: {clip['start']:.1f}s - {clip['end']:.1f}s ({clip['duration']:.1f}s)")
            
            # Show reason if available
            if 'reason' in clip:
                print(f"     💡 {clip['reason'][:70]}...")
            elif 'summary' in clip:
                print(f"     💡 {clip['summary'][:70]}...")
            
            if not dry_run:
                try:
                    trim_video(
                        video_path,
                        clip_output_path,
                        clip['start'],
                        clip['end'],
                        codec=config['ffmpeg']['codec'],
                        preset=config['ffmpeg']['preset'],
                        crf=config['ffmpeg']['crf'],
                        audio_codec=config['ffmpeg']['audio_codec']
                    )
                    print(f"     ✓ Saved: {clip_filename}")
                    generated_clips.append(clip_output_path)
                except Exception as e:
                    print(f"     ❌ Failed: {str(e)}")
            else:
                print(f"     [DRY RUN] Would save: {clip_filename}")
                generated_clips.append(clip_output_path)
        
        print(f"\n✅ Completed: {video_name}")
        print(f"   Generated {len(generated_clips)} clips")
        
        return {
            'success': True,
            'video': video_name,
            'clips_generated': len(generated_clips),
            'clips': generated_clips
        }
        
    except FileNotFoundError as e:
        print(f"❌ Error: {str(e)}")
        return {'success': False, 'video': video_name, 'error': str(e)}
    except Exception as e:
        print(f"❌ Error processing {video_name}: {str(e)}")
        import traceback
        traceback.print_exc()
        return {'success': False, 'video': video_name, 'error': str(e)}


def find_video_files(directory: str) -> List[str]:
    """Find all video files in a directory."""
    video_extensions = ['.mp4', '.avi', '.mov', '.mkv', '.flv', '.wmv']
    video_files = []
    
    if not os.path.exists(directory):
        print(f"⚠️  Directory not found: {directory}")
        return []
    
    for file in os.listdir(directory):
        if any(file.lower().endswith(ext) for ext in video_extensions):
            video_files.append(os.path.join(directory, file))
    
    return sorted(video_files)


def main():
    """Main execution function."""
    parser = argparse.ArgumentParser(
        description='Automated Video Clipping System',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Process all videos in input_videos directory
  python src/main.py
  
  # Process a specific video
  python src/main.py --video input_videos/video1.mp4
  
  # Dry run (no actual video processing)
  python src/main.py --dry-run
  
  # Use custom config
  python src/main.py --config config/custom.yaml
        """
    )
    
    parser.add_argument('--video', type=str, help='Process a specific video file')
    parser.add_argument('--config', type=str, default='config/config.yaml', 
                       help='Path to config file (default: config/config.yaml)')
    parser.add_argument('--dry-run', action='store_true', 
                       help='Test run without generating clips')
    parser.add_argument('--clips', type=int, help='Number of clips per video (overrides config)')
    
    args = parser.parse_args()
    
    print("🎥 Automated Video Clipping System")
    print("=" * 60)
    
    # Load configuration
    config = load_config(args.config)
    
    # Override config with command line arguments
    if args.dry_run:
        config['processing']['dry_run'] = True
    if args.clips:
        config['clips_per_video'] = args.clips
    
    # Check FFmpeg
    if not check_ffmpeg_installed():
        print("❌ FFmpeg is not installed or not in PATH")
        print("   Please install FFmpeg: https://ffmpeg.org/download.html")
        sys.exit(1)
    print("✓ FFmpeg found")
    
    # Find videos to process
    if args.video:
        if not os.path.exists(args.video):
            print(f"❌ Video file not found: {args.video}")
            sys.exit(1)
        video_files = [args.video]
    else:
        video_files = find_video_files(config['paths']['input_videos'])
        if not video_files:
            print(f"\n⚠️  No video files found in: {config['paths']['input_videos']}")
            print("\nPlease:")
            print(f"1. Create the directory: {config['paths']['input_videos']}")
            print("2. Add your video files (.mp4, .avi, .mov, etc.)")
            print("3. Add corresponding transcript files (.json)")
            sys.exit(1)
    
    print(f"\n📁 Found {len(video_files)} video(s) to process")
    
    if config['processing']['dry_run']:
        print("⚠️  DRY RUN MODE - No clips will be generated\n")
    
    # Process videos
    results = []
    for i, video_path in enumerate(video_files, 1):
        print(f"\n[{i}/{len(video_files)}]")
        result = process_single_video(
            video_path, 
            config,
            dry_run=config['processing']['dry_run']
        )
        results.append(result)
    
    # Summary
    print(f"\n{'='*60}")
    print("📊 PROCESSING SUMMARY")
    print(f"{'='*60}")
    
    successful = [r for r in results if r['success']]
    failed = [r for r in results if not r['success']]
    total_clips = sum(r.get('clips_generated', 0) for r in successful)
    
    print(f"✓ Successfully processed: {len(successful)}/{len(results)} videos")
    print(f"📹 Total clips generated: {total_clips}")
    
    if failed:
        print(f"\n❌ Failed: {len(failed)} video(s)")
        for r in failed:
            print(f"   - {r['video']}: {r.get('error', 'Unknown error')}")
    
    print(f"\n💾 Output directory: {config['paths']['output_clips']}")
    print("Done! 🎉\n")


if __name__ == "__main__":
    main()