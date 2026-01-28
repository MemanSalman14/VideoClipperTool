"""
Streamlit Web Interface for Automated Video Clipping System

A user-friendly web interface for processing videos and generating clips.
"""

import streamlit as st
import os
import sys
import yaml
import json
import shutil
from pathlib import Path
from typing import Dict, List
from dotenv import load_dotenv
import time

# Add src to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.video.clipper import select_and_adjust_clips, validate_clips
from src.video.ffmpeg_wrapper import trim_video, check_ffmpeg_installed, get_video_duration
from src.video.background_composer import add_background_to_video, create_solid_background

# Load environment variables
load_dotenv()

# Page configuration
st.set_page_config(
    page_title="Chapter Circle",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Load custom CSS
def load_css():
    """Load CSS from external file."""
    css_file = os.path.join(os.path.dirname(__file__), "styles.css")
    if os.path.exists(css_file):
        with open(css_file) as f:
            st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

load_css()

# Initialize session state
if 'processing_complete' not in st.session_state:
    st.session_state.processing_complete = False
if 'results' not in st.session_state:
    st.session_state.results = None
if 'analysis_data' not in st.session_state:
    st.session_state.analysis_data = None
if 'manual_timestamps' not in st.session_state:
    st.session_state.manual_timestamps = []
if 'clip_mode' not in st.session_state:
    st.session_state.clip_mode = "Auto"


def load_config():
    """Load configuration from YAML file."""
    config_path = "config/config.yaml"
    try:
        with open(config_path, 'r') as f:
            return yaml.safe_load(f)
    except FileNotFoundError:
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
            }
        }


def save_uploaded_file(uploaded_file, directory):
    """Save uploaded file to directory."""
    os.makedirs(directory, exist_ok=True)
    file_path = os.path.join(directory, uploaded_file.name)
    with open(file_path, 'wb') as f:
        f.write(uploaded_file.getbuffer())
    return file_path


