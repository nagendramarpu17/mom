#!/usr/bin/env python3
"""Generate POSH sample audio files (WAV + M4A) for testing Whisper upload."""

from __future__ import annotations

import shutil
import subprocess
import sys
import wave
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SAMPLES = ROOT / "samples"
TRANSCRIPT = SAMPLES / "posh_inquiry_sample.txt"

SHORT_TEXT = (
    "POSH inquiry meeting, fifteenth March twenty twenty six. "
    "IC Chairperson opened the confidential inquiry under the POSH Act. "
    "Complainant stated that on twenty eighth February a senior colleague made "
    "unwelcome comments and non-consensual contact, and reported to HR on third March. "
    "HR Representative confirmed interim relief and separate workstations by eighteenth March. "
    "IC Chairperson noted the respondent has seven working days to submit a written response."
)


def say_to_aiff(text: str, aiff_path: Path, rate: int = 180) -> None:
    if shutil.which("say") is None:
        raise RuntimeError("'say' command not found (macOS required for audio generation).")

    subprocess.run(
        ["say", "-o", str(aiff_path), "-r", str(rate), text],
        check=True,
    )
    if not aiff_path.is_file() or aiff_path.stat().st_size < 10_000:
        raise RuntimeError(
            f"Audio generation failed or produced empty file: {aiff_path}. "
            "Run this script outside restricted sandboxes."
        )


def aiff_to_wav(aiff_path: Path, wav_path: Path) -> float:
    if shutil.which("afconvert") is None:
        raise RuntimeError("'afconvert' not found (macOS required).")

    subprocess.run(
        ["afconvert", "-f", "WAVE", "-d", "LEI16", str(aiff_path), str(wav_path)],
        check=True,
    )
    with wave.open(str(wav_path)) as w:
        return w.getnframes() / w.getframerate()


def aiff_to_m4a(aiff_path: Path, m4a_path: Path) -> None:
    subprocess.run(
        ["afconvert", "-f", "m4af", "-d", "aac", str(aiff_path), str(m4a_path)],
        check=True,
    )


def full_transcript_text() -> str:
    if TRANSCRIPT.is_file():
        raw = TRANSCRIPT.read_text(encoding="utf-8")
        lines = [
            line
            for line in raw.splitlines()
            if line.strip()
            and not line.startswith("---")
            and not line.startswith("POSH INTERNAL")
            and not line.startswith("[End")
            and "Participants:" not in line
            and not line.startswith("- ")
        ]
        return " ".join(lines)[:3500]
    return SHORT_TEXT


def generate_pair(name: str, text: str) -> None:
    aiff = SAMPLES / f"{name}.aiff"
    wav = SAMPLES / f"{name}.wav"
    m4a = SAMPLES / f"{name}.m4a"

    print(f"Generating {name}...")
    say_to_aiff(text, aiff)
    duration = aiff_to_wav(aiff, wav)
    aiff_to_m4a(aiff, m4a)
    aiff.unlink(missing_ok=True)

    if duration < 0.1:
        raise RuntimeError(f"{wav} is too short ({duration}s). Whisper requires >= 0.1s.")

    print(f"  {wav.name}: {duration:.1f}s")
    print(f"  {m4a.name}: OK")


def main() -> int:
    SAMPLES.mkdir(parents=True, exist_ok=True)
    try:
        generate_pair("posh_inquiry_sample_short", SHORT_TEXT)
        generate_pair("posh_inquiry_sample", full_transcript_text())
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    print("\nDone. Test files in samples/:")
    print("  - posh_inquiry_sample.txt       (transcript, fastest)")
    print("  - posh_inquiry_sample_short.wav / .m4a  (~30s, quick audio)")
    print("  - posh_inquiry_sample.wav / .m4a        (full audio)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
