# Streamlit Web Interface Guide

## 🚀 Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Run the Streamlit App

```bash
streamlit run app.py
```

The web interface will open automatically at: http://localhost:8501

## 📱 Using the Web Interface

### Step 1: Configure Settings (Sidebar)

**🤖 AI Provider:**
- Choose between OpenAI or Google Gemini
- Enter your API key
- Select the model to use

**✂️ Clip Settings:**
- Clips per video: 1-10 (default: 4)
- Target duration: 20-60 seconds (default: 35)
- Min/Max duration ranges

**🎥 Video Quality:**
- Encoding speed: ultrafast to slow
- Quality (CRF): 18-28 (lower = better quality)

**🖼️ Background (1080x1920):**
- Add vertical background for social media format (Instagram, TikTok, YouTube Shorts)
- Upload custom image or use solid color
- Adjust video position (center/top/bottom)
- Control video scale (50%-100%)
- Add text overlays (chapter name at top, company name at bottom)
- Customize text color and font size

### Step 2: Upload Files

**📤 Upload & Process Tab:**
1. Upload your video file (.mp4, .avi, .mov, .mkv)
2. Upload the corresponding transcript JSON file
3. Preview your transcript (optional)

### Step 3: Process Video

1. Click "🚀 Process Video" button
2. Watch the progress bar as it:
   - Parses transcript
   - Validates data
   - Analyzes with AI
   - Generates clips

### Step 4: View Results

**📊 Results & Analysis Tab:**
- View all generated clips
- Play clips directly in browser
- Download individual clips
- View AI analysis and reasoning
- Download full analysis JSON

## 🎨 Features

### Interactive Configuration
- Real-time settings adjustment
- Visual feedback for all operations
- System health checks

### Video Preview
- Preview clips in the browser
- Direct video playback
- Quality assessment before download

### AI Analysis
- See why each clip was selected
- View importance scores
- Full transcript context
- Download analysis reports

### Easy Downloads
- One-click clip downloads
- Batch download support
- Analysis JSON export

## 🔧 Advanced Features

### Batch Processing

To process multiple videos:
1. Upload first video and transcript
2. Process and download clips
3. Upload next video and transcript
4. Repeat

### Custom Configuration

The web interface uses the same backend as the CLI, so:
- Existing `config/config.yaml` settings are respected
- `.env` file API keys work automatically
- All backend features are available

### Analysis Review

The web interface provides:
- Visual clip cards with reasoning
- Timestamp information
- Duration validation
- Text previews

## 📊 Comparison: Web UI vs CLI

| Feature | Web Interface | Command Line |
|---------|--------------|--------------|
| **Ease of Use** | ✅ Point & click | ⚠️ Requires commands |
| **Visual Feedback** | ✅ Progress bars, previews | ⚠️ Text only |
| **Batch Processing** | ⚠️ One at a time | ✅ Bulk processing |
| **Configuration** | ✅ Interactive sliders | ⚠️ Edit YAML files |
| **Clip Preview** | ✅ Built-in player | ❌ External player |
| **Analysis Review** | ✅ Visual cards | ⚠️ JSON file |
| **Download** | ✅ One-click | ⚠️ File system |
| **Best For** | Single videos, testing | Large batches, automation |

## 🎯 Use Cases

### Perfect for Web Interface:
- ✅ Processing 1-10 videos
- ✅ Testing different settings
- ✅ Quick clip generation
- ✅ Preview before download
- ✅ Sharing with non-technical users

### Better for Command Line:
- ✅ Processing 100+ videos
- ✅ Automated workflows
- ✅ Scripted processing
- ✅ Server deployments
- ✅ CI/CD integration

## 🐛 Troubleshooting

### Port Already in Use

```bash
streamlit run app.py --server.port 8502
```

### FFmpeg Not Found

The web interface will show a warning. Install FFmpeg:
- Windows: `choco install ffmpeg`
- macOS: `brew install ffmpeg`
- Linux: `sudo apt install ffmpeg`

### API Key Issues

1. Check the key is correct (no extra spaces)
2. Verify you have credits/quota
3. Try the other provider (OpenAI ↔ Gemini)

