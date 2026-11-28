"""Burn captions into video using ffmpeg with ASS subtitles."""

from __future__ import annotations

import shutil
import subprocess
from dataclasses import dataclass
from pathlib import Path

FONT_FALLBACK_LIST = [
    "Arial",
    "Noto Sans",
    "Noto Sans CJK SC",
    "Noto Sans CJK TC",
    "Noto Sans CJK JP",
    "Noto Sans CJK KR",
    "Noto Sans Arabic",
    "Noto Sans Devanagari",
    "Noto Sans Bengali",
    "Noto Sans Thai",
    "DejaVu Sans",
]


@dataclass
class BurnPreset:
    """A named preset for caption burning."""

    name: str
    font_name: str
    font_size: int
    primary_color: str
    outline_color: str
    back_color: str
    alignment: int
    margin_v: int
    play_res_x: int
    play_res_y: int
    bold: bool
    karaoke: bool
    highlight_color: str


PRESETS: dict[str, BurnPreset] = {
    "clean": BurnPreset(
        name="clean",
        font_name="Arial",
        font_size=20,
        primary_color="&H00FFFFFF",
        outline_color="&H00000000",
        back_color="&H80000000",
        alignment=2,
        margin_v=30,
        play_res_x=1920,
        play_res_y=1080,
        bold=False,
        karaoke=False,
        highlight_color="&H00FFFFFF",
    ),
    "minimal": BurnPreset(
        name="minimal",
        font_name="Arial",
        font_size=18,
        primary_color="&H00FFFFFF",
        outline_color="&H40000000",
        back_color="&H00000000",
        alignment=2,
        margin_v=20,
        play_res_x=1920,
        play_res_y=1080,
        bold=False,
        karaoke=False,
        highlight_color="&H00FFFFFF",
    ),
    "shorts": BurnPreset(
        name="shorts",
        font_name="Arial",
        font_size=22,
        primary_color="&H00FFFFFF",
        outline_color="&H00000000",
        back_color="&H80000000",
        alignment=2,
        margin_v=50,
        play_res_x=1080,
        play_res_y=1920,
        bold=True,
        karaoke=False,
        highlight_color="&H00FFFFFF",
    ),
    "shorts-karaoke": BurnPreset(
        name="shorts-karaoke",
        font_name="Arial",
        font_size=24,
        primary_color="&H00FFFFFF",
        outline_color="&H00000000",
        back_color="&H80000000",
        alignment=2,
        margin_v=60,
        play_res_x=1080,
        play_res_y=1920,
        bold=True,
        karaoke=True,
        highlight_color="&H0000FFFF",
    ),
    "reels": BurnPreset(
        name="reels",
        font_name="Arial",
        font_size=22,
        primary_color="&H00FFFFFF",
        outline_color="&H00000000",
        back_color="&H64000000",
        alignment=2,
        margin_v=55,
        play_res_x=1080,
        play_res_y=1920,
        bold=True,
        karaoke=False,
        highlight_color="&H00FFFFFF",
    ),
    "reels-karaoke": BurnPreset(
        name="reels-karaoke",
        font_name="Arial",
        font_size=24,
        primary_color="&H00FFFFFF",
        outline_color="&H00000000",
        back_color="&H64000000",
        alignment=2,
        margin_v=60,
        play_res_x=1080,
        play_res_y=1920,
        bold=True,
        karaoke=True,
        highlight_color="&H0042D4FF",
    ),
    "tiktok": BurnPreset(
        name="tiktok",
        font_name="Arial",
        font_size=24,
        primary_color="&H00FFFFFF",
        outline_color="&H00000000",
        back_color="&H80000000",
        alignment=2,
        margin_v=55,
        play_res_x=1080,
        play_res_y=1920,
        bold=True,
        karaoke=False,
        highlight_color="&H00FFFFFF",
    ),
    "tiktok-karaoke": BurnPreset(
        name="tiktok-karaoke",
        font_name="Arial",
        font_size=26,
        primary_color="&H00FFFFFF",
        outline_color="&H00000000",
        back_color="&H80000000",
        alignment=2,
        margin_v=60,
        play_res_x=1080,
        play_res_y=1920,
        bold=True,
        karaoke=True,
        highlight_color="&H0000BFFF",
    ),
}


