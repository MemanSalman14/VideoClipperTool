"""
FFmpeg wrapper module for video trimming operations.
"""
import subprocess
import os
import shutil
from typing import Optional


def check_ffmpeg_installed() -> bool:
    """
    Check if FFmpeg is installed and accessible.
    
    Returns:
        True if FFmpeg is available, False otherwise
    """
    return shutil.which('ffmpeg') is not None


def format_timestamp(seconds: float) -> str:
    """
    Convert seconds to FFmpeg timestamp format (HH:MM:SS.mmm).
    
    Args:
        seconds: Time in seconds
        
    Returns:
        Formatted timestamp string (still uses HH:MM:SS.mmm for FFmpeg compatibility)
    """
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = seconds % 60
    return f"{hours:02d}:{minutes:02d}:{secs:06.3f}"

def format_timestamp_display(seconds: float) -> str:
    """
    Convert seconds to display timestamp format (HH:MM:SS:MS).
    
    Args:
        seconds: Time in seconds
        
    Returns:
        Formatted timestamp string for display
    """
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    centiseconds = round((seconds % 1) * 100)
    return f"{hours:02d}:{minutes:02d}:{secs:02d}:{centiseconds:02d}"


def trim_video(input_file: str, output_file: str, start_time: float, end_time: float,
              codec: str = 'libx264', preset: str = 'fast', crf: int = 23,
              audio_codec: str = 'aac', fade_duration: float = 0.0) -> bool:
    """
    Trim a video file using FFmpeg.
    
    Args:
        input_file: Path to input video file
        output_file: Path to output video file
        start_time: Start time in seconds
        end_time: End time in seconds
        codec: Video codec (default: libx264)
        preset: Encoding preset (default: fast)
        crf: Constant Rate Factor for quality (default: 23, range 0-51, lower is better)
        audio_codec: Audio codec (default: aac)
        fade_duration: Duration of fade in/out effects in seconds (default: 0.0 = no fade)
        
    Returns:
        True if successful, False otherwise
        
    Raises:
        FileNotFoundError: If input file doesn't exist
        RuntimeError: If FFmpeg is not installed or encoding fails
    """
    # Validate input file
    if not os.path.exists(input_file):
        raise FileNotFoundError(f"Input video file not found: {input_file}")
    
    # Check FFmpeg
    if not check_ffmpeg_installed():
        raise RuntimeError("FFmpeg is not installed or not in PATH. Please install FFmpeg.")
    
    # Ensure output directory exists
    output_dir = os.path.dirname(output_file)
    if output_dir and not os.path.exists(output_dir):
        os.makedirs(output_dir, exist_ok=True)
    
    # Calculate duration
    duration = end_time - start_time
    
    # Format timestamps
    start_ts = format_timestamp(start_time)
    
    # Build filter for fade effects if requested
    video_filters = []
    audio_filters = []
    
    if fade_duration > 0:
        # Video fade in at start
        video_filters.append(f'fade=t=in:st=0:d={fade_duration}')
        # Video fade out at end
        fade_out_start = duration - fade_duration
        video_filters.append(f'fade=t=out:st={fade_out_start}:d={fade_duration}')
        
        # Audio fade in at start
        audio_filters.append(f'afade=t=in:st=0:d={fade_duration}')
        # Audio fade out at end
        audio_filters.append(f'afade=t=out:st={fade_out_start}:d={fade_duration}')
    
    # Build FFmpeg command
    # Using -ss before -i for faster seeking, and -t for duration
    command = [
        'ffmpeg',
        '-y',  # Overwrite output file if exists
        '-ss', start_ts,  # Seek to start position (before input for speed)
        '-i', input_file,  # Input file
        '-t', str(duration),  # Duration to encode
    ]
    
    # Add video filters if any
    if video_filters:
        command.extend(['-vf', ','.join(video_filters)])
    
    command.extend([
        '-c:v', codec,  # Video codec
        '-preset', preset,  # Encoding preset
        '-crf', str(crf),  # Quality setting
    ])
    
    # Add audio filters if any
    if audio_filters:
        command.extend(['-af', ','.join(audio_filters)])
    
    command.extend([
        '-c:a', audio_codec,  # Audio codec
        '-avoid_negative_ts', 'make_zero',  # Fix timestamp issues
        output_file
    ])
    
    try:
        # Run FFmpeg command
        result = subprocess.run(
            command,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            check=True,
            text=True
        )
        
        # Verify output file was created
        if not os.path.exists(output_file):
            raise RuntimeError("FFmpeg completed but output file was not created")
        
        return True
    
    except subprocess.CalledProcessError as e:
        error_msg = f"FFmpeg failed: {e.stderr}"
        raise RuntimeError(error_msg)
    except Exception as e:
        raise RuntimeError(f"Video trimming failed: {str(e)}")


def get_video_duration(video_file: str) -> Optional[float]:
    """
    Get the duration of a video file using ffprobe.
    
    Args:
        video_file: Path to video file
        
    Returns:
        Duration in seconds, or None if failed
    """
    if not os.path.exists(video_file):
        return None
    
    try:
        command = [
            'ffprobe',
            '-v', 'error',
            '-show_entries', 'format=duration',
            '-of', 'default=noprint_wrappers=1:nokey=1',
            video_file
        ]
        
        result = subprocess.run(
            command,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            check=True,
            text=True
        )
        
        return float(result.stdout.strip())
    
    except:
        return None