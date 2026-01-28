# Automated Video Clipping System

> **Automatically generate 3-4 important clips per video using AI-powered transcript analysis**

An intelligent system that processes video transcripts with LLMs (OpenAI/Gemini) to identify the most important segments and automatically generates polished video clips using FFmpeg. Perfect for processing hundreds or thousands of videos at scale.

## 🎯 Problem Solved

- You have **1,000+ videos** (4-5 minutes each) with transcripts
- You want **3-4 highlight clips** per video (30-40 seconds each)
- You need **zero manual intervention** - fully automated
- Clips should feature the **most important/engaging content**

## ✨ Key Features

- **🤖 AI-Powered Selection**: Uses OpenAI GPT-4 or Google Gemini to intelligently select important segments
- **📏 Smart Duration Adjustment**: Automatically expands or trims segments to 30-40 seconds
- **⚡ Batch Processing**: Process hundreds of videos with one command
- **🎬 Professional Quality**: FFmpeg-based encoding with configurable quality settings
- **�️ Vertical Video Support**: Add backgrounds for 1080x1920 social media format (Instagram, TikTok, YouTube Shorts)- **📝 Text Overlays**: Add chapter names at top and company branding at bottom- **🌐 Web Interface**: User-friendly Streamlit UI for single-video processing
- **�📊 Progress Tracking**: Real-time feedback on processing status
- **🔧 Highly Configurable**: Easy YAML configuration for all parameters
- **💪 Production Ready**: Error handling, validation, and detailed logging

## 🚀 Quick Start (5 minutes)

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Setup API Key

```bash
# Copy example env file
copy .env.example .env

# Edit .env and add your API key
LLM_PROVIDER=openai
OPENAI_API_KEY=sk-your-key-here
```

### 3. Prepare Your Files

```
input_videos/
├── video1.mp4
├── video1.json  (transcript)
├── video2.mp4
├── video2.json
└── ...
```

**Transcript format:**
```json
{
  "transcript": [
    {"start": 0.0, "end": 5.2, "text": "Welcome to this tutorial"},
    {"start": 5.2, "end": 10.8, "text": "Today we'll cover..."}
  ]
}
```

### 4. Run

**Command Line (batch processing):**
```bash
python src/main.py
```

**Web Interface (single video):**
```bash
streamlit run app.py
```

**Output:** `output_clips/` directory with all generated clips

📖 **Full setup guide:** [SETUP.md](SETUP.md)  
🎓 **Examples:** [EXAMPLES.md](EXAMPLES.md)  
⚡ **Quick reference:** [QUICKSTART.md](QUICKSTART.md)  
🌐 **Web interface:** [STREAMLIT_GUIDE.md](STREAMLIT_GUIDE.md)

## 📁 Project Structure

```
video-clipper/
├── src/
│   ├── main.py              # Main entry point and orchestration
│   ├── transcript/
│   │   ├── parser.py        # JSON transcript parsing
│   │   └── validator.py     # Data validation
│   ├── llm/
│   │   ├── client.py        # Universal LLM client (OpenAI/Gemini)
│   │   └── summarizer.py    # Prompt engineering & segment selection
│   ├── video/
│   │   ├── clipper.py       # Duration adjustment logic
│   │   └── ffmpeg_wrapper.py # Video trimming with FFmpeg
│   └── utils/
│       └── timestamp.py     # Time format conversions
├── config/
│   └── config.yaml          # Configuration settings
├── data/
│   └── sample_transcript.json # Example transcript
├── tests/                   # Unit tests
├── .env.example             # API key template
├── requirements.txt         # Python dependencies
└── README.md               # This file
```

## 🛠️ How It Works

### End-to-End Workflow

```
1. INPUT
   ├── Video file (video1.mp4)
   └── Transcript (video1.json)
         ↓
2. TRANSCRIPT PARSING
   └── Parse & validate JSON
         ↓
3. LLM ANALYSIS
   ├── Send transcript to OpenAI/Gemini
   ├── LLM identifies 4 most important segments
   └── Returns timestamps + reasoning
         ↓
4. DURATION ADJUSTMENT
   ├── Expand segments < 30s
   ├── Trim segments > 40s
   └── Target: 35 seconds each
         ↓
5. VIDEO GENERATION
   └── FFmpeg trims video at exact timestamps
         ↓
6. OUTPUT
   ├── video1_clip_1.mp4
   ├── video1_clip_2.mp4
   ├── video1_clip_3.mp4
   └── video1_clip_4.mp4
```

### LLM Prompt Strategy

The system uses carefully engineered prompts that:
- Provide full transcript with timestamps
- Specify requirements (self-contained, engaging, important)
- Request structured JSON output
- Prioritize key insights, demonstrations, and impactful moments

**Example prompt excerpt:**
```
Select the 4 most important segments that:
1. Represent the most valuable content
2. Are approximately 35 seconds long
3. Are self-contained and make sense independently
4. Prioritize key insights, engaging storytelling, or clear demonstrations

Return JSON: [{"start_time": X, "end_time": Y, "reason": "...", ...}]
```

