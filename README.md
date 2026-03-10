# Audio to Text Transcriber GUI

A simple desktop GUI for transcribing audio files to text using [OpenAI Whisper](https://github.com/openai/whisper).

## Features

- Browse and select audio files (MP3, WAV, M4A, OGG, FLAC, AAC, WMA, MP4, MKV, WebM)
- Choose from all five Whisper model sizes (tiny → large)
- Live progress indicator during transcription
- Save the resulting transcript to a `.txt` file
- Runs entirely offline after the model weights are downloaded

## Requirements

- Python 3.8+
- [ffmpeg](https://ffmpeg.org/) installed and on your `PATH`
- `openai-whisper` Python package

## Installation

```bash
# 1. Install ffmpeg (required by Whisper)
#    Ubuntu/Debian:
sudo apt install ffmpeg
#    macOS:
brew install ffmpeg
#    Windows: download from https://ffmpeg.org/download.html

# 2. Install Python dependencies
pip install -r requirements.txt
```

## Usage

```bash
python app.py
```

1. Click **Browse…** and select an audio file.
2. Choose a Whisper model size (larger = more accurate but slower).
3. Click **Transcribe** and wait for the result.
4. Optionally click **Save Text…** to export the transcript.

## Model sizes

| Model  | Size   | Speed   | Accuracy |
|--------|--------|---------|----------|
| tiny   | ~39 MB | fastest | lowest   |
| base   | ~74 MB | fast    | decent   |
| small  | 244 MB | medium  | good     |
| medium | 769 MB | slow    | high     |
| large  | 1.5 GB | slowest | best     |

Model weights are downloaded automatically on first use and cached in `~/.cache/whisper`.
