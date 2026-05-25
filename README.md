# MOM Generator

Lightweight desktop-ready app that turns **secured audio** or **transcript files** into structured **Minutes of Meeting (MOM)** for POSH and workplace inquiries, using OpenAI (Whisper + GPT).

## Why Python?

| Criteria | Python (this app) | Node.js |
|----------|-------------------|---------|
| Footprint | Small FastAPI + static HTML | Heavier if Electron for desktop |
| OpenAI SDK | First-class | Good |
| Standalone `.exe` | PyInstaller (mature) | `pkg` / Electron (larger) |
| Audio + files | Simple `bytes` handling | Similar |

**Recommendation:** Python is the better fit for a lightweight API, minimal UI, and a single distributable `.exe`.

## Features

- Upload **audio** (MP3, WAV, M4A, etc.) or **transcript** (TXT, MD, JSON, SRT, VTT)
- REST API: `POST /api/generate` with multipart file upload
- Structured MOM with **header**, **footer**, **Speaker** and **Complainant** sections
- API key from `.env` (never committed)
- One-file desktop build for Windows via PyInstaller

## Quick start (development)

```bash
cd /path/to/MOM
python3 -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
# Edit .env and set OPENAI_API_KEY=sk-...

python run.py
```

Browser opens at **http://127.0.0.1:8765**. Upload a file and click **Generate MOM**.

## Configuration (`.env`)

```env
OPENAI_API_KEY=sk-your-key-here
OPENAI_TRANSCRIBE_MODEL=whisper-1
OPENAI_MOM_MODEL=gpt-4o-mini
HOST=127.0.0.1
PORT=8765
```

## API

**`POST /api/generate`**

- Content-Type: `multipart/form-data`
- Field: `file` (audio or transcript)
- Response: `{ "success": true, "mom": { ... } }`

Example with curl:

```bash
curl -X POST http://127.0.0.1:8765/api/generate \
  -F "file=@samples/posh_inquiry_sample.txt"
```

## Sample POSH test files

| File | Purpose |
|------|---------|
| `samples/posh_inquiry_sample.txt` | Full transcript — **fastest** test (no Whisper cost) |
| `samples/posh_inquiry_sample_short.wav` | ~19s audio — quick Whisper test |
| `samples/posh_inquiry_sample_short.m4a` | ~19s audio (M4A) |
| `samples/posh_inquiry_sample.wav` | ~2 min full audio test |
| `samples/posh_inquiry_sample.m4a` | ~2 min full audio (M4A) |

See `samples/SUPPORTED_FORMATS.md` for the complete list of upload formats.

Generate/regenerate sample audio (macOS):

```bash
python scripts/generate_sample_audio.py
```

## Build standalone `.exe` (Windows)

PyInstaller must run **on Windows** to produce a native `.exe`:

```bat
build_exe.bat
```

Output: `dist\MOMGenerator.exe`

**Team distribution:**

1. Share `MOMGenerator.exe`
2. Share `.env.example` renamed to `.env` beside the exe (each user adds their key, or you distribute a org key securely)
3. User double-clicks the exe → browser opens → upload file → generate MOM

On macOS/Linux, use `./build_exe.sh` (produces `dist/MOMGenerator`, not `.exe`).

## Security notes

- Treat uploads as **confidential**; files are read in memory and sent to OpenAI for transcription/summarization.
- Do not commit `.env` or real inquiry recordings to git.
- Run locally (`127.0.0.1`) so data does not traverse a public network unless you explicitly deploy otherwise.

## Project layout

```
MOM/
├── app/
│   ├── main.py              # FastAPI app + static serving
│   ├── routes.py            # POST /api/generate
│   └── services/
│       └── mom_generator.py # Whisper + GPT MOM logic
├── static/                  # UI (HTML/CSS/JS)
├── samples/                 # POSH test transcript + audio
├── run.py                   # Dev / exe entry point
├── mom_generator.spec       # PyInstaller config
├── build_exe.bat            # Windows build script
└── requirements.txt
```

## License

Internal use — configure per your organization's data handling policies.
