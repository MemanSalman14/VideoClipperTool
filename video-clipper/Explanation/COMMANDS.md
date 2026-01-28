# Command Reference

## Installation

```bash
# Install dependencies
pip install -r requirements.txt

# Verify FFmpeg
ffmpeg -version
```

## Configuration

```bash
# Create environment file
copy .env.example .env

# Edit .env and add:
LLM_PROVIDER=openai
OPENAI_API_KEY=sk-your-key-here
```

## Running

```bash
# Process all videos in input_videos/
python src/main.py

# Process specific video
python src/main.py --video input_videos/myvideo.mp4

# Dry run (test without generating clips)
python src/main.py --dry-run

# Generate 5 clips per video instead of 4
python src/main.py --clips 5

# Use custom config file
python src/main.py --config config/custom.yaml

# Help
python src/main.py --help
```

## Directory Structure

```bash
# Create directories
mkdir input_videos
mkdir output_clips

# Required structure:
input_videos/
├── video1.mp4
├── video1.json
├── video2.mp4
└── video2.json

# After processing:
output_clips/
├── video1_clip_1.mp4
├── video1_clip_2.mp4
├── video1_clip_3.mp4
├── video1_clip_4.mp4
├── video2_clip_1.mp4
└── ...
```

## Testing

```bash
# Run all tests
pytest tests/

# Run specific test
pytest tests/test_transcript.py

# With verbose output
pytest -v tests/

# With coverage
pytest --cov=src tests/
```

## Troubleshooting

```bash
# Check Python version
python --version

# Check FFmpeg
ffmpeg -version

# Check dependencies
pip list | grep -E "openai|yaml|ffmpeg"

# Test LLM connection
python -c "from src.llm.client import LLMClient; from dotenv import load_dotenv; load_dotenv(); client = LLMClient(); print(f'✓ {client.provider}')"

# Reinstall dependencies
pip install -r requirements.txt --force-reinstall
```

## Configuration Files

### .env
```env
LLM_PROVIDER=openai
OPENAI_API_KEY=sk-...
OPENAI_MODEL=gpt-4-turbo-preview
```

### config/config.yaml (key settings)
```yaml
clip_duration:
  min: 30
  max: 40
  target: 35

clips_per_video: 4

paths:
  input_videos: "input_videos"
  output_clips: "output_clips"

ffmpeg:
  codec: "libx264"
  preset: "fast"
  crf: 23
```

## Quick Examples

### Process 1 video for testing
```bash
python src/main.py --video input_videos/test.mp4 --dry-run
```

### Process batch with progress
```bash
python src/main.py
```

### Switch to Gemini
```bash
# Edit .env
LLM_PROVIDER=gemini
GEMINI_API_KEY=your-gemini-key
```

## File Formats

### Transcript JSON (3 accepted formats)

**Format 1:**
```json
{
  "transcript": [
    {"start": 0, "end": 5, "text": "..."}
  ]
}
```

**Format 2:**
```json
{
  "segments": [
    {"start": 0, "end": 5, "text": "..."}
  ]
}
```

**Format 3:**
```json
[
  {"start": 0, "end": 5, "text": "..."}
]
```

## Common Workflows

### First Time Setup
```bash
cd video-clipper
pip install -r requirements.txt
copy .env.example .env
# Edit .env with your API key
mkdir input_videos output_clips
```

### Regular Usage
```bash
# 1. Add videos + transcripts to input_videos/
# 2. Run processing
python src/main.py
# 3. Check output_clips/ for results
```

### Before Big Batch
```bash
# Test with dry run
python src/main.py --dry-run

# Test with 1 video
python src/main.py --video input_videos/test.mp4

# Process full batch
python src/main.py
```

## Performance Tips

```yaml
# Fast, lower quality
ffmpeg:
  preset: "ultrafast"
  crf: 28

# Slow, high quality
ffmpeg:
  preset: "slow"
  crf: 18

# Balanced (default)
ffmpeg:
  preset: "fast"
  crf: 23
```

## Getting Help

```bash
# Command help
python src/main.py --help

# Documentation
# - SETUP.md - Full setup guide
# - QUICKSTART.md - Quick reference
# - EXAMPLES.md - Usage examples
# - README.md - Overview
```