def process_video_ui(video_path: str, config: Dict, background_image: str = None):
    """Process a single video with UI updates."""
    video_name = Path(video_path).stem
    
    results = {
        'success': False,
        'video': video_name,
        'clips': [],
        'error': None
    }
    
    progress_bar = st.progress(0)
    status_text = st.empty()
    
    try:
        # Step 1: Get video duration
        status_text.text("📹 Analyzing video...")
        progress_bar.progress(20)
        total_duration = get_video_duration(video_path)
        st.success(f"✓ Video duration: {total_duration:.1f}s")
        
        # Step 2: Select clips
        status_text.text("✂️ Selecting clips...")
        progress_bar.progress(40)
        
        # Use manual timestamps
        if config.get('manual_timestamps') and len(config['manual_timestamps']) > 0:
            selected_clips = []
            for i, ts in enumerate(config['manual_timestamps']):
                start = ts['start']
                end = ts['end']
                # Validate timestamps
                if start >= end:
                    st.warning(f"⚠️ Skipping clip {i+1}: Start time must be before end time")
                    continue
                if end > total_duration:
                    st.warning(f"⚠️ Clip {i+1}: End time exceeds video duration, adjusting to {total_duration:.1f}s")
                    end = total_duration
                if start >= total_duration:
                    st.warning(f"⚠️ Skipping clip {i+1}: Start time exceeds video duration")
                    continue
                
                selected_clips.append({
                    'start': start,
                    'end': end,
                    'reason': f'Manual clip {i+1}',
                    'summary': f'Custom clip from {start:.1f}s to {end:.1f}s'
                })
            
            if len(selected_clips) == 0:
                st.error("❌ No valid clips to process. Please add timestamps in the sidebar.")
                return {'success': False, 'video': video_name, 'clips': [], 'error': 'No valid timestamps provided'}
            
            st.success(f"✓ Using {len(selected_clips)} manual timestamps")
        else:
            st.error("❌ No timestamps provided. Please add timestamps in the sidebar.")
            return {'success': False, 'video': video_name, 'clips': [], 'error': 'No timestamps provided'}
        
        # Step 3: Validate clips
        status_text.text("⚙️ Validating clips...")
        progress_bar.progress(50)
        
        # Add duration to clips if not present
        valid_clips = []
        for clip in selected_clips:
            if 'duration' not in clip:
                clip['duration'] = clip['end'] - clip['start']
            # Add clip number if not present
            if 'clip_number' not in clip:
                clip['clip_number'] = selected_clips.index(clip) + 1
            valid_clips.append(clip)
        
        st.success(f"✓ {len(valid_clips)} clips ready for generation")
        
        # Step 5: Generate video clips
        output_dir = config['paths']['output_clips']
        os.makedirs(output_dir, exist_ok=True)
        
        generated_clips = []
        
        for idx, clip in enumerate(valid_clips):
            clip_number = clip.get('clip_number', idx + 1)
            clip_filename = f"{video_name}_clip_{clip_number}.mp4"
            clip_output_path = os.path.join(output_dir, clip_filename)
            
            status_text.text(f"🎬 Generating clip {clip_number}/{len(valid_clips)}...")
            progress_bar.progress(50 + (idx + 1) * (40 // len(valid_clips)))
            
            try:
                # First, trim the video
                temp_clip_path = clip_output_path.replace('.mp4', '_temp.mp4') if background_image else clip_output_path
                
                trim_video(
                    video_path,
                    temp_clip_path,
                    clip['start'],
                    clip['end'],
                    codec=config['ffmpeg']['codec'],
                    preset=config['ffmpeg']['preset'],
                    crf=config['ffmpeg']['crf'],
                    audio_codec=config['ffmpeg']['audio_codec'],
                    fade_duration=config.get('fade_duration', 0.0)
                )
                
                # If background is provided, add it
                if background_image and os.path.exists(background_image):
                    status_text.text(f"🎨 Adding background to clip {clip_number}/{len(valid_clips)}...")
                    try:
                        add_background_to_video(
                            input_video=temp_clip_path,
                            output_video=clip_output_path,
                            background_image=background_image,
                            target_width=config.get('output_width', 1080),
                            target_height=config.get('output_height', 1920),
                            video_position=config.get('video_position', 'center'),
                            video_scale=config.get('video_scale', 0.9),
                            top_line1_text=config.get('top_line1_text', ''),
                            top_line2_text=config.get('top_line2_text', ''),
                            bottom_text=config.get('bottom_text', ''),
                            top_line1_color=config.get('top_line1_color', '#FFFFFF'),
                            top_line1_font_size=config.get('top_line1_font_size', 150),
                            top_line1_font=config.get('top_line1_font', 'Georgia-Bold'),
                            top_line2_color=config.get('top_line2_color', '#FFFFFF'),
                            top_line2_font_size=config.get('top_line2_font_size', 44),
                            top_line2_font=config.get('top_line2_font', 'Georgia'),
                            bottom_text_color=config.get('bottom_text_color', '#FFFFFF'),
                            bottom_font_size=config.get('bottom_font_size', 50),
                            bottom_font=config.get('bottom_font', 'Arial')
                        )
                        # Remove temp file
                        if os.path.exists(temp_clip_path):
                            os.remove(temp_clip_path)
                    except Exception as bg_error:
                        st.warning(f"⚠️ Background composition failed for clip {clip_number}, using original: {str(bg_error)}")
                        # If background fails, rename temp to final
                        if os.path.exists(temp_clip_path):
                            shutil.move(temp_clip_path, clip_output_path)
                
                generated_clips.append({
                    'path': clip_output_path,
                    'filename': clip_filename,
                    'clip_number': clip_number,
                    'start': clip['start'],
                    'end': clip['end'],
                    'duration': clip['duration'],
                    'reason': clip.get('reason', ''),
                })
            except Exception as e:
                st.error(f"❌ Failed to generate clip {clip_number}: {str(e)}")
        
        progress_bar.progress(100)
        status_text.text("✅ Processing complete!")
        
        results['success'] = True
        results['clips'] = generated_clips
        
        # Load analysis data
        analysis_file = os.path.join(output_dir, f"{video_name}_analysis.json")
        if os.path.exists(analysis_file):
            with open(analysis_file, 'r', encoding='utf-8') as f:
                results['analysis'] = json.load(f)
        
        return results
        
    except Exception as e:
        st.error(f"❌ Error: {str(e)}")
        results['error'] = str(e)
        return results


def main():
    """Main Streamlit application."""
    
    # Header with logo
    logo_path = "logo.png"
    if os.path.exists(logo_path):
        # Center-aligned logo and title
        st.markdown("""
        <div style="display: flex; justify-content: center; align-items: center; gap: 1.5rem; margin-bottom: 1rem;">
            <img src="data:image/png;base64,{}" style="height: 100px;">
            <div class="main-header-with-logo">CHAPTER CIRCLE</div>
        </div>
        """.format(__import__('base64').b64encode(open(logo_path, 'rb').read()).decode()), unsafe_allow_html=True)
        st.markdown('<div class="sub-header">Identify and export video highlights</div>', unsafe_allow_html=True)
    else:
        st.markdown('<div class="main-header">Chapter Circle</div>', unsafe_allow_html=True)
        st.markdown('<div class="sub-header">Identify and export video highlights</div>', unsafe_allow_html=True)
    
    # Sidebar - Configuration
    with st.sidebar:
        # Clip Settings
        st.subheader("✂️ Clip Settings")
        
        st.info("💡 Add custom timestamps for each clip you want to create")
        
        # Manual timestamp input
        st.markdown("**Add Timestamps** (format: HH:MM:SS:MS or MM:SS or seconds)")
        
        col_add1, col_add2, col_add3 = st.columns([2, 2, 1])
        with col_add1:
            new_start = st.text_input("Start time", placeholder="00:00:30:00 or 0:30 or 30", key="new_start")
        with col_add2:
            new_end = st.text_input("End time", placeholder="00:01:05:00 or 1:05 or 65", key="new_end")
        with col_add3:
            st.write("")  # Spacing
            if st.button("➕ Add", use_container_width=True):
                try:
                    # Parse time inputs
                    def parse_time(time_str):
                        if ':' in time_str:
                            parts = time_str.split(':')
                            if len(parts) == 4:  # HH:MM:SS:MS
                                return int(parts[0]) * 3600 + int(parts[1]) * 60 + int(parts[2]) + int(parts[3]) / 100
                            elif len(parts) == 3:  # HH:MM:SS
                                return int(parts[0]) * 3600 + int(parts[1]) * 60 + float(parts[2])
                            elif len(parts) == 2:  # MM:SS
                                return int(parts[0]) * 60 + float(parts[1])
                        return float(time_str)
                    
                    start_sec = parse_time(new_start)
                    end_sec = parse_time(new_end)
                    
                    if start_sec >= end_sec:
                        st.error("Start time must be before end time")
                    else:
                        st.session_state.manual_timestamps.append({
                            'start': start_sec,
                            'end': end_sec
                        })
                        st.success(f"✓ Added clip: {start_sec:.1f}s - {end_sec:.1f}s")
                        st.rerun()
                except ValueError:
                    st.error("Invalid time format. Use HH:MM:SS:MS, MM:SS, or seconds")
        
        # Display current timestamps
        if st.session_state.manual_timestamps:
            st.markdown(f"**Current Clips: {len(st.session_state.manual_timestamps)}**")
            
            # Helper function to convert seconds to HH:MM:SS:MS
            def seconds_to_mmss(seconds):
                hours = int(seconds // 3600)
                mins = int((seconds % 3600) // 60)
                secs = int(seconds % 60)
                centiseconds = round((seconds % 1) * 100)
                return f"{hours:02d}:{mins:02d}:{secs:02d}:{centiseconds:02d}"
            
            # Helper function to convert timestamp to seconds
            def mmss_to_seconds(time_str):
                if ':' in time_str:
                    parts = time_str.split(':')
                    if len(parts) == 4:  # HH:MM:SS:MS
                        return int(parts[0]) * 3600 + int(parts[1]) * 60 + int(parts[2]) + int(parts[3]) / 100
                    elif len(parts) == 3:  # HH:MM:SS
                        return int(parts[0]) * 3600 + int(parts[1]) * 60 + float(parts[2])
                    elif len(parts) == 2:  # MM:SS
                        return int(parts[0]) * 60 + float(parts[1])
                return float(time_str)
            
            for idx, ts in enumerate(st.session_state.manual_timestamps):
                start_mmss = seconds_to_mmss(ts['start'])
                end_mmss = seconds_to_mmss(ts['end'])
                duration_mmss = seconds_to_mmss(ts['end'] - ts['start'])
                
                with st.expander(f"Clip {idx+1}: {start_mmss} - {end_mmss} (Duration: {duration_mmss})", expanded=False):
                    # Editable start and end times
                    col_edit1, col_edit2 = st.columns(2)
                    with col_edit1:
                        new_start_edit = st.text_input(
                            "Start (HH:MM:SS:MS)",
                            value=start_mmss,
                            placeholder="00:01:30:00",
                            key=f"edit_start_{idx}"
                        )
                    with col_edit2:
                        new_end_edit = st.text_input(
                            "End (HH:MM:SS:MS)",
                            value=end_mmss,
                            placeholder="00:02:05:50",
                            key=f"edit_end_{idx}"
                        )
                    
                    col_btn1, col_btn2 = st.columns(2)
                    with col_btn1:
                        if st.button("💾 Update", key=f"update_{idx}", use_container_width=True):
                            try:
                                start_sec = mmss_to_seconds(new_start_edit)
                                end_sec = mmss_to_seconds(new_end_edit)
                                
                                if start_sec >= end_sec:
                                    st.error("Start time must be before end time")
                                else:
                                    st.session_state.manual_timestamps[idx] = {
                                        'start': start_sec,
                                        'end': end_sec
                                    }
                                    st.success("✓ Updated")
                                    st.rerun()
                            except ValueError:
                                st.error("Invalid time format. Use HH:MM:SS:MS")
                    with col_btn2:
                        if st.button("🗑️ Delete", key=f"del_{idx}", use_container_width=True):
                            st.session_state.manual_timestamps.pop(idx)
                            st.rerun()
        else:
            st.warning("No timestamps added yet")
        
        if st.button("🗑️ Clear All Timestamps", use_container_width=True):
            st.session_state.manual_timestamps = []
            st.rerun()
        
        st.divider()
        
        # FFmpeg Settings
        st.subheader("🎥 Video Quality")
        preset = st.selectbox("Encoding Speed", ["ultrafast", "fast", "medium", "slow"], index=0)
        crf = st.slider("Quality (lower = better)", 18, 28, 23, help="CRF value: 18-28 recommended")
        
        st.divider()
        
        # Fade Effects
        st.subheader("✨ Fade Effects")
        use_fade = st.checkbox("Add fade in/out", value=False, help="Add smooth fade in at start and fade out at end")
        fade_duration = 0.0
        if use_fade:
            fade_duration = st.slider(
                "Fade duration (seconds)",
                0.5, 3.0, 1.0, 0.1,
                help="Duration of fade in/out effect (1-2 seconds recommended)"
            )
            st.caption(f"✨ Fade in: First {fade_duration}s | Fade out: Last {fade_duration}s")
        
        st.divider()
        
        # Background Settings
        st.subheader("🖼️ Background (1080x1920)")
        use_background = st.checkbox("Add background to clips", value=False, help="Add a vertical background for social media format")
        
        background_path = None
        video_position = 'center'
        video_scale = 0.9
        top_line1_text = ''
        top_line2_text = ''
        bottom_text = ''
        top_line1_color = '#FFFFFF'
        top_line1_font_size = 150
        top_line1_font = 'Georgia-Bold'
        top_line2_color = '#FFFFFF'
        top_line2_font_size = 44
        top_line2_font = 'Georgia'
        bottom_text_color = '#FFFFFF'
        bottom_font_size = 50
        bottom_font = 'Arial'
        
        if use_background:
            bg_type = st.radio("Background Type", ["Upload Image", "Solid Color"], horizontal=True)
            
            if bg_type == "Upload Image":
                background_file = st.file_uploader(
                    "Upload Background Image",
                    type=['jpg', 'jpeg', 'png'],
                    help="Recommended: 1080x1920px image"
                )
                if background_file:
                    # Save uploaded file temporarily
                    temp_bg_dir = os.path.join("data", "temp_backgrounds")
                    os.makedirs(temp_bg_dir, exist_ok=True)
                    background_path = os.path.join(temp_bg_dir, f"bg_{background_file.name}")
                    with open(background_path, "wb") as f:
                        f.write(background_file.getbuffer())
                    st.success(f"✓ Background uploaded: {background_file.name}")
            else:
                bg_color = st.color_picker("Background Color", "#000000", help="Choose a solid background color")
                # Create solid color background
                from src.video.background_composer import create_solid_background
                temp_bg_dir = os.path.join("data", "temp_backgrounds")
                os.makedirs(temp_bg_dir, exist_ok=True)
                background_path = os.path.join(temp_bg_dir, f"solid_{bg_color.replace('#', '')}.png")
                try:
                    create_solid_background(background_path, 1080, 1920, bg_color)
                    st.success(f"✓ Solid background created: {bg_color}")
                except Exception as e:
                    st.error(f"Failed to create background: {str(e)}")
                    background_path = None
            
            video_position = st.selectbox(
                "Video Position",
                ["center", "top", "bottom"],
                help="Where to place the video on the background"
            )
            video_scale = st.slider(
                "Video Scale",
                0.5, 1.2, 1.05,
                help="Scale of the video relative to background (0.5 = 50%, 1.2 = 120%)"
            )
            
            st.divider()
            
            # Text overlays
            st.markdown("**Text Overlays**")
            
            # Top Line 1 (Main Title - e.g., "CHAPTER 13")
            st.markdown("*Top Line 1 (Main Title)*")
            top_line1_text = st.text_input(
                "Enter text (e.g., 'Chapter 13')",
                value="",
                placeholder="Chapter 13",
                help="Will be auto-converted to UPPERCASE",
                key="top_line1_input",
                label_visibility="collapsed"
            )
            if top_line1_text:
                st.caption(f"Preview: **{top_line1_text.upper()}**")
                top_line1_color = st.color_picker("Color", "#FFFFFF", help="Line 1 color", key="line1_color")
                top_line1_font_size = st.slider("Size", 50, 200, 150, key="line1_size")
                top_line1_font = st.selectbox(
                    "Font",
                    ["Georgia-Bold", "Georgia", "Arial-Bold", "Times-Bold", "Helvetica-Bold", "Impact", "Verdana-Bold", "Trebuchet-Bold"],
                    key="line1_font"
                )
            
            st.divider()
            
            # Top Line 2 (Subtitle - e.g., "Organizational Energy Dynamics")
            st.markdown("*Top Line 2 (Subtitle)*")
            top_line2_text = st.text_input(
                "Enter text (e.g., 'organizational energy dynamics')",
                value="",
                placeholder="Organizational Energy Dynamics",
                help="Will be auto-converted to Title Case",
                key="top_line2_input",
                label_visibility="collapsed"
            )
            if top_line2_text:
                st.caption(f"Preview: **{top_line2_text.title()}**")
                top_line2_color = st.color_picker("Color", "#FFFFFF", help="Line 2 color", key="line2_color")
                top_line2_font_size = st.slider("Size", 30, 130, 44, key="line2_size")
                top_line2_font = st.selectbox(
                    "Font",
                    ["Georgia", "Georgia-Bold", "Arial", "Calibri", "Helvetica", "Verdana", "Trebuchet", "Palatino"],
                    key="line2_font"
                )
            
            st.divider()
            
            # Bottom Text (Company Name)
            st.markdown("*Bottom Text (Company/Branding)*")
            bottom_text = st.text_input(
                "Enter text (e.g., 'Chapter Circle')",
                value="",
                placeholder="Chapter Circle",
                help="Will be auto-converted to UPPERCASE, positioned at bottom right",
                key="bottom_text_input",
                label_visibility="collapsed"
            )
            if bottom_text:
                st.caption(f"Preview: **{bottom_text.upper()}**")
                bottom_text_color = st.color_picker("Color", "#FFFFFF", help="Bottom text color", key="bottom_color")
                bottom_font_size = st.slider("Size", 20, 120, 50, key="bottom_size")
                bottom_font = st.selectbox(
                    "Font",
                    ["Arial", "Arial-Bold", "Calibri", "Georgia", "Helvetica", "Helvetica-Bold", "Impact", "Verdana"],
                    key="bottom_font"
                )
        
        st.divider()
        
        # System Check
        st.subheader("🔍 System Check")
        if check_ffmpeg_installed():
            st.success("✓ FFmpeg installed")
        else:
            st.error("❌ FFmpeg not found")
            st.info("Install FFmpeg: https://ffmpeg.org/download.html")
    
    # Main content area
    tab1, tab2 = st.tabs(["📤 Upload & Process", "📊 Results & Analysis"])
    
    with tab1:
        st.header("Upload Video")
        
        st.subheader("🎥 Video File")
        video_file = st.file_uploader(
            "Upload video file",
            type=['mp4', 'avi', 'mov', 'mkv'],
            help="Upload your video file (MP4, AVI, MOV, or MKV)"
        )
        
        if video_file:
            st.success(f"✓ Video: {video_file.name}")
            st.info(f"Size: {video_file.size / (1024*1024):.2f} MB")
        
        st.divider()
        
        # Process Button
        if video_file:
            col1, col2, col3 = st.columns([1, 2, 1])
            with col2:
                if st.button("🚀 Process Video", type="primary", use_container_width=True):
                    with st.spinner("Processing video..."):
                        # Save uploaded file
                        video_path = save_uploaded_file(video_file, "input_videos")
                        
                        # Create config
                        config = {
                            'manual_timestamps': st.session_state.manual_timestamps,
                            'paths': {
                                'input_videos': 'input_videos',
                                'input_transcripts': 'input_videos',
                                'output_clips': 'output_clips'
                            },
                            'ffmpeg': {
                                'codec': 'libx264',
                                'preset': preset,
                                'crf': crf,
                                'audio_codec': 'aac'
                            },
                            'fade_duration': fade_duration,
                            'output_width': 1080,
                            'output_height': 1920,
                            'video_position': video_position,
                            'video_scale': video_scale,
                            'top_line1_text': top_line1_text if use_background else '',
                            'top_line2_text': top_line2_text if use_background else '',
                            'bottom_text': bottom_text if use_background else '',
                            'top_line1_color': top_line1_color if use_background else '#FFFFFF',
                            'top_line1_font_size': top_line1_font_size if use_background else 90,
                            'top_line1_font': top_line1_font if use_background else 'Georgia-Bold',
                            'top_line2_color': top_line2_color if use_background else '#FFFFFF',
                            'top_line2_font_size': top_line2_font_size if use_background else 50,
                            'top_line2_font': top_line2_font if use_background else 'Georgia',
                            'bottom_text_color': bottom_text_color if use_background else '#FFFFFF',
                            'bottom_font_size': bottom_font_size if use_background else 35,
                            'bottom_font': bottom_font if use_background else 'Arial'
                        }
                        
                        # Process video with background if provided
                        results = process_video_ui(
                            video_path,
                            config,
                            background_image=background_path if use_background else None
                        )
                        
                        # Save results to session state
                        st.session_state.results = results
                        st.session_state.processing_complete = True
                        st.session_state.analysis_data = results.get('analysis')
                        
                        if results['success']:
                            st.balloons()
                            st.success("🎉 Processing complete!")
                        else:
                            st.error(f"❌ Processing failed: {results.get('error', 'Unknown error')}")
        else:
            st.warning("⚠️ Please upload a video file")
    
    with tab2:
        st.header("📊 Processing Results")
        
        if st.session_state.processing_complete and st.session_state.results:
            results = st.session_state.results
            
            if results['success']:
                # Summary
                st.markdown(f"""
                <div class="processing-success-card">
                    <h3>✅ Successfully Processed: {results['video']}</h3>
                    <p><strong>Total Clips Generated:</strong> {len(results['clips'])}</p>
                </div>
                """, unsafe_allow_html=True)
                
                # Display clips
                st.subheader("🎬 Generated Clips")
                
                for clip in results['clips']:
                    with st.expander(f"📹 Clip {clip['clip_number']}: {clip['filename']}", expanded=True):
                        col1, col2 = st.columns([2, 1])
                        
                        with col1:
                            st.markdown(f"""
                            <div class="clip-duration-card">
                                <p><strong>⏱️ Duration:</strong> {clip['duration']:.1f}s ({clip['start']:.1f}s - {clip['end']:.1f}s)</p>
                            </div>
                            """, unsafe_allow_html=True)
                            
                            # Download button
                            if os.path.exists(clip['path']):
                                with open(clip['path'], 'rb') as f:
                                    st.download_button(
                                        label=f"⬇️ Download Clip {clip['clip_number']}",
                                        data=f,
                                        file_name=clip['filename'],
                                        mime="video/mp4",
                                        use_container_width=True
                                    )
                        
                        with col2:
                            # Video preview
                            if os.path.exists(clip['path']):
                                st.video(clip['path'])
            else:
                st.markdown(f"""
                <div class="error-box">
                    <h3>❌ Processing Failed</h3>
                    <p><strong>Error:</strong> {results.get('error', 'Unknown error')}</p>
                </div>
                """, unsafe_allow_html=True)
        else:
            st.info("👆 Upload and process a video to see results here")


if __name__ == "__main__":
    main()
