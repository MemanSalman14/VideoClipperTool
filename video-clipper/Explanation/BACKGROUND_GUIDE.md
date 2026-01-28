# Background Image Guide for Vertical Videos

## 📐 Overview

The video clipping system now supports adding custom backgrounds to create **1080x1920 vertical videos** perfect for social media platforms like Instagram Reels, TikTok, and YouTube Shorts.

## 🎯 When to Use Backgrounds

### Perfect For:
- **Instagram Reels** (9:16 aspect ratio)
- **TikTok videos** (portrait format)
- **YouTube Shorts** (vertical video)
- **Instagram/Facebook Stories**
- **Snapchat content**

### Why Use Backgrounds:
- Convert horizontal videos to vertical format
- Add branding with custom backgrounds
- Create consistent visual style across clips
- Make videos more engaging for mobile viewers
- Optimize for social media algorithms

## 🖼️ Creating Background Images

### Recommended Specifications

- **Resolution**: 1080 x 1920 pixels (width x height)
- **Aspect Ratio**: 9:16 (vertical/portrait)
- **Format**: PNG or JPEG
- **File Size**: < 5MB for best performance
- **Color Space**: RGB
- **Text-Safe Areas**: Keep top 200px and bottom 200px clear if using text overlays

### Design Tips

1. **Keep it Simple**
   - Avoid busy patterns that compete with video
   - Use solid colors or subtle gradients
   - Consider brand colors
   - Leave space for text overlays if needed

2. **Safe Zones**
   - Leave space in center where video will appear
   - Keep top 200px and bottom 200px free for text overlays
   - Keep important graphics in corners
   - Remember video will cover 80-90% of background

