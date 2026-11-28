"""CaptionKit CLI — accurate captions from your own machine."""

from __future__ import annotations

from pathlib import Path

import click
from rich.console import Console
from rich.table import Table

from captionkit import __version__
from captionkit.burner import (
    PRESETS,
    burn_captions,
    get_preset,
    preset_to_ass_kwargs,
    preset_to_karaoke_kwargs,
)
from captionkit.formatter import to_ass, to_ass_karaoke, write_all_formats
from captionkit.transcriber import transcribe

console = Console()

MODEL_SIZES = ["tiny", "base", "small", "medium", "large-v3"]
PRESET_NAMES = list(PRESETS.keys())


@click.group()
@click.version_option(version=__version__, prog_name="captionkit")
def main() -> None:
    """CaptionKit — local-first video & audio captioning powered by Whisper.

    Accurate captions in 90+ languages. No cloud. No paid APIs.
    """


@main.command(name="transcribe")
@click.argument("file", type=click.Path(exists=True, path_type=Path))
@click.option(
    "-m",
    "--model",
    "model_size",
    default="base",
    type=click.Choice(MODEL_SIZES),
    help="Whisper model size.",
)
@click.option("-l", "--language", default=None, help="Language code (auto-detect if omitted).")
@click.option("--translate", is_flag=True, help="Translate output to English.")
@click.option(
    "-o",
    "--output-dir",
    default=None,
    type=click.Path(path_type=Path),
    help="Output directory (default: same as input).",
)
@click.option("--device", default=None, help="Compute device: cpu, cuda.")
def transcribe_cmd(
    file: Path,
    model_size: str,
    language: str | None,
    translate: bool,
    output_dir: Path | None,
    device: str | None,
) -> None:
    """Transcribe a video or audio file to SRT, VTT, ASS, and JSON."""
    console.print(f"[bold green]CaptionKit[/bold green] v{__version__}")
    console.print(f"Transcribing: [cyan]{file.name}[/cyan]")
    console.print(f"Model: [yellow]{model_size}[/yellow]  Device: {device or 'auto'}")

    result = transcribe(
        file,
        model_size=model_size,
        language=language,
        translate=translate,
        device=device,
    )

    out = output_dir or file.parent
    paths = write_all_formats(result, out, file.stem)

    console.print()
    console.print(
        f"[green]✓[/green] Language: {result.language} ({result.language_probability:.0%})"
    )
    console.print(f"[green]✓[/green] Segments: {len(result.segments)}")

    table = Table(title="Output Files")
    table.add_column("Format", style="cyan")
    table.add_column("Path")
    for fmt, path in paths.items():
        table.add_row(fmt.upper(), str(path))
    console.print(table)


@main.command()
@click.argument("file", type=click.Path(exists=True, path_type=Path))
@click.option(
    "-m",
    "--model",
    "model_size",
    default="base",
    type=click.Choice(MODEL_SIZES),
    help="Whisper model size.",
)
@click.option("-l", "--language", default=None, help="Language code (auto-detect if omitted).")
@click.option("--translate", is_flag=True, help="Translate output to English.")
@click.option(
    "-p",
    "--preset",
    "preset_name",
    default="clean",
    type=click.Choice(PRESET_NAMES),
    help="Burn style preset.",
)
@click.option(
    "-o",
    "--output",
    "output_path",
    default=None,
    type=click.Path(path_type=Path),
    help="Output video path.",
)
@click.option("--font", default=None, help="Override font name.")
@click.option("--font-size", default=None, type=int, help="Override font size.")
@click.option("--color", default=None, help="Primary color in ASS hex (e.g. &H00FFFFFF).")
@click.option(
    "--position",
    default=None,
    type=click.Choice(["top", "center", "bottom"]),
    help="Caption vertical position.",
)
@click.option("--max-chars", default=None, type=int, help="Max characters per line.")
@click.option("--overwrite", is_flag=True, help="Overwrite existing output.")
@click.option("--device", default=None, help="Compute device: cpu, cuda.")
def burn(
    file: Path,
    model_size: str,
    language: str | None,
    translate: bool,
    preset_name: str,
    output_path: Path | None,
    font: str | None,
    font_size: int | None,
    color: str | None,
    position: str | None,
    max_chars: int | None,
    overwrite: bool,
    device: str | None,
) -> None:
    """Burn styled captions into a video file."""
    console.print(f"[bold green]CaptionKit[/bold green] v{__version__}")
    console.print(f"Input: [cyan]{file.name}[/cyan]  Preset: [yellow]{preset_name}[/yellow]")

    result = transcribe(
        file,
        model_size=model_size,
        language=language,
        translate=translate,
        device=device,
    )

    if max_chars:
        _wrap_segments(result, max_chars)

    preset = get_preset(preset_name)
    if preset.karaoke:
        ass_kwargs = preset_to_karaoke_kwargs(preset)
    else:
        ass_kwargs = preset_to_ass_kwargs(preset)

    if font:
        ass_kwargs["font_name"] = font
    if font_size:
        ass_kwargs["font_size"] = font_size
    if color:
        ass_kwargs["primary_color"] = color
    if position:
        alignment_map = {"top": 8, "center": 5, "bottom": 2}
        ass_kwargs["alignment"] = alignment_map[position]

    if preset.karaoke:
        ass_content = to_ass_karaoke(result, **ass_kwargs)
    else:
        ass_content = to_ass(result, **ass_kwargs)

    ass_path = file.parent / f"{file.stem}_burn.ass"
    ass_path.write_text(ass_content, encoding="utf-8")

    out = burn_captions(file, ass_path, output_path, overwrite=overwrite)
    ass_path.unlink(missing_ok=True)

    console.print(f"\n[green]✓[/green] Captioned video: [bold]{out}[/bold]")


