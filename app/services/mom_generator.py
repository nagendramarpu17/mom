"""OpenAI-powered transcription and MOM generation."""

from __future__ import annotations

import io
import json
import os
import re
from pathlib import Path

from openai import OpenAI

from app.config import get_openai_api_key

AUDIO_EXTENSIONS = {
    ".mp3", ".mp4", ".mpeg", ".mpga", ".m4a", ".wav", ".webm", ".ogg", ".flac", ".aac"
}
TEXT_EXTENSIONS = {".txt", ".md", ".csv", ".json", ".doc", ".docx", ".rtf", ".srt", ".vtt"}

MOM_SYSTEM_PROMPT = """You are an expert corporate secretary specializing in POSH (Prevention of Sexual Harassment)
and workplace inquiry documentation. Given a meeting transcript, produce structured Minutes of Meeting (MOM).

Return ONLY valid JSON with this exact schema:
{
  "title": "string - descriptive meeting title",
  "meeting_date": "string - date if mentioned, else 'Not specified'",
  "meeting_location": "string - location if mentioned, else 'Not specified'",
  "participants": ["list of participant names or roles mentioned"],
  "speaker_points": [
    {"heading": "short topic label", "content": "detailed point in formal language"}
  ],
  "complainant_points": [
    {"heading": "short topic label", "content": "detailed point in formal language"}
  ],
  "action_items": [
    {"owner": "person/role", "action": "what must be done", "due": "timeline if known or TBD"}
  ],
  "summary": "2-3 sentence executive summary of the meeting"
}

Rules:
- speaker_points: statements, clarifications, questions, and positions raised by the Internal Committee member(s), HR, management, or inquiry officer (the "Speaker" side).
- complainant_points: allegations, concerns, responses, and statements attributed to the complainant or aggrieved party.
- If roles are unclear, infer reasonably from context and label generically (e.g., "Complainant", "IC Chairperson").
- Use formal, neutral, factual language suitable for confidential HR records.
- Capture all materially important points; do not invent facts not present in the transcript.
- Keep headings concise (3-6 words)."""


class MomGenerator:
    def __init__(self) -> None:
        self.client = OpenAI(api_key=get_openai_api_key())
        self.transcribe_model = os.getenv("OPENAI_TRANSCRIBE_MODEL", "whisper-1")
        self.mom_model = os.getenv("OPENAI_MOM_MODEL", "gpt-4o-mini")

    @staticmethod
    def is_audio(filename: str) -> bool:
        return Path(filename).suffix.lower() in AUDIO_EXTENSIONS

    @staticmethod
    def is_text(filename: str) -> bool:
        return Path(filename).suffix.lower() in TEXT_EXTENSIONS

    async def transcribe_audio(self, filename: str, content: bytes) -> str:
        buffer = io.BytesIO(content)
        buffer.name = filename
        response = self.client.audio.transcriptions.create(
            model=self.transcribe_model,
            file=buffer,
            response_format="text",
        )
        return str(response).strip()

    async def read_transcript(self, filename: str, content: bytes) -> str:
        suffix = Path(filename).suffix.lower()
        text = content.decode("utf-8", errors="replace")

        if suffix == ".json":
            try:
                data = json.loads(text)
                if isinstance(data, dict) and "transcript" in data:
                    return str(data["transcript"]).strip()
                if isinstance(data, list):
                    return "\n".join(str(item) for item in data).strip()
            except json.JSONDecodeError:
                pass

        if suffix in {".srt", ".vtt"}:
            text = re.sub(
                r"\d{2}:\d{2}:\d{2}[,.]\d{3}\s*-->\s*\d{2}:\d{2}:\d{2}[,.]\d{3}",
                "",
                text,
            )
            text = re.sub(r"^\d+\s*$", "", text, flags=re.MULTILINE)
            text = re.sub(r"^WEBVTT.*$", "", text, flags=re.MULTILINE)

        cleaned = "\n".join(line.strip() for line in text.splitlines() if line.strip())
        return cleaned.strip()

    async def generate_mom(self, transcript: str) -> dict:
        response = self.client.chat.completions.create(
            model=self.mom_model,
            temperature=0.2,
            response_format={"type": "json_object"},
            messages=[
                {"role": "system", "content": MOM_SYSTEM_PROMPT},
                {
                    "role": "user",
                    "content": f"Transcript:\n\n{transcript}\n\nGenerate the MOM JSON.",
                },
            ],
        )
        raw = response.choices[0].message.content or "{}"
        return json.loads(raw)

    async def process_file(self, filename: str, content: bytes) -> dict:
        if self.is_audio(filename):
            transcript = await self.transcribe_audio(filename, content)
            source_type = "audio"
        elif self.is_text(filename):
            transcript = await self.read_transcript(filename, content)
            source_type = "transcript"
        else:
            raise ValueError(
                f"Unsupported file type '{Path(filename).suffix}'. "
                f"Upload audio ({', '.join(sorted(AUDIO_EXTENSIONS))}) "
                f"or transcript ({', '.join(sorted(TEXT_EXTENSIONS))})."
            )

        if not transcript.strip():
            raise ValueError("No readable content found in the uploaded file.")

        mom = await self.generate_mom(transcript)
        mom["source_type"] = source_type
        mom["transcript_preview"] = transcript[:500] + ("..." if len(transcript) > 500 else "")
        return mom
