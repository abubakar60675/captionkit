"""Output formatters: SRT, VTT, ASS, JSON."""

from __future__ import annotations

import json
from dataclasses import asdict
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from captionkit.transcriber import TranscriptionResult


def _ts_srt(seconds: float) -> str:
    """Format seconds as SRT timestamp: HH:MM:SS,mmm"""
    h = int(seconds // 3600)
    m = int((seconds % 3600) // 60)
    s = int(seconds % 60)
    ms = round((seconds - int(seconds)) * 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def _ts_vtt(seconds: float) -> str:
    """Format seconds as VTT timestamp: HH:MM:SS.mmm"""
    h = int(seconds // 3600)
    m = int((seconds % 3600) // 60)
    s = int(seconds % 60)
    ms = round((seconds - int(seconds)) * 1000)
    return f"{h:02d}:{m:02d}:{s:02d}.{ms:03d}"


def _ts_ass(seconds: float) -> str:
    """Format seconds as ASS timestamp: H:MM:SS.cc"""
    h = int(seconds // 3600)
    m = int((seconds % 3600) // 60)
    s = int(seconds % 60)
    cs = round((seconds - int(seconds)) * 100)
    return f"{h}:{m:02d}:{s:02d}.{cs:02d}"


def to_srt(result: TranscriptionResult) -> str:
    """Convert transcription result to SRT format."""
    lines: list[str] = []
    for seg in result.segments:
        lines.append(str(seg.id))
        lines.append(f"{_ts_srt(seg.start)} --> {_ts_srt(seg.end)}")
        lines.append(seg.text)
        lines.append("")
    return "\n".join(lines)


def to_vtt(result: TranscriptionResult) -> str:
    """Convert transcription result to WebVTT format."""
    lines: list[str] = ["WEBVTT", ""]
    for seg in result.segments:
        lines.append(str(seg.id))
        lines.append(f"{_ts_vtt(seg.start)} --> {_ts_vtt(seg.end)}")
        lines.append(seg.text)
        lines.append("")
    return "\n".join(lines)


def to_ass(
    result: TranscriptionResult,
    *,
    font_name: str = "Arial",
    font_size: int = 20,
    primary_color: str = "&H00FFFFFF",
    outline_color: str = "&H00000000",
    back_color: str = "&H80000000",
    alignment: int = 2,
    margin_v: int = 30,
    play_res_x: int = 1920,
    play_res_y: int = 1080,
) -> str:
    """Convert transcription result to ASS (Advanced SubStation Alpha) format."""
    header = f"""[Script Info]
Title: CaptionKit
ScriptType: v4.00+
PlayResX: {play_res_x}
PlayResY: {play_res_y}
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,{font_name},{font_size},{primary_color},&H000000FF,{outline_color},{back_color},-1,0,0,0,100,100,0,0,1,2,1,{alignment},10,10,{margin_v},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"""

    events: list[str] = []
    for seg in result.segments:
        text = seg.text.replace("\n", "\\N")
        events.append(f"Dialogue: 0,{_ts_ass(seg.start)},{_ts_ass(seg.end)},Default,,0,0,0,,{text}")

    return header + "\n" + "\n".join(events) + "\n"


def to_ass_karaoke(
    result: TranscriptionResult,
    *,
    font_name: str = "Arial",
    font_size: int = 24,
    primary_color: str = "&H00FFFFFF",
    highlight_color: str = "&H0000FFFF",
    outline_color: str = "&H00000000",
    back_color: str = "&H80000000",
    alignment: int = 2,
    margin_v: int = 60,
    play_res_x: int = 1080,
    play_res_y: int = 1920,
) -> str:
    """Generate ASS with word-by-word karaoke highlighting for Shorts/Reels."""
    header = f"""[Script Info]
Title: CaptionKit Karaoke
ScriptType: v4.00+
PlayResX: {play_res_x}
PlayResY: {play_res_y}
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,{font_name},{font_size},{primary_color},&H000000FF,{outline_color},{back_color},-1,0,0,0,100,100,0,0,1,2,1,{alignment},10,10,{margin_v},1
Style: Highlight,{font_name},{font_size},{highlight_color},&H000000FF,{outline_color},{back_color},-1,0,0,0,100,100,0,0,1,2,1,{alignment},10,10,{margin_v},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"""

    events: list[str] = []
    for seg in result.segments:
        if not seg.words:
            text = seg.text.replace("\n", "\\N")
            events.append(
                f"Dialogue: 0,{_ts_ass(seg.start)},{_ts_ass(seg.end)},Default,,0,0,0,,{text}"
            )
            continue

        for i, word in enumerate(seg.words):
            parts: list[str] = []
            for j, w in enumerate(seg.words):
                if j == i:
                    parts.append(r"{\rHighlight}" + w.word + r"{\rDefault}")
                else:
                    parts.append(w.word)
            line = " ".join(parts)
            events.append(
                f"Dialogue: 0,{_ts_ass(word.start)},{_ts_ass(word.end)},Default,,0,0,0,,{line}"
            )

    return header + "\n" + "\n".join(events) + "\n"


def to_json(result: TranscriptionResult) -> str:
    """Convert transcription result to JSON."""
    return json.dumps(asdict(result), indent=2, ensure_ascii=False)


def write_all_formats(
    result: TranscriptionResult,
    output_dir: Path,
    stem: str,
    *,
    karaoke: bool = False,
    ass_kwargs: dict | None = None,
) -> dict[str, Path]:
    """Write SRT, VTT, ASS, and JSON files. Returns dict of format->path."""
    output_dir.mkdir(parents=True, exist_ok=True)
    ass_kwargs = ass_kwargs or {}

    paths: dict[str, Path] = {}

    srt_path = output_dir / f"{stem}.srt"
    srt_path.write_text(to_srt(result), encoding="utf-8")
    paths["srt"] = srt_path

    vtt_path = output_dir / f"{stem}.vtt"
    vtt_path.write_text(to_vtt(result), encoding="utf-8")
    paths["vtt"] = vtt_path

    ass_path = output_dir / f"{stem}.ass"
    if karaoke:
        ass_path.write_text(to_ass_karaoke(result, **ass_kwargs), encoding="utf-8")
    else:
        ass_path.write_text(to_ass(result, **ass_kwargs), encoding="utf-8")
    paths["ass"] = ass_path

    json_path = output_dir / f"{stem}.json"
    json_path.write_text(to_json(result), encoding="utf-8")
    paths["json"] = json_path

    return paths
