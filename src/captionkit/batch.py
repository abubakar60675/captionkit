"""Batch processing for folders of media files."""

from __future__ import annotations

from pathlib import Path

from rich.console import Console
from rich.progress import Progress

from captionkit.burner import (
    burn_captions,
    get_preset,
    preset_to_ass_kwargs,
    preset_to_karaoke_kwargs,
)
from captionkit.formatter import to_ass, to_ass_karaoke, write_all_formats
from captionkit.transcriber import TranscriptionResult, transcribe

MEDIA_EXTENSIONS = {
    ".mp4",
    ".mkv",
    ".avi",
    ".mov",
    ".webm",
    ".flv",
    ".wmv",
    ".mp3",
    ".wav",
    ".flac",
    ".ogg",
    ".m4a",
    ".aac",
    ".wma",
}

console = Console()


def find_media_files(directory: Path) -> list[Path]:
    """Find all supported media files in a directory (non-recursive)."""
    return sorted(
        f for f in directory.iterdir() if f.is_file() and f.suffix.lower() in MEDIA_EXTENSIONS
    )


def batch_transcribe(
    directory: str | Path,
    *,
    output_dir: str | Path | None = None,
    model_size: str = "base",
    language: str | None = None,
    translate: bool = False,
) -> list[dict[str, Path]]:
    """Transcribe all media files in a directory.

    Returns:
        List of dicts mapping format name to output file path.
    """
    directory = Path(directory)
    if not directory.is_dir():
        raise NotADirectoryError(f"Not a directory: {directory}")

    files = find_media_files(directory)
    if not files:
        console.print(f"[yellow]No media files found in {directory}[/yellow]")
        return []

    out = Path(output_dir) if output_dir else directory
    results: list[dict[str, Path]] = []

    with Progress(console=console) as progress:
        task = progress.add_task("Transcribing...", total=len(files))
        for media_file in files:
            console.print(f"  [cyan]{media_file.name}[/cyan]")
            result = transcribe(
                media_file,
                model_size=model_size,
                language=language,
                translate=translate,
            )
            paths = write_all_formats(result, out, media_file.stem)
            results.append(paths)
            progress.advance(task)

    return results


def batch_burn(
    directory: str | Path,
    *,
    output_dir: str | Path | None = None,
    preset_name: str = "clean",
    model_size: str = "base",
    language: str | None = None,
    translate: bool = False,
    overwrite: bool = False,
) -> list[Path]:
    """Transcribe and burn captions for all video files in a directory.

    Returns:
        List of output video paths.
    """
    directory = Path(directory)
    if not directory.is_dir():
        raise NotADirectoryError(f"Not a directory: {directory}")

    video_exts = {".mp4", ".mkv", ".avi", ".mov", ".webm", ".flv", ".wmv"}
    files = sorted(f for f in directory.iterdir() if f.is_file() and f.suffix.lower() in video_exts)
    if not files:
        console.print(f"[yellow]No video files found in {directory}[/yellow]")
        return []

    out = Path(output_dir) if output_dir else directory
    out.mkdir(parents=True, exist_ok=True)
    preset = get_preset(preset_name)
    outputs: list[Path] = []

    with Progress(console=console) as progress:
        task = progress.add_task("Burning captions...", total=len(files))
        for video_file in files:
            console.print(f"  [cyan]{video_file.name}[/cyan]")
            result = transcribe(
                video_file,
                model_size=model_size,
                language=language,
                translate=translate,
            )

            ass_path = out / f"{video_file.stem}.ass"
            ass_content = _generate_ass(result, preset)
            ass_path.write_text(ass_content, encoding="utf-8")

            output_video = out / f"{video_file.stem}_captioned{video_file.suffix}"
            burn_captions(video_file, ass_path, output_video, overwrite=overwrite)
            outputs.append(output_video)
            progress.advance(task)

    return outputs


def _generate_ass(result: TranscriptionResult, preset: object) -> str:
    """Generate ASS content based on preset settings."""
    from captionkit.burner import BurnPreset

    if not isinstance(preset, BurnPreset):
        raise TypeError("preset must be a BurnPreset")

    if preset.karaoke:
        return to_ass_karaoke(result, **preset_to_karaoke_kwargs(preset))
    return to_ass(result, **preset_to_ass_kwargs(preset))