def _find_ffmpeg() -> str:
    """Locate the ffmpeg binary."""
    path = shutil.which("ffmpeg")
    if path is None:
        raise RuntimeError("ffmpeg not found. Install it: https://ffmpeg.org/download.html")
    return path


def _build_fontsdir_arg() -> list[str]:
    """Build fontsdir argument for ASS rendering if system fonts exist."""
    for fonts_dir in ["/usr/share/fonts", "/usr/local/share/fonts", Path.home() / ".fonts"]:
        if Path(fonts_dir).is_dir():
            return [f"fontsdir={fonts_dir}"]
    return []


def burn_captions(
    video_path: str | Path,
    ass_path: str | Path,
    output_path: str | Path | None = None,
    *,
    overwrite: bool = False,
) -> Path:
    """Burn ASS subtitles into a video file using ffmpeg.

    Args:
        video_path: Input video file.
        ass_path: ASS subtitle file.
        output_path: Output video file. Defaults to <stem>_captioned.<ext>.
        overwrite: Whether to overwrite existing output.

    Returns:
        Path to the output video.
    """
    video_path = Path(video_path)
    ass_path = Path(ass_path)

    if not video_path.exists():
        raise FileNotFoundError(f"Video not found: {video_path}")
    if not ass_path.exists():
        raise FileNotFoundError(f"ASS file not found: {ass_path}")

    if output_path is None:
        output_path = video_path.parent / f"{video_path.stem}_captioned{video_path.suffix}"
    output_path = Path(output_path)

    if output_path.exists() and not overwrite:
        raise FileExistsError(f"Output already exists: {output_path}. Use --overwrite to replace.")

    ffmpeg = _find_ffmpeg()

    ass_escaped = str(ass_path).replace(":", r"\:").replace("'", r"\'")
    fontsdir = _build_fontsdir_arg()
    subtitles_filter = f"ass={ass_escaped}"
    if fontsdir:
        subtitles_filter += f":{fontsdir[0]}"

    cmd = [
        ffmpeg,
        "-y" if overwrite else "-n",
        "-i",
        str(video_path),
        "-vf",
        subtitles_filter,
        "-c:a",
        "copy",
        str(output_path),
    ]

    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(f"ffmpeg failed:\n{result.stderr}")

    return output_path


def get_preset(name: str) -> BurnPreset:
    """Get a burn preset by name. Raises KeyError if not found."""
    if name not in PRESETS:
        available = ", ".join(sorted(PRESETS.keys()))
        raise KeyError(f"Unknown preset '{name}'. Available: {available}")
    return PRESETS[name]


def preset_to_ass_kwargs(preset: BurnPreset) -> dict:
    """Convert a BurnPreset to kwargs for the ASS formatter."""
    return {
        "font_name": preset.font_name,
        "font_size": preset.font_size,
        "primary_color": preset.primary_color,
        "outline_color": preset.outline_color,
        "back_color": preset.back_color,
        "alignment": preset.alignment,
        "margin_v": preset.margin_v,
        "play_res_x": preset.play_res_x,
        "play_res_y": preset.play_res_y,
    }


def preset_to_karaoke_kwargs(preset: BurnPreset) -> dict:
    """Convert a BurnPreset to kwargs for the karaoke ASS formatter."""
    return {
        "font_name": preset.font_name,
        "font_size": preset.font_size,
        "primary_color": preset.primary_color,
        "highlight_color": preset.highlight_color,
        "outline_color": preset.outline_color,
        "back_color": preset.back_color,
        "alignment": preset.alignment,
        "margin_v": preset.margin_v,
        "play_res_x": preset.play_res_x,
        "play_res_y": preset.play_res_y,
    }
