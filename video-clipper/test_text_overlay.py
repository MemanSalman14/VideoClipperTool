"""
Quick test script for text overlay functionality.
This demonstrates how text overlays work with the background composer.
"""

from src.video.background_composer import add_background_to_video, create_solid_background
import os

def test_text_overlay():
    """
    Test the text overlay feature with a solid background.
    Note: You'll need a test video file to run this fully.
    """
    
    print("=== Text Overlay Test ===\n")
    
    # Test 1: Create a solid background
    print("1. Creating solid background...")
    bg_path = "data/temp_backgrounds/test_bg_black.png"
    os.makedirs("data/temp_backgrounds", exist_ok=True)
    
    try:
        create_solid_background(bg_path, 1080, 1920, "#000000")
        print(f"   ✓ Background created: {bg_path}")
    except Exception as e:
        print(f"   ✗ Failed to create background: {e}")
        return
    
    # Test 2: Display text overlay parameters
    print("\n2. Text Overlay Parameters:")
    print("   - Top Text: 'Chapter 1: Introduction'")
    print("   - Bottom Text: 'YourCompany.com'")
    print("   - Text Color: #FFFFFF (white)")
    print("   - Font Size: 50px")
    print("   - Font: Arial (system default)")
    
    # Test 3: Show FFmpeg command that would be generated
    print("\n3. FFmpeg Command Structure:")
    print("   Input 0: Video file")
    print("   Input 1: Background image")
    print("   Filter Complex:")
    print("     - Scale background to 1080x1920")
    print("     - Scale video to 90% of background")
    print("     - Overlay video on background (centered)")
    print("     - Add top text at Y=75 (1.5 * font_size)")
    print("     - Add bottom text at Y=1795 (height - 2.5 * font_size)")
    
    print("\n4. To test with actual video:")
    print("   a. Place a test video in input_videos/")
    print("   b. Run Streamlit app: streamlit run app.py")
    print("   c. Enable 'Add background to clips'")
    print("   d. Select 'Solid Color' and choose black")
    print("   e. Enter top text: 'Chapter 1: Introduction'")
    print("   f. Enter bottom text: 'YourCompany.com'")
    print("   g. Upload video and process")
    
    print("\n5. Expected Output:")
    print("   - 1080x1920px vertical video")
    print("   - Black background")
    print("   - Your video centered on background")
    print("   - 'Chapter 1: Introduction' at top (white text)")
    print("   - 'YourCompany.com' at bottom (white text)")
    
    print("\n=== Test Complete ===")
    print("\nNote: This is a demonstration script.")
    print("For full testing, use the Streamlit interface with actual video files.")

if __name__ == "__main__":
    test_text_overlay()
