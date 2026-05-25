"""API routes for MOM generation."""

from __future__ import annotations

from fastapi import APIRouter, File, HTTPException, UploadFile

from app.services.mom_generator import MomGenerator

router = APIRouter(tags=["mom"])

MAX_FILE_SIZE = 25 * 1024 * 1024  # 25 MB (Whisper limit)


@router.post("/generate")
async def generate_mom(file: UploadFile = File(...)) -> dict:
    if not file.filename:
        raise HTTPException(status_code=400, detail="No file selected.")

    content = await file.read()
    if not content:
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")
    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=400,
            detail=f"File exceeds maximum size of {MAX_FILE_SIZE // (1024 * 1024)} MB.",
        )

    try:
        generator = MomGenerator()
        mom = await generator.process_file(file.filename, content)
        return {"success": True, "mom": mom}
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        message = str(exc)
        if "audio_too_short" in message or "Audio file is too short" in message:
            raise HTTPException(
                status_code=400,
                detail=(
                    "Audio file is too short (minimum 0.1 seconds). "
                    "Use a valid recording or test with samples/posh_inquiry_sample_short.wav "
                    "or posh_inquiry_sample.txt instead."
                ),
            ) from exc
        raise HTTPException(
            status_code=500,
            detail=f"Failed to generate MOM: {exc}",
        ) from exc
