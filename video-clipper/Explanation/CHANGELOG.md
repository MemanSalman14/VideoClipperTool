# Changelog

All notable changes to the Automated Video Clipping System.

## [1.2.0] - 2024-01-08

### 🎉 New Features

#### Text Overlay Support for Backgrounds
- Added text overlay functionality for vertical videos
- Support for top text (chapter names, titles, episode numbers)
- Support for bottom text (company names, branding, URLs)
- Customizable text color with color picker
- Adjustable font size (30-80px)
- Text automatically centered horizontally
- High-contrast text rendering for readability

**Use Cases:**
- Chapter/episode titles at top
- Company branding at bottom
- Course lesson identifiers
- Series names and numbers
- Website URLs and social handles

**Key Features:**
- FFmpeg drawtext filter integration
- Automatic text escaping for special characters
- Smart positioning with padding
- Works with both image and solid color backgrounds
- Optional - works independently (can use just top, just bottom, or both)

**Technical Implementation:**
- Uses FFmpeg's `drawtext` filter
- Arial font (system default)
- Centered horizontal alignment
- Configurable vertical positioning with padding
- Color format: Hex (#FFFFFF) converted to FFmpeg format (0xFFFFFF)

**UI Updates:**
- Two text input fields in Streamlit sidebar
- Color picker for text color selection
- Font size slider (30-80px range)
- Real-time preview in browser

## [1.1.0] - 2024-01-XX

### 🎉 New Features

#### Vertical Video Background Support
- Added support for 1080x1920 vertical video format (perfect for social media)
- New background composition module (`src/video/background_composer.py`)
- Support for custom image backgrounds (PNG/JPEG)
- Support for solid color backgrounds with color picker
- Configurable video positioning (center, top, bottom)
- Adjustable video scaling (50%-100%)
- Fully integrated into Streamlit web interface

**Use Cases:**
- Instagram Reels
- TikTok videos
- YouTube Shorts
- Instagram/Facebook Stories
- Snapchat content

**Key Files Added:**
- `src/video/background_composer.py` - Core background composition logic
- `BACKGROUND_GUIDE.md` - Comprehensive guide for creating and using backgrounds

**Key Files Modified:**
- `app.py` - Added UI controls and processing integration
- `STREAMLIT_GUIDE.md` - Added background feature documentation
- `README.md` - Updated feature list
- `EXAMPLES.md` - Added background usage examples
- `QUICKSTART.md` - Added web interface quick start

### 📚 Documentation

- Created comprehensive [BACKGROUND_GUIDE.md](BACKGROUND_GUIDE.md) with:
  - Background image creation tutorials
  - Platform-specific guidelines (Instagram, TikTok, YouTube)
  - Design best practices
  - Troubleshooting guide
  - Example workflows

### 🔧 Technical Details

**Background Composer (`background_composer.py`):**
- `add_background_to_video()`: Main composition function using FFmpeg filter_complex
- `create_solid_background()`: Generates solid color backgrounds programmatically
- Support for precise positioning and scaling
- Preserves audio from original video
- High-quality output with configurable encoding

**Streamlit Integration:**
- New sidebar section: "🖼️ Background (1080x1920)"
- Background type selector: Upload Image vs Solid Color
- File uploader for custom backgrounds
- Color picker for solid backgrounds
- Position selector (center/top/bottom)
- Scale slider (0.5-1.0)
- Temporary file management for backgrounds
- Error handling with fallback to original clips

## [1.0.0] - 2024-01-XX

### 🎉 Initial Release

#### Core Features
- AI-powered video clip selection using OpenAI GPT-4 or Google Gemini
- Automatic transcript parsing with support for multiple JSON formats
- Smart duration adjustment (expand/trim to target length)
- FFmpeg-based video trimming with high-quality encoding
- Batch processing for multiple videos
- Command-line interface for automation

#### Web Interface
- Streamlit-based web UI (`app.py`)
- File upload for videos and transcripts
- Real-time processing progress
- In-browser clip preview
- One-click downloads
- AI analysis visualization

#### Backend Modules
- `src/transcript/parser.py` - Multi-format JSON transcript parsing
- `src/transcript/validator.py` - Segment validation
- `src/llm/client.py` - Universal LLM client (OpenAI/Gemini)
- `src/llm/summarizer.py` - AI-powered clip selection with reasoning
- `src/video/clipper.py` - Duration adjustment logic
- `src/video/ffmpeg_wrapper.py` - Video processing wrapper
- `src/utils/timestamp.py` - Time format utilities

#### Configuration
- YAML-based configuration (`config/config.yaml`)
- Environment variable support (`.env`)
- Flexible LLM provider selection
- Customizable clip parameters
- FFmpeg quality settings

#### Documentation
- `README.md` - Main documentation
- `SETUP.md` - Installation and setup guide
- `EXAMPLES.md` - Usage examples and workflows
- `QUICKSTART.md` - Quick start guide
- `STREAMLIT_GUIDE.md` - Web interface guide
- `COMMANDS.md` - CLI command reference

#### Testing
- Unit tests for transcript parsing
- LLM integration tests
- Video processing tests

#### Supported Formats

**Transcript Formats:**
- Format 1: `{"transcript": [...]}`
- Format 2: `{"segments": [...]}`
- Format 3: Direct array `[...]`
- Nested formats with "array" wrappers

**Video Formats:**
- MP4, AVI, MOV, MKV
- Any format supported by FFmpeg

**LLM Providers:**
- OpenAI (GPT-4o-mini, GPT-4o, GPT-3.5-turbo)
- Google Gemini (gemini-1.5-flash, gemini-pro)

### 📊 Performance

- Processing time: 10-30 seconds per video
- Batch processing: 1,000 videos in 3-8 hours
- Cost: $0-0.02 per video (depending on provider)

---

## Legend

- 🎉 New Features
- 🔧 Improvements
- 🐛 Bug Fixes
- 📚 Documentation
- ⚠️ Breaking Changes
- 🗑️ Deprecated

## Version Numbering

We use [Semantic Versioning](https://semver.org/):
- MAJOR version: Incompatible API changes
- MINOR version: New functionality (backwards compatible)
- PATCH version: Bug fixes (backwards compatible)
