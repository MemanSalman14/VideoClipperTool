# Example: Running the Video Clipper

## Test with Sample Data

The project includes a sample transcript. Let's create a test scenario:

### 1. Create Test Directory Structure

```bash
# Create input directory
mkdir input_videos

# Copy sample transcript (rename for matching)
copy data\sample_transcript.json input_videos\sample_video.json
```

### 2. Add a Test Video

Place a video file named `sample_video.mp4` in `input_videos/` directory.

> **Note:** If you don't have a test video, you can create one or download any 4-5 minute video for testing.

### 3. Configure Your API Key

```bash
# Copy example env file
copy .env.example .env
```

Edit `.env`:
```env
LLM_PROVIDER=openai
OPENAI_API_KEY=sk-your-actual-key-here
```

### 4. Run the System

```bash
python src/main.py
```

### Expected Output

```
🎥 Automated Video Clipping System
============================================================
✓ FFmpeg found
🤖 Initializing LLM client...
✓ Using OPENAI (gpt-4-turbo-preview)

📁 Found 1 video(s) to process

[1/1]

============================================================
🎬 Processing: sample_video
============================================================
📄 Transcript: sample_video.json
✓ Parsed 5 transcript segments
✓ Transcript validation passed
🤖 Analyzing transcript with LLM...
📤 Sending request to LLM...
📥 Parsing LLM response...
✓ LLM selected 4 segments
⚙️  Adjusting clip durations...
✓ 4 clips ready for generation

  📹 Clip 1/4:
     Time: 0.0s - 35.0s (35.0s)
     Summary: Introduction to automated video clipping...
     ✓ Saved: sample_video_clip_1.mp4

  📹 Clip 2/4:
     Time: 35.0s - 70.0s (35.0s)
     Summary: Exploring transcript processing methods...
     ✓ Saved: sample_video_clip_2.mp4

  ... (and so on)

✅ Completed: sample_video
   Generated 4 clips

============================================================
📊 PROCESSING SUMMARY
============================================================
✓ Successfully processed: 1/1 videos
📹 Total clips generated: 4

💾 Output directory: output_clips
Done! 🎉
```

### 5. Check Results

Look in `output_clips/` directory:
```
output_clips/
├── sample_video_clip_1.mp4
├── sample_video_clip_2.mp4
├── sample_video_clip_3.mp4
└── sample_video_clip_4.mp4
```

## Batch Processing Multiple Videos

### Scenario: Process 10 videos

```
input_videos/
├── lecture1.mp4       ├── lecture6.mp4
├── lecture1.json      ├── lecture6.json
├── lecture2.mp4       ├── lecture7.mp4
├── lecture2.json      ├── lecture7.json
├── lecture3.mp4       ├── lecture8.mp4
├── lecture3.json      ├── lecture8.json
├── lecture4.mp4       ├── lecture9.mp4
├── lecture4.json      ├── lecture9.json
├── lecture5.mp4       ├── lecture10.mp4
├── lecture5.json      └── lecture10.json
```

Run:
```bash
python src/main.py
```

The system will:
1. Process each video sequentially
2. Generate 4 clips per video (configurable)
3. Save all clips to `output_clips/`
4. Show progress and statistics

Expected result: 40 clips (10 videos × 4 clips each)

## Advanced Examples

### Custom Number of Clips

```bash
python src/main.py --clips 5
```

### Dry Run (Test Without Generating)

```bash
python src/main.py --dry-run
```

This shows what would be generated without actually creating video files.

### Process Single Video

```bash
python src/main.py --video input_videos/important_lecture.mp4
```

### Use Gemini Instead of OpenAI

Edit `.env`:
```env
LLM_PROVIDER=gemini
GEMINI_API_KEY=your-gemini-key-here
```

## Understanding the Transcript Format

The system accepts two JSON structures:

**Format 1: With "transcript" key**
```json
{
  "transcript": [
    {"start": 0, "end": 5, "text": "Hello"},
    {"start": 5, "end": 10, "text": "World"}
  ]
}
```

**Format 2: With "segments" key**
```json
{
  "segments": [
    {"start": 0, "end": 5, "text": "Hello"},
    {"start": 5, "end": 10, "text": "World"}
  ]
}
```

**Format 3: Direct array**
```json
[
  {"start": 0, "end": 5, "text": "Hello"},
  {"start": 5, "end": 10, "text": "World"}
]
```

All three formats work! The parser automatically detects and handles them.

## Performance Expectations

- **Processing Time per Video:** 10-30 seconds (depends on LLM API response)
- **1,000 Videos:** Approximately 3-8 hours
- **Bottleneck:** LLM API calls (not video processing)

## Cost Estimation

### OpenAI (GPT-4 Turbo)
- ~2,000 tokens per video
- Cost: ~$0.02 per video
- 1,000 videos: ~$20

### Google Gemini Pro
- Free tier: 60 requests/minute
- 1,000 videos: Free (within limits)

## Tips for Success

