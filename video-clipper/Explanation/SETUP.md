# Complete Setup Instructions

This guide will walk you through setting up the automated video clipping system from scratch.

## Table of Contents
1. [System Requirements](#system-requirements)
2. [Installing Python](#installing-python)
3. [Installing FFmpeg](#installing-ffmpeg)
4. [Getting API Keys](#getting-api-keys)
5. [Project Setup](#project-setup)
6. [Configuration](#configuration)
7. [Testing the Setup](#testing-the-setup)

---

## System Requirements

- **Operating System:** Windows, macOS, or Linux
- **Python:** Version 3.8 or higher
- **FFmpeg:** Latest version
- **Disk Space:** 5GB+ recommended for processing videos
- **Internet:** Required for LLM API calls

---

## Installing Python

### Windows

1. Download Python from [python.org](https://www.python.org/downloads/)
2. Run installer and **CHECK "Add Python to PATH"**
3. Verify installation:
   ```bash
   python --version
   ```

### macOS

```bash
# Using Homebrew
brew install python3

# Verify
python3 --version
```

### Linux

```bash
# Ubuntu/Debian
sudo apt update
sudo apt install python3 python3-pip

# Verify
python3 --version
```

---

## Installing FFmpeg

### Windows

**Option 1: Using Chocolatey (Recommended)**
```bash
choco install ffmpeg
```

**Option 2: Manual Installation**
1. Download from [ffmpeg.org](https://ffmpeg.org/download.html)
2. Extract to `C:\ffmpeg`
3. Add to PATH:
   - Open "Environment Variables"
   - Edit "Path" in System Variables
   - Add `C:\ffmpeg\bin`
4. Restart terminal

**Verify Installation:**
```bash
ffmpeg -version
```

### macOS

```bash
# Using Homebrew
brew install ffmpeg

# Verify
ffmpeg -version
```

### Linux

```bash
# Ubuntu/Debian
sudo apt update
sudo apt install ffmpeg

# Verify
ffmpeg -version
```

---

## Getting API Keys

### Option 1: OpenAI (Recommended)

1. Go to [platform.openai.com](https://platform.openai.com/)
2. Sign up or log in
3. Navigate to API Keys section
4. Click "Create new secret key"
5. Copy the key (starts with `sk-`)
6. **Save it securely** - you can't view it again

**Models Available:**
- `gpt-4-turbo-preview` (Best quality, ~$0.01/video)
- `gpt-3.5-turbo` (Faster, cheaper, ~$0.001/video)

### Option 2: Google Gemini (Free Tier Available)

1. Go to [makersuite.google.com](https://makersuite.google.com/app/apikey)
2. Sign in with Google account
3. Click "Get API Key"
4. Copy the key
5. Save securely

**Models Available:**
- `gemini-pro` (Free tier: 60 requests/minute)
- `gemini-1.5-pro` (Better quality)

---

## Project Setup

### 1. Navigate to Project Directory

```bash
cd d:\project-2\video-clipper
```

### 2. Install Python Dependencies

```bash
pip install -r requirements.txt
```

**If you encounter issues:**
```bash
# Use pip3 on macOS/Linux
pip3 install -r requirements.txt

# Or with virtual environment (recommended)
python -m venv venv
venv\Scripts\activate  # Windows
source venv/bin/activate  # macOS/Linux
pip install -r requirements.txt
```

### 3. Create Environment File

```bash
# Copy the example file
copy .env.example .env  # Windows
cp .env.example .env     # macOS/Linux
```

### 4. Edit .env File

Open `.env` in a text editor and add your API key:

```env
# Choose your LLM provider
LLM_PROVIDER=openai

# Add your OpenAI key
OPENAI_API_KEY=sk-your-actual-key-here

# OR add your Gemini key
GEMINI_API_KEY=your-gemini-key-here

# Optional: Specify models
OPENAI_MODEL=gpt-4-turbo-preview
GEMINI_MODEL=gemini-pro
```

**Important:** 
- Only set the API key for the provider you're using
- Never commit `.env` to version control
- Keep your API keys secret

### 5. Create Directory Structure

```bash
# Create input/output directories
mkdir input_videos
mkdir output_clips
```

---

## Configuration

Edit `config/config.yaml` to customize settings:

```yaml
# How long should clips be?
clip_duration:
  min: 30      # Minimum duration in seconds
  max: 40      # Maximum duration in seconds
  target: 35   # Ideal duration

# How many clips per video?
clips_per_video: 4

# Where are your files?
paths:
  input_videos: "input_videos"
  input_transcripts: "input_videos"  # Same as videos
  output_clips: "output_clips"

# FFmpeg settings (usually no need to change)
ffmpeg:
  codec: "libx264"
  preset: "fast"
  crf: 23
  audio_codec: "aac"

# LLM settings
llm:
  temperature: 0.3      # Lower = more consistent
  max_tokens: 2000

# Processing options
processing:
  batch_size: 5
  parallel: false
  dry_run: false
```

---

## Testing the Setup

### 1. Verify FFmpeg

```bash
ffmpeg -version
```

**Expected output:**
```
ffmpeg version 6.x.x ...
```

### 2. Verify Python Dependencies

```bash
python -c "import openai, yaml, dotenv; print('All dependencies OK')"
```

### 3. Test LLM Connection

Create `test_llm.py`:
```python
from src.llm.client import LLMClient
from dotenv import load_dotenv

load_dotenv()

try:
    client = LLMClient()
    print(f"✓ Successfully connected to {client.provider}")
    print(f"✓ Using model: {client.model}")
except Exception as e:
    print(f"❌ Error: {e}")
```

Run:
```bash
python test_llm.py
```

### 4. Prepare Test Data

Create a test transcript file:

**input_videos/test.json:**
```json
{
  "transcript": [
    {"start": 0, "end": 30, "text": "Welcome to this tutorial on video processing."},
    {"start": 30, "end": 60, "text": "Today we'll learn about automated clipping systems."},
    {"start": 60, "end": 90, "text": "This technology uses AI to identify important segments."},
    {"start": 90, "end": 120, "text": "Let's see how it works in practice."},
    {"start": 120, "end": 150, "text": "First, we need to prepare our transcript data."},
    {"start": 150, "end": 180, "text": "Then we use an LLM to analyze the content."},
    {"start": 180, "end": 210, "text": "Finally, FFmpeg processes the actual video files."},
    {"start": 210, "end": 240, "text": "The result is high-quality short clips automatically generated."}
  ]
}
```

Add a corresponding video file: `input_videos/test.mp4`

### 5. Run a Test

```bash
# Dry run first (no video processing)
python src/main.py --dry-run

# If successful, run for real
python src/main.py --video input_videos/test.mp4
```

**Expected output:**
```
🎥 Automated Video Clipping System
============================================================
✓ FFmpeg found
🤖 Initializing LLM client...
✓ Using OPENAI (gpt-4-turbo-preview)
...
✅ Completed: test
   Generated 4 clips
Done! 🎉
```

### 6. Verify Output

Check `output_clips/` directory:
```
output_clips/
├── test_clip_1.mp4
├── test_clip_2.mp4
├── test_clip_3.mp4
└── test_clip_4.mp4
```

---

## Troubleshooting

### "Module not found" error

```bash
# Reinstall dependencies
pip install -r requirements.txt --force-reinstall
```

### "FFmpeg not found"

- Verify FFmpeg is in PATH: `echo %PATH%` (Windows) or `echo $PATH` (macOS/Linux)
- Try reinstalling FFmpeg
- On Windows, restart terminal after installation

### "API key not found"

- Check `.env` file exists in project root
- Verify API key is correct (no extra spaces)
- Ensure `LLM_PROVIDER` matches your key

### "Permission denied" errors

```bash
# Windows: Run as Administrator
# macOS/Linux: Use sudo or fix permissions
chmod +x src/main.py
```

### LLM API errors

- Check your API key is valid
- Verify you have credits/quota remaining
- Check internet connection
- Try reducing `batch_size` in config

### Video processing is slow

- Lower video resolution before processing
- Use `preset: ultrafast` in config (lower quality)
- Enable `parallel: true` (experimental)

---

## Next Steps

✅ Setup complete! You're ready to process videos.

**Recommended workflow:**
1. Start with 1-2 videos for testing
2. Review generated clips
3. Adjust config settings if needed
4. Process your full batch of 1,000 videos

**See also:**
- [QUICKSTART.md](QUICKSTART.md) - Quick reference guide
- [EXAMPLES.md](EXAMPLES.md) - Usage examples
- [README.md](README.md) - Full documentation

---

## Getting Help

If you encounter issues:

1. Check error messages carefully
2. Review this setup guide
3. Verify all prerequisites are installed
4. Test with sample data first
5. Check API provider status pages

**Common issues usually relate to:**
- Missing FFmpeg installation
- Invalid API keys
- Incorrect file paths
- Missing transcript files
