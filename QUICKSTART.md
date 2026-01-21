# Quick Start Guide 🚀

## First Time Setup

### 1. Install FFmpeg (Required for audio processing)

**On macOS:**
```bash
brew install ffmpeg
```

If you don't have Homebrew, install it first from [brew.sh](https://brew.sh)

### 2. Create a Virtual Environment (Recommended)

```bash
python3 -m venv venv
source venv/bin/activate  # On macOS/Linux
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

This will install:
- Streamlit (web framework)
- OpenAI Whisper (speech recognition)
- gTTS (text-to-speech)
- Audio processing libraries
- And other dependencies

**Note:** The first installation may take a few minutes.

## Running the App

### Option 1: Use the Run Script (Easiest)

```bash
./run.sh
```

This will automatically:
- Create a virtual environment if needed
- Install requirements if needed
- Launch the app

### Option 2: Manual Launch

```bash
# Activate virtual environment (if using one)
source venv/bin/activate

# Run the app
streamlit run main.py
```

## Using the App

1. **Open Browser**: The app will automatically open at `http://localhost:8501`

2. **Select Topic**: Choose a practice topic from the sidebar (e.g., "Greetings", "Food & Drink")

3. **Get Sentence**: Click "🎲 New Sentence" to get a random Dutch sentence

4. **Listen**: Click "🔊 Play Correct Pronunciation" to hear how it should sound

5. **Record**: Click the microphone button to record yourself

6. **Get Feedback**: Click "✨ Check My Pronunciation" to see your results

## Features Overview

### Color-Coded Feedback
- 🟢 **Green**: You pronounced it correctly!
- 🔴 **Red**: Needs improvement (with correct word shown)
- 🟡 **Yellow**: You missed this word
- 🟠 **Orange**: You added an extra word

### Settings (Sidebar)
- **Topic Selection**: 10 different A1-level topics
- **Slow Pronunciation**: Enable for slower reference audio
- **Model Status**: See if Whisper AI model is loaded

## Tips for Best Results

1. **Quiet Environment**: Record in a quiet room for better recognition
2. **Clear Speech**: Speak clearly but naturally
3. **Practice Mode**: Use "🔄 Same Sentence" to retry the same sentence
4. **Slow Mode**: Enable slow pronunciation when learning new words

## Troubleshooting

### "Whisper model not loaded"
- Click "Load/Reload Whisper Model" in the sidebar
- First load downloads ~140MB model (one-time)

### No audio recording
- Check browser microphone permissions
- Use Chrome or Firefox for best compatibility

### Audio processing errors
- Ensure FFmpeg is installed correctly
- Run `ffmpeg -version` to verify

### Import errors
- Make sure you're in the virtual environment
- Run `pip install -r requirements.txt` again

## Performance Notes

- **First Run**: Whisper model downloads (~140MB) - only happens once
- **Model Loading**: Takes 5-10 seconds - only needed once per session
- **Transcription**: Takes 2-5 seconds per recording

## Next Steps

- Practice daily for best results!
- Try all 10 topics
- Track your accuracy scores
- Increase difficulty by disabling slow mode

## Need Help?

Check the [README.md](README.md) for detailed documentation or review [arch.md](arch.md) for technical architecture.

Happy learning! 🇳🇱