### Upload Issues

- Max file size is 200MB by default
- Increase with: `streamlit run app.py --server.maxUploadSize 500`

## ⚙️ Configuration

### Customize Streamlit Settings

Create `.streamlit/config.toml`:

```toml
[server]
port = 8501
maxUploadSize = 500

[theme]
primaryColor = "#1f77b4"
backgroundColor = "#ffffff"
secondaryBackgroundColor = "#f0f2f6"
textColor = "#262730"
font = "sans serif"
```

### Environment Variables

The web interface reads from `.env`:

```env
OPENAI_API_KEY=sk-...
GEMINI_API_KEY=AIzaSy...
LLM_PROVIDER=openai
OPENAI_MODEL=gpt-4o-mini
```

## 🌐 Deployment

### Run Locally

```bash
streamlit run app.py
```

### Run on Network

```bash
streamlit run app.py --server.address 0.0.0.0
```

Access from other devices: `http://YOUR_IP:8501`

### Deploy to Cloud

**Streamlit Cloud (Free):**
1. Push code to GitHub
2. Go to share.streamlit.io
3. Connect repository
4. Add secrets (API keys)
5. Deploy!

**Other Options:**
- Heroku
- Google Cloud Run
- AWS EC2
- Digital Ocean

## 📝 Tips

1. **Start with dry run** - Test settings before processing
2. **Use Gemini for free** - Good quality, no cost
3. **Adjust quality vs speed** - CRF 23 with "fast" is a good balance
4. **Preview transcripts** - Ensure correct format before processing
5. **Download analysis** - Keep AI reasoning for review
6. **Add backgrounds for social media** - Use 1080x1920 vertical format for Instagram Reels, TikTok, YouTube Shorts

## 🖼️ Background Feature Guide

### When to Use Backgrounds

The background feature is perfect for:
- **Instagram Reels** (1080x1920 vertical format)
- **TikTok videos** (portrait orientation)
- **YouTube Shorts** (vertical video)
- **Stories format** (Instagram, Facebook)

### How to Use

1. **Enable Background**
   - Check "Add background to clips" in sidebar

2. **Choose Background Type**
   - **Upload Image**: Use custom PNG/JPG (recommended: 1080x1920px)
   - **Solid Color**: Pick any color using color picker

3. **Adjust Position**
   - **Center**: Video centered on background (default)
   - **Top**: Video aligned to top
   - **Bottom**: Video aligned to bottom

4. **Set Scale**
   - **0.5 (50%)**: Small video, more background visible
   - **0.9 (90%)**: Large video, less background (default)
   - **1.0 (100%)**: Maximum video size

5. **Add Text Overlays** (Optional)
   - Enter top text (e.g., "Chapter 1: Introduction")
   - Enter bottom text (e.g., "Your Company Name")
   - Choose text color (default: white)
   - Adjust font size (30-80px, default: 50)

### Best Practices

- **Image backgrounds**: Use high-quality 1080x1920 images for best results
- **Color backgrounds**: Black (#000000) or white (#FFFFFF) work well for most content
- **Scale setting**: 0.8-0.9 provides good balance between video and background
- **Position**: Center works best for most content types
- **Text overlays**: Keep text short and readable (max 30-40 characters)
- **Text color**: Use high contrast with background (white on dark, black on light)

### Example Workflow

1. Upload your horizontal video (e.g., 1920x1080)
2. Enable background feature
3. Upload 1080x1920 background image (or use solid color)
4. Set scale to 0.85
5. Position to center
6. Process video
7. Download vertical clips ready for social media!

### Technical Details

- Output resolution: **1080x1920** pixels (9:16 aspect ratio)
- Original video scaled to fit within background
- Audio preserved from original video
- High-quality encoding maintained

## 🔗 Quick Links

- **Main App**: `streamlit run app.py`
- **CLI Version**: `python src/main.py`
- **Documentation**: `README.md`
- **Setup Guide**: `SETUP.md`
- **Examples**: `EXAMPLES.md`

---

**Enjoy the web interface!** 🎉

For command-line bulk processing, use: `python src/main.py`