1. **Test with 1-2 videos first** before batch processing
2. **Check your API rate limits**
3. **Use dry-run mode** to preview before generating clips
4. **Ensure transcripts are accurate** - LLM depends on good input
5. **Keep videos 4-5 minutes** for best results

## Example: Using Background Feature (Streamlit)

### Creating Vertical Social Media Clips

This example shows how to add backgrounds to create 1080x1920 vertical videos for Instagram Reels, TikTok, or YouTube Shorts.

#### Step 1: Prepare Background Image

**Option A: Use Canva (Easy)**
1. Go to canva.com
2. Create custom size: 1080 x 1920 px
3. Choose solid color or gradient
4. Add your logo (optional)
5. Download as PNG

**Option B: Use Solid Color**
Just pick a color in the app - no file needed!

#### Step 2: Start Streamlit App

```bash
streamlit run app.py
```

#### Step 3: Configure Background Settings

In the sidebar:

1. **AI Provider Section**
   - Select Gemini (free) or OpenAI
   - Enter API key

2. **Clip Settings**
   - Clips per video: 4
   - Target duration: 35 seconds

3. **Background Settings** ⭐
   - ✅ Check "Add background to clips"
   - Select "Upload Image" or "Solid Color"
   - If Upload: Choose your 1080x1920 PNG
   - If Solid: Pick color (e.g., #000000 for black)
   - Position: Center
   - Scale: 0.9 (90%)
   - **Text Overlays** (Optional):
     - Top Text: "Chapter 1: Getting Started"
     - Bottom Text: "YourCompany.com"
     - Text Color: White (#FFFFFF)
     - Font Size: 50

#### Step 4: Upload Files

1. Upload your video (e.g., tutorial.mp4)
2. Upload matching transcript (tutorial.json)

#### Step 5: Process

1. Click "🚀 Process Video"
2. Wait for processing (shows progress)
3. Preview clips in browser
4. Download individual clips

#### Result

You'll get 4 clips like:
```
output_clips/
├── tutorial_clip_1.mp4  (1080x1920, vertical with background)
├── tutorial_clip_2.mp4  (1080x1920, vertical with background)
├── tutorial_clip_3.mp4  (1080x1920, vertical with background)
└── tutorial_clip_4.mp4  (1080x1920, vertical with background)
```

Each clip is ready to upload directly to Instagram Reels, TikTok, or YouTube Shorts!

### Background Settings Guide

**For Different Content Types:**

**Professional/Tech Content:**
- Background: Solid black (#000000)
- Position: Center
- Scale: 0.85

**Casual/Vlog Content:**
- Background: Solid white (#FFFFFF) or soft color
- Position: Center
- Scale: 0.90

**Brand Content:**
- Background: Brand-colored image (1080x1920)
- Position: Center
- Scale: 0.88
- Add logo to background corners

**Educational Content:**
- Background: Minimal gradient
- Position: Center
- Scale: 0.92
- Top Text: "Lesson 5: Advanced Techniques"
- Bottom Text: "LearnCoding.com"
- Text Color: White

### Common Issues & Solutions

**Issue: Text not showing**
- Solution: Make sure to enter text in both "Top Text" or "Bottom Text" fields

**Issue: Text cut off or hard to read**
- Solution: Reduce font size or shorten text length

**Issue: Text wrong color**
- Solution: Choose high contrast color (white on dark backgrounds, black on light)

**Issue: Video looks pixelated**
- Solution: Use 1080x1920 background image (not smaller)

**Issue: Video too small**
- Solution: Increase scale slider (try 0.95)

**Issue: Background not applying**
- Solution: Ensure "Add background to clips" is checked

**Issue: Wrong orientation**
- Solution: Background must be 1080x1920 (portrait), not 1920x1080 (landscape)

### Advanced: Programmatic Background Creation

If processing many videos, create backgrounds programmatically:

```python
from PIL import Image, ImageDraw, ImageFont

# Create gradient background
width, height = 1080, 1920
img = Image.new('RGB', (width, height))
draw = ImageDraw.Draw(img)

# Gradient from top to bottom
for y in range(height):
    # Blue to purple gradient
    r = int(100 * (y / height))
    g = int(50 * (y / height))
    b = int(200 - 50 * (y / height))
    draw.line([(0, y), (width, y)], fill=(r, g, b))

# Add logo (optional)
# logo = Image.open('logo.png')
# img.paste(logo, (50, 50), logo)

# Save
img.save('background_gradient.png')
```

Then use this background for all your clips!

### Video Tutorial Workflow

**Processing 100 Videos with Backgrounds:**

1. Create one branded background (1080x1920)
2. Save as `background_brand.png`
3. For each video:
   - Open Streamlit app
   - Enable background feature
   - Upload background_brand.png
   - Upload video + transcript
   - Process
   - Download clips
4. Result: 400 branded vertical clips (4 per video)

**Time estimate:** ~5-10 minutes per video = 8-16 hours for 100 videos

**Alternative:** Use CLI batch processing (coming soon with background support)

---

For more background tips, see [BACKGROUND_GUIDE.md](BACKGROUND_GUIDE.md)
