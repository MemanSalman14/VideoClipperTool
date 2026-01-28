"""
Video background composition module for adding backgrounds to clips.
"""
import subprocess
import os
from pathlib import Path
from typing import Optional


def add_background_to_video(
    input_video: str,
    output_video: str,
    background_image: str,
    target_width: int = 1080,
    target_height: int = 1920,
    video_position: str = 'center',
    video_scale: float = 0.9,
    top_line1_text: str = '',
    top_line2_text: str = '',
    bottom_text: str = '',
    top_line1_color: str = '#FFFFFF',
    top_line1_font_size: int = 150,
    top_line1_font: str = 'Georgia-Bold',
    top_line2_color: str = '#FFFFFF',
    top_line2_font_size: int = 44,
    top_line2_font: str = 'Georgia',
    bottom_text_color: str = '#FFFFFF',
    bottom_font_size: int = 50,
    bottom_font: str = 'Arial'
) -> bool:
    """
    Add a background image to a video clip and resize to target dimensions.
    Optionally add text overlays at top (two lines) and bottom with independent styling.
    
    Args:
        input_video: Path to input video file
        output_video: Path to output video file
        background_image: Path to background image
        target_width: Output video width (default: 1080px)
        target_height: Output video height (default: 1920px)
        video_position: Position of video on background ('center', 'top', 'bottom')
        video_scale: Scale factor for video (0.0-1.0, default: 0.9)
        top_line1_text: First line of top text - auto-converted to UPPERCASE (default: '')
        top_line2_text: Second line of top text - auto-converted to Title Case (default: '')
        bottom_text: Bottom text - auto-converted to UPPERCASE (default: '')
        top_line1_color: Color for top line 1 in hex format (default: '#FFFFFF')
        top_line1_font_size: Font size for top line 1 in pixels (default: 150)
        top_line1_font: Font family for top line 1 (default: 'Georgia-Bold')
        top_line2_color: Color for top line 2 in hex format (default: '#FFFFFF')
        top_line2_font_size: Font size for top line 2 in pixels (default: 44)
        top_line2_font: Font family for top line 2 (default: 'Georgia')
        bottom_text_color: Color for bottom text in hex format (default: '#FFFFFF')
        bottom_font_size: Font size for bottom text in pixels (default: 50)
        bottom_font: Font family for bottom text (default: 'Arial')
        
    Returns:
        True if successful, False otherwise
        
    Raises:
        FileNotFoundError: If input files don't exist
        RuntimeError: If FFmpeg command fails
    """
    # Validate inputs
    if not os.path.exists(input_video):
        raise FileNotFoundError(f"Input video not found: {input_video}")
    
    if not os.path.exists(background_image):
        raise FileNotFoundError(f"Background image not found: {background_image}")
    
    # Ensure output directory exists
    output_dir = os.path.dirname(output_video)
    if output_dir and not os.path.exists(output_dir):
        os.makedirs(output_dir, exist_ok=True)
    
    # Calculate video dimensions based on scale
    video_width = int(target_width * video_scale)
    video_height = int(target_height * video_scale)
    
    # Calculate position
    if video_position == 'center':
        x_pos = f"(W-w)/2"
        y_pos = f"(H-h)/2"
    elif video_position == 'top':
        x_pos = f"(W-w)/2"
        y_pos = f"{int(target_height * 0.05)}"
    elif video_position == 'bottom':
        x_pos = f"(W-w)/2"
        y_pos = f"H-h-{int(target_height * 0.05)}"
    else:
        x_pos = f"(W-w)/2"
        y_pos = f"(H-h)/2"
    
    # Build FFmpeg command with filter_complex
    # 1. Scale background to target size
    # 2. Scale video maintaining aspect ratio
    # 3. Overlay video on background
    filter_complex = (
        f"[1:v]scale={target_width}:{target_height}:force_original_aspect_ratio=decrease,"
        f"pad={target_width}:{target_height}:(ow-iw)/2:(oh-ih)/2[bg];"
        f"[0:v]scale={video_width}:{video_height}:force_original_aspect_ratio=decrease[vid];"
        f"[bg][vid]overlay={x_pos}:{y_pos}[composed]"
    )
    
    # Add text overlays if provided with separate styling for two top lines
    if top_line1_text or top_line2_text or bottom_text:
        # Escape special characters for FFmpeg drawtext
        def escape_text(text):
            return text.replace(':', r'\:').replace("'", r"'\\\\\''").replace('%', '%%')
        
        # Map font names to font files (macOS and cross-platform compatible)
        def get_font_file(font_name):
            font_map = {
                # Georgia family
                'Georgia-Bold': '/System/Library/Fonts/Supplemental/Georgia Bold.ttf',
                'Georgia': '/System/Library/Fonts/Supplemental/Georgia.ttf',
                # Arial family
                'Arial': '/System/Library/Fonts/Supplemental/Arial.ttf',
                'Arial-Bold': '/System/Library/Fonts/Supplemental/Arial Bold.ttf',
                # Times family
                'Times-Bold': '/System/Library/Fonts/Supplemental/Times New Roman Bold.ttf',
                # Calibri (Microsoft Office font)
                'Calibri': '/Library/Fonts/Microsoft/Calibri.ttf',
                'Calibri-Bold': '/Library/Fonts/Microsoft/Calibri Bold.ttf',
                # Helvetica family (macOS system font)
                'Helvetica': '/System/Library/Fonts/Helvetica.ttc',
                'Helvetica-Bold': '/System/Library/Fonts/Helvetica.ttc',
                # Impact
                'Impact': '/System/Library/Fonts/Supplemental/Impact.ttf',
                # Verdana family
                'Verdana': '/System/Library/Fonts/Supplemental/Verdana.ttf',
                'Verdana-Bold': '/System/Library/Fonts/Supplemental/Verdana Bold.ttf',
                # Trebuchet MS
                'Trebuchet': '/System/Library/Fonts/Supplemental/Trebuchet MS.ttf',
                'Trebuchet-Bold': '/System/Library/Fonts/Supplemental/Trebuchet MS Bold.ttf',
                # Palatino
                'Palatino': '/System/Library/Fonts/Palatino.ttc',
            }
            # Fallback to Arial if font not found
            return font_map.get(font_name, '/System/Library/Fonts/Supplemental/Arial.ttf')
        
        text_filters = []
        
        # Top Line 1 (e.g., \"CHAPTER 13\") - Auto uppercase, large bold
        if top_line1_text:
            text_upper = top_line1_text.upper()  # Auto convert to uppercase
            escaped_line1 = escape_text(text_upper)
            line1_color = top_line1_color.lstrip('#')
            line1_font_file = get_font_file(top_line1_font)
            # Position at 13% from top (matching reference image)
            line1_y = int(target_height * 0.13)
            text_filters.append(
                f"drawtext=text='{escaped_line1}':fontcolor=0x{line1_color}:fontsize={top_line1_font_size}:"
                f"x=(w-text_w)/2:y={line1_y}:fontfile={line1_font_file}"
            )
        
        # Top Line 2 (e.g., \"Organizational Energy Dynamics\") - Auto title case, smaller
        if top_line2_text:
            text_title = top_line2_text.title()  # Auto convert to Title Case
            escaped_line2 = escape_text(text_title)
            line2_color = top_line2_color.lstrip('#')
            line2_font_file = get_font_file(top_line2_font)
            # Position below line 1 with reduced spacing
            line2_y = int(target_height * 0.13) + top_line1_font_size + int(top_line2_font_size * 0.1)
            text_filters.append(
                f"drawtext=text='{escaped_line2}':fontcolor=0x{line2_color}:fontsize={top_line2_font_size}:"
                f"x=(w-text_w)/2:y={line2_y}:fontfile={line2_font_file}"
            )
        
        # Bottom text (e.g., \"CHAPTER CIRCLE\") - Auto uppercase, bottom right
        if bottom_text:
            text_upper = bottom_text.upper()  # Auto convert to uppercase
            escaped_bottom = escape_text(text_upper)
            bottom_color = bottom_text_color.lstrip('#')
            bottom_font_file = get_font_file(bottom_font)
            # Position at bottom right corner (matching reference image)
            bottom_x = f"w-text_w-{int(target_width * 0.05)}"
            bottom_y = target_height - int(target_height * 0.06)
            text_filters.append(
                f"drawtext=text='{escaped_bottom}':fontcolor=0x{bottom_color}:fontsize={bottom_font_size}:"
                f"x={bottom_x}:y={bottom_y}:fontfile={bottom_font_file}"
            )
        
        # Combine filters - apply text to the composed video
        if text_filters:
            filter_complex += ";" + "[composed]" + ",".join(text_filters) + "[outv]"
        else:
            # Shouldn't happen, but fallback to null filter to rename stream
            filter_complex += ";[composed]null[outv]"
    else:
        # No text overlays, use null filter to rename stream from [composed] to [outv]
        filter_complex += ";[composed]null[outv]"
    
    command = [
        'ffmpeg',
        '-y',  # Overwrite output
        '-i', input_video,  # Input video (stream 0)
        '-loop', '1',  # Loop background image
        '-i', background_image,  # Background image (stream 1)
        '-filter_complex', filter_complex,
        '-map', '[outv]',  # Map the output video stream
        '-map', '0:a?',  # Map audio from input video if it exists
        '-shortest',  # End when shortest input ends
        '-c:v', 'libx264',  # Video codec
        '-preset', 'fast',
        '-crf', '23',
        '-c:a', 'copy',  # Copy audio stream
        output_video
    ]
    
    try:
        result = subprocess.run(
            command,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            check=True,
            text=True
        )
        
        # Verify output was created
        if not os.path.exists(output_video):
            raise RuntimeError("FFmpeg completed but output file was not created")
        
        return True
    
    except subprocess.CalledProcessError as e:
        error_msg = f"FFmpeg failed: {e.stderr}"
        raise RuntimeError(error_msg)
    except Exception as e:
        raise RuntimeError(f"Video composition failed: {str(e)}")


def create_solid_background(
    output_path: str,
    width: int = 1080,
    height: int = 1920,
    color: str = '#000000'
) -> bool:
    """
    Create a solid color background image using FFmpeg.
    
    Args:
        output_path: Path to save the background image
        width: Image width
        height: Image height
        color: Hex color code (e.g., '#000000' for black)
        
    Returns:
        True if successful
    """
    # Ensure output directory exists
    output_dir = os.path.dirname(output_path)
    if output_dir and not os.path.exists(output_dir):
        os.makedirs(output_dir, exist_ok=True)
    
    command = [
        'ffmpeg',
        '-y',
        '-f', 'lavfi',
        '-i', f'color=c={color}:s={width}x{height}:d=1',
        '-frames:v', '1',
        output_path
    ]
    
    try:
        subprocess.run(
            command,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            check=True
        )
        return True
    except:
        return False