@main.command()
@click.argument("directory", type=click.Path(exists=True, file_okay=False, path_type=Path))
@click.option(
    "--mode",
    type=click.Choice(["transcribe", "burn"]),
    default="transcribe",
    help="Batch operation mode.",
)
@click.option(
    "-m",
    "--model",
    "model_size",
    default="base",
    type=click.Choice(MODEL_SIZES),
    help="Whisper model size.",
)
@click.option("-l", "--language", default=None, help="Language code.")
@click.option("--translate", is_flag=True, help="Translate to English.")
@click.option(
    "-p",
    "--preset",
    "preset_name",
    default="clean",
    type=click.Choice(PRESET_NAMES),
    help="Burn preset (burn mode only).",
)
@click.option(
    "-o", "--output-dir", default=None, type=click.Path(path_type=Path), help="Output directory."
)
@click.option("--overwrite", is_flag=True, help="Overwrite existing files.")
def batch(
    directory: Path,
    mode: str,
    model_size: str,
    language: str | None,
    translate: bool,
    preset_name: str,
    output_dir: Path | None,
    overwrite: bool,
) -> None:
    """Process all media files in a folder."""
    console.print(f"[bold green]CaptionKit[/bold green] v{__version__} — Batch Mode")
    console.print(f"Directory: [cyan]{directory}[/cyan]  Mode: [yellow]{mode}[/yellow]")

    from captionkit.batch import batch_burn, batch_transcribe

    if mode == "transcribe":
        results = batch_transcribe(
            directory,
            output_dir=output_dir,
            model_size=model_size,
            language=language,
            translate=translate,
        )
        console.print(f"\n[green]✓[/green] Transcribed {len(results)} file(s)")
    else:
        outputs = batch_burn(
            directory,
            output_dir=output_dir,
            preset_name=preset_name,
            model_size=model_size,
            language=language,
            translate=translate,
            overwrite=overwrite,
        )
        console.print(f"\n[green]✓[/green] Burned captions into {len(outputs)} video(s)")


@main.command(name="presets")
def list_presets() -> None:
    """Show available burn presets."""
    table = Table(title="Burn Presets")
    table.add_column("Name", style="cyan")
    table.add_column("Resolution")
    table.add_column("Font Size")
    table.add_column("Karaoke")
    table.add_column("Description")

    descriptions = {
        "clean": "Clean captions for landscape 16:9 video",
        "minimal": "Minimal, low-profile captions for 16:9",
        "shorts": "YouTube Shorts 9:16 portrait",
        "shorts-karaoke": "YouTube Shorts 9:16 word-by-word highlight",
        "reels": "Instagram Reels 9:16 portrait",
        "reels-karaoke": "Instagram Reels 9:16 word-by-word highlight",
        "tiktok": "TikTok 9:16 portrait",
        "tiktok-karaoke": "TikTok 9:16 word-by-word highlight",
    }

    for name, preset in PRESETS.items():
        table.add_row(
            name,
            f"{preset.play_res_x}x{preset.play_res_y}",
            str(preset.font_size),
            "✓" if preset.karaoke else "",
            descriptions.get(name, ""),
        )
    console.print(table)


def _wrap_segments(result: object, max_chars: int) -> None:
    """Wrap segment text to max_chars per line."""
    from captionkit.transcriber import TranscriptionResult

    if not isinstance(result, TranscriptionResult):
        return
    for seg in result.segments:
        if len(seg.text) <= max_chars:
            continue
        words = seg.text.split()
        lines: list[str] = []
        current_line = ""
        for word in words:
            test = f"{current_line} {word}".strip()
            if len(test) <= max_chars:
                current_line = test
            else:
                if current_line:
                    lines.append(current_line)
                current_line = word
        if current_line:
            lines.append(current_line)
        seg.text = "\n".join(lines)


if __name__ == "__main__":
    main()
