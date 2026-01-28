# Quick Start Guide

## Prerequisites

1. **Python 3.8+** installed
2. **FFmpeg** installed ([Download here](https://ffmpeg.org/download.html))
3. **OpenAI or Gemini API key**

## Setup (5 minutes)

### Step 1: Install Dependencies

```bash
cd video-clipper
pip install -r requirements.txt
```

### Step 2: Configure API Key

Copy the example environment file:
```bash
copy .env.example .env
```

Edit `.env` and add your API key:
```env
LLM_PROVIDER=openai
OPENAI_API_KEY=sk-your-key-here
```

### Step 3: Prepare Your Files

Create `input_videos` directory and add:
- Video files: `video1.mp4`, `video2.mp4`, etc.
- Transcript files: `video1.json`, `video2.json`, etc.

**Transcript Format (video1.json):**
```json
{
  "transcript": [
    {
      "start": 0.0,
      "end": 5.2,
      "text": "Welcome to this tutorial"
    },
    {
      "start": 5.2,
      "end": 10.8,
      "text": "Today we'll learn about automated video clipping"
    }
  ]
}
```

### Step 4: Run the System

**Command Line (Batch Processing):**
```bash
# Process all videos
python src/main.py

# Process specific video
python src/main.py --video input_videos/video1.mp4

# Test without generating clips
python src/main.py --dry-run
```

**Web Interface (Single Video with UI):**
```bash
# Start Streamlit app
streamlit run app.py

# Opens at http://localhost:8501
```

**Web Interface Features:**
- 🖱️ Point-and-click interface
- 📤 Drag & drop file uploads
- 👁️ Preview clips in browser
- 🖼️ Add backgrounds for vertical videos (1080x1920)
- 📊 Visual analysis and reasoning display
- ⬇️ One-click downloads

## Output

Clips will be saved to `output_clips/`:
- `video1_clip_1.mp4`
- `video1_clip_2.mp4`
- `video1_clip_3.mp4`
- etc.

## Common Issues

**"FFmpeg not found"**
- Install FFmpeg and add to PATH
- Verify: `ffmpeg -version`

**"API key not found"**
- Check `.env` file exists
- Ensure API key is correct

**"No transcript found"**
- Transcript filename must match video filename
- Use `.json` extension

## Next Steps

- Edit `config/config.yaml` to customize settings
- Adjust `clips_per_video` for more/fewer clips
- Change `clip_duration` ranges
- Switch between OpenAI and Gemini