3. **Color Choices**
   - **Black (#000000)**: Professional, high contrast, great for white text
   - **White (#FFFFFF)**: Clean, minimalist, use dark text
   - **Brand colors**: Company identity
   - **Gradients**: Modern, dynamic look

4. **Branding Elements**
   - Don't add text to image if using text overlay feature
   - Logo in middle corners (avoid top/bottom if using text)
   - Keep text readable but not distracting

## 🎨 Example Background Ideas

### 1. Solid Black Background
```
Perfect for: Professional content, tutorials, tech reviews
Why: High contrast, makes video pop, universally safe
```

### 2. Brand Gradient
```
Perfect for: Company content, promotional videos
Why: Reinforces brand identity, looks modern
```

### 3. Blurred Extended Background
```
Perfect for: Landscape videos converted to vertical
Why: Extends video edges naturally, cohesive look
How: Take screenshot from video, blur heavily, use as background
```

### 4. Minimal Pattern
```
Perfect for: Educational content, vlogs
Why: Adds visual interest without distraction
Example: Subtle geometric patterns, light textures
```

## 🛠️ Creating Backgrounds

### Using Photoshop/GIMP:

1. Create new document: 1080 x 1920 px
2. Fill with solid color or gradient
3. Add logo/branding (optional)
4. Export as PNG or JPEG
5. File → Export → Export As

### Using Canva (Free):

1. Create custom size: 1080 x 1920 px
2. Choose "Instagram Story" template
3. Select background color/gradient
4. Add text/logo if desired
5. Download as PNG or JPEG

### Using Python (Programmatic):

```python
from PIL import Image

# Create solid color background
width, height = 1080, 1920
color = (0, 0, 0)  # Black RGB
img = Image.new('RGB', (width, height), color)
img.save('background_black.png')

# Create gradient background
from PIL import ImageDraw

img = Image.new('RGB', (width, height))
draw = ImageDraw.Draw(img)

for i in range(height):
    # Gradient from blue to purple
    r = int(75 + (i / height) * 75)
    g = int(0 + (i / height) * 100)
    b = int(130 - (i / height) * 30)
    draw.line([(0, i), (width, i)], fill=(r, g, b))

img.save('background_gradient.png')
```

## 📱 Using in Streamlit Interface

### Step-by-Step:

1. **Enable Background**
   - Open Streamlit app (`streamlit run app.py`)
   - In sidebar, check "Add background to clips"

2. **Upload Background**
   - Select "Upload Image"
   - Click "Upload Background Image"
   - Choose your 1080x1920 PNG/JPEG file

3. **Adjust Settings**
   - **Position**: Where video sits on background
     - `center`: Video centered (most common)
     - `top`: Video at top of frame
     - `bottom`: Video at bottom of frame
   
   - **Scale**: How large video appears
     - `0.5` (50%): Small video, more background
     - `0.8` (80%): Good balance
     - `0.9` (90%): Large video (recommended)
     - `1.0` (100%): Maximum size

4. **Process Video**
   - Upload video and transcript
   - Click "Process Video"
   - Download vertical clips with background

### Alternative: Solid Color

Instead of uploading image:
1. Select "Solid Color"
2. Use color picker to choose color
3. System generates background automatically
4. Adjust position and scale as needed

### Text Overlays

Add chapter names, titles, or company branding:

1. **Top Text** (e.g., Chapter Name)
   - Enter text in "Top Text" field
   - Appears at top of background
   - Useful for episode/chapter titles
   - Example: "Chapter 1: Introduction"

2. **Bottom Text** (e.g., Company Name)
   - Enter text in "Bottom Text" field
   - Appears at bottom of background
   - Useful for branding/attribution
   - Example: "YourCompany.com"

3. **Text Customization**
   - **Color**: Choose any color (default: white)
   - **Size**: Adjust from 30-80px (default: 50px)
   - **Position**: Automatically centered horizontally

**Text Best Practices:**
- Keep text short (max 30-40 characters)
- Use high contrast colors (white on dark, black on light)
- Test readability on mobile devices
- Avoid special characters that may cause issues
- Font: Arial (system default)

**Text Layout Example:**
```
┌─────────────────┐
│  Chapter 1      │  ← Top Text (centered)
│                 │
│   ┌─────────┐   │
│   │         │   │
│   │  VIDEO  │   │  ← Your video content
│   │         │   │
│   └─────────┘   │
│                 │
│  Company.com    │  ← Bottom Text (centered)
└─────────────────┘
```

## 🎬 Video Settings Guide

### Position Examples:

**Center** (default):
```
┌─────────────┐
│             │
│   [VIDEO]   │  ← Video centered vertically
│             │
└─────────────┘
```

**Top**:
```
┌─────────────┐
│   [VIDEO]   │  ← Video at top
│             │
│             │
└─────────────┘
```

**Bottom**:
```
┌─────────────┐
│             │
│             │
│   [VIDEO]   │  ← Video at bottom
└─────────────┘
```

### Scale Examples:

**Scale 0.5** (50%):
```
┌─────────────┐
│             │
│   [small]   │  ← Lots of background visible
│             │
└─────────────┘
```

**Scale 0.9** (90%):
```
┌─────────────┐
│             │
│  [LARGER]   │  ← Less background visible
│             │
└─────────────┘
```

## 💡 Best Practices

### DO:
✅ Use consistent backgrounds for video series  
✅ Test different scales to find sweet spot  
✅ Keep backgrounds simple and non-distracting  
✅ Use high-resolution images (1080x1920)  
✅ Consider your target platform's guidelines  
✅ Preview clips before bulk processing  

### DON'T:
❌ Use low-resolution images (they'll look pixelated)  
❌ Add too much text (competes with video)  
❌ Use busy patterns (distracts from content)  
❌ Ignore safe zones (video covers middle area)  
❌ Forget to test on mobile devices  

## 🔍 Troubleshooting

### Background looks pixelated
- **Solution**: Use higher resolution image (exactly 1080x1920)
- Check image quality before upload

### Video too small/large
- **Solution**: Adjust scale slider
- Recommended: 0.85 - 0.95 for most content

### Background file too large
- **Solution**: Compress image using:
  - TinyPNG.com
  - Photoshop "Save for Web"
  - ImageOptim (Mac)
  - GIMP export with lower quality

### Colors look wrong
- **Solution**: Ensure RGB color space (not CMYK)
- Use sRGB profile for web content

## 📊 Platform-Specific Guidelines

### Instagram Reels
- Ratio: 9:16 (1080x1920)
- Recommended scale: 0.85-0.90
- Position: Center
- Background: Brand colors or solid

### TikTok
- Ratio: 9:16 (1080x1920)
- Recommended scale: 0.90-0.95
- Position: Center
- Background: Dynamic, trendy colors

### YouTube Shorts
- Ratio: 9:16 (1080x1920)
- Recommended scale: 0.88-0.92
- Position: Center
- Background: Clean, professional

## 🎯 Example Workflows

### Workflow 1: Brand Consistency
1. Create branded background in Canva (1080x1920)
2. Add logo in top corner
3. Use brand colors
4. Save as PNG
5. Use for all videos in series

### Workflow 2: Quick Solid Color
1. Enable background in Streamlit
2. Select "Solid Color"
3. Pick black or white
4. Set scale to 0.9
5. Process immediately

### Workflow 3: Extended Video Look
1. Take screenshot from video
2. Upscale to 1080x1920
3. Apply heavy Gaussian blur (50-100px)
4. Use as background
5. Video blends naturally with background

## 🔗 Resources

### Free Design Tools:
- **Canva**: canva.com (free templates)
- **Photopea**: photopea.com (Photoshop alternative)
- **GIMP**: gimp.org (open source)
- **Pixlr**: pixlr.com (online editor)

### Free Stock Images (for backgrounds):
- **Unsplash**: unsplash.com
- **Pexels**: pexels.com
- **Pixabay**: pixabay.com

### Color Tools:
- **Coolors**: coolors.co (color palettes)
- **Adobe Color**: color.adobe.com
- **Paletton**: paletton.com

## 📖 Additional Documentation

- **Streamlit Guide**: [STREAMLIT_GUIDE.md](STREAMLIT_GUIDE.md)
- **Main README**: [README.md](README.md)
- **Setup Instructions**: [SETUP.md](SETUP.md)
- **Examples**: [EXAMPLES.md](EXAMPLES.md)

---

**Need help?** Check the main documentation or open an issue on GitHub.
