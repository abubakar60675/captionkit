"""Transcription engine backed by faster-whisper."""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

from faster_whisper import WhisperModel


@dataclass
class WordSegment:
    """A single word with its timing."""

    word: str
    start: float
    end: float


@dataclass
class Segment:
    """A subtitle segment (one or more sentences)."""

    id: int
    start: float
    end: float
    text: str
    words: list[WordSegment] = field(default_factory=list)


@dataclass
class TranscriptionResult:
    """Full transcription output."""

    language: str
    language_probability: float
    segments: list[Segment]
    duration: float = 0.0


def _pick_device() -> tuple[str, str]:
    """Auto-detect the best available compute device."""
    device = os.environ.get("CAPTIONKIT_DEVICE", "").lower()
    if device:
        if device == "cuda":
            return "cuda", "float16"
        if device in ("mps", "apple"):
            return "cpu", "int8"
        return "cpu", "int8"

    try:
        import torch

        if torch.cuda.is_available():
            return "cuda", "float16"
    except ImportError:
        pass

    return "cpu", "int8"


def transcribe(
    file_path: str | Path,
    *,
    model_size: str = "base",
    language: str | None = None,
    translate: bool = False,
    device: str | None = None,
    compute_type: str | None = None,
    word_timestamps: bool = True,
) -> TranscriptionResult:
    """Transcribe an audio or video file using faster-whisper.

    Args:
        file_path: Path to the media file.
        model_size: Whisper model size (tiny, base, small, medium, large-v3).
        language: ISO 639-1 language code, or None for auto-detect.
        translate: If True, translate output to English.
        device: Compute device override (cpu, cuda).
        compute_type: Compute type override (int8, float16, float32).
        word_timestamps: Whether to include word-level timestamps.

    Returns:
        TranscriptionResult with segments and detected language.
    """
    file_path = Path(file_path)
    if not file_path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    if device is None or compute_type is None:
        auto_device, auto_ct = _pick_device()
        device = device or auto_device
        compute_type = compute_type or auto_ct

    model = WhisperModel(model_size, device=device, compute_type=compute_type)

    task = "translate" if translate else "transcribe"

    segments_gen, info = model.transcribe(
        str(file_path),
        language=language,
        task=task,
        word_timestamps=word_timestamps,
        vad_filter=True,
    )

    segments: list[Segment] = []
    for idx, seg in enumerate(segments_gen, start=1):
        words = []
        if seg.words:
            words = [WordSegment(word=w.word.strip(), start=w.start, end=w.end) for w in seg.words]

        segments.append(
            Segment(
                id=idx,
                start=seg.start,
                end=seg.end,
                text=seg.text.strip(),
                words=words,
            )
        )

    return TranscriptionResult(
        language=info.language,
        language_probability=info.language_probability,
        segments=segments,
        duration=info.duration,
    )
