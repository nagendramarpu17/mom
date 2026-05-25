# Supported file formats

## Audio (transcribed via OpenAI Whisper)

| Extension | Format | Notes |
|-----------|--------|--------|
| `.mp3` | MPEG audio | Most common; recommended for testing |
| `.mp4` | MPEG-4 audio/video | Audio track is transcribed |
| `.mpeg` | MPEG audio | |
| `.mpga` | MPEG audio | |
| `.m4a` | AAC / Apple audio | |
| `.wav` | WAV (PCM) | Uncompressed |
| `.webm` | WebM audio | |
| `.ogg` | Ogg Vorbis | |
| `.flac` | FLAC lossless | |
| `.aac` | AAC raw | |

**Whisper requirements (OpenAI):**
- Minimum duration: **0.1 seconds**
- Maximum file size: **25 MB**
- Use clear speech; avoid empty or corrupted files

## Transcript (read directly, no Whisper)

| Extension | Format |
|-----------|--------|
| `.txt` | Plain text |
| `.md` | Markdown |
| `.csv` | CSV text |
| `.json` | JSON (`transcript` field or array) |
| `.srt` | SubRip subtitles |
| `.vtt` | WebVTT subtitles |
| `.doc` | Word (plain read as bytes; prefer `.txt` for best results) |
| `.docx` | Word XML |
| `.rtf` | Rich text |

## Sample test files in this folder

| File | Type | Approx. length | Best for |
|------|------|----------------|----------|
| `posh_inquiry_sample.txt` | Transcript | — | Fastest test (no API transcription cost) |
| `posh_inquiry_sample_short.wav` | Audio | ~25–35 sec | Quick audio test |
| `posh_inquiry_sample_short.m4a` | Audio | ~25–35 sec | Quick audio test (M4A) |
| `posh_inquiry_sample.wav` | Audio | ~2 min | Full audio test |
| `posh_inquiry_sample.m4a` | Audio | ~2 min | Full audio test (M4A) |

Regenerate audio samples (macOS):

```bash
python scripts/generate_sample_audio.py
```