### Duration Adjustment Logic

```python
if duration < 30s:
    # Expand segment
    - Try expanding equally before/after
    - Respect transcript boundaries
    - Ensure minimum 30s

elif duration > 40s:
    # Trim segment
    - Trim from end to reach 35s target
    - Preserve beginning context

else:
    # Perfect - use as is
```

## ⚙️ Configuration

Edit `config/config.yaml`:

```yaml
# Clip settings
clip_duration:
  min: 30      # Minimum clip length
  max: 40      # Maximum clip length
  target: 35   # Ideal clip length

clips_per_video: 4  # How many clips to generate

# Paths
paths:
  input_videos: "input_videos"
  output_clips: "output_clips"

# FFmpeg quality
ffmpeg:
  codec: "libx264"
  preset: "fast"    # Options: ultrafast, fast, medium, slow
  crf: 23           # Quality: 0-51 (lower = better)

# LLM settings
llm:
  temperature: 0.3  # Lower = more consistent
```

## 📊 Performance & Costs

### Processing Speed
- **Per video:** 10-30 seconds (mostly LLM API latency)
- **1,000 videos:** 3-8 hours
- **Bottleneck:** LLM API response time

### API Costs

| Provider | Model | Cost per Video | 1,000 Videos |
|----------|-------|----------------|--------------|
| OpenAI | GPT-4 Turbo | ~$0.02 | ~$20 |
| OpenAI | GPT-3.5 Turbo | ~$0.001 | ~$1 |
| Google | Gemini Pro | Free* | Free* |

*Free tier: 60 requests/minute

## 🎯 Use Cases

- **📚 Educational Content**: Extract key concepts from lecture videos
- **🎤 Podcast Highlights**: Generate shareable clips from long-form content
- **🎥 Video Marketing**: Create social media snippets automatically
- **📺 Content Repurposing**: Turn long videos into short-form content
- **🎓 Course Creation**: Highlight important learning moments
- **📰 News Clips**: Extract significant statements or events

## 🔧 Advanced Usage

### Process Specific Video

```bash
python src/main.py --video input_videos/important.mp4
```

### Dry Run (Test Without Generating)

```bash
python src/main.py --dry-run
```

### Custom Clip Count

```bash
python src/main.py --clips 5
```

### Use Custom Config

```bash
python src/main.py --config config/custom.yaml
```

### Switch LLM Providers

Edit `.env`:
```env
# Use OpenAI
LLM_PROVIDER=openai
OPENAI_API_KEY=sk-...

# OR use Gemini
LLM_PROVIDER=gemini
GEMINI_API_KEY=...
```

## 🧪 Testing

```bash
# Run all tests
pytest tests/

# Run specific test file
pytest tests/test_transcript.py

# With coverage
pytest --cov=src tests/
```

## 📋 Requirements

- **Python:** 3.8+
- **FFmpeg:** Latest version ([Download](https://ffmpeg.org/download.html))
- **API Key:** OpenAI or Google Gemini
- **Dependencies:** See [requirements.txt](requirements.txt)

## 🐛 Troubleshooting

### "FFmpeg not found"
```bash
# Install FFmpeg and verify
ffmpeg -version
```

### "API key not found"
- Check `.env` file exists
- Verify API key is correct
- Ensure no extra spaces

### "No transcript found"
- Transcript must have same name as video
- Use `.json` extension
- Place in same directory or configure path

### LLM timeout errors
- Check internet connection
- Verify API key has credits
- Try reducing batch size

**Full troubleshooting:** [SETUP.md#troubleshooting](SETUP.md#troubleshooting)

## 📚 Documentation

| Document | Description |
|----------|-------------|
| [SETUP.md](SETUP.md) | Complete setup instructions |
| [QUICKSTART.md](QUICKSTART.md) | Quick reference guide |
| [EXAMPLES.md](EXAMPLES.md) | Usage examples & scenarios |
| [config/config.yaml](config/config.yaml) | Configuration reference |

## 🤝 Contributing

Contributions welcome! Areas for improvement:

- [ ] Parallel processing support
- [ ] Additional LLM providers (Anthropic, etc.)
- [ ] Web UI for easier usage
- [ ] Real-time progress dashboard
- [ ] Cloud storage integration
- [ ] Subtitle embedding in clips

## 📄 License

MIT License - feel free to use in commercial projects.

## 🙏 Acknowledgments

- **OpenAI** - GPT-4 for intelligent content analysis
- **Google** - Gemini API
- **FFmpeg** - Video processing engine

## 📞 Support

- **Issues:** Open a GitHub issue
- **Questions:** Check [EXAMPLES.md](EXAMPLES.md) and [SETUP.md](SETUP.md)
- **Feature Requests:** Submit via GitHub issues

---

**Made with ❤️ for content creators who need to scale**