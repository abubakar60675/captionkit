"""Tests for the CLI interface."""

from __future__ import annotations

from unittest.mock import MagicMock, patch

from click.testing import CliRunner

from captionkit.cli import main


class TestCLI:
    def test_version(self) -> None:
        runner = CliRunner()
        result = runner.invoke(main, ["--version"])
        assert result.exit_code == 0
        assert "0.1.0" in result.output

    def test_help(self) -> None:
        runner = CliRunner()
        result = runner.invoke(main, ["--help"])
        assert result.exit_code == 0
        assert "CaptionKit" in result.output

    def test_presets_command(self) -> None:
        runner = CliRunner()
        result = runner.invoke(main, ["presets"])
        assert result.exit_code == 0
        assert "clean" in result.output
        assert "shorts-karaoke" in result.output
        assert "tiktok" in result.output

    def test_transcribe_missing_file(self) -> None:
        runner = CliRunner()
        result = runner.invoke(main, ["transcribe", "/nonexistent/file.mp3"])
        assert result.exit_code != 0

    def test_burn_missing_file(self) -> None:
        runner = CliRunner()
        result = runner.invoke(main, ["burn", "/nonexistent/file.mp4"])
        assert result.exit_code != 0


class TestTranscribeCommand:
    @patch("captionkit.cli.transcribe")
    def test_transcribe_success(self, mock_transcribe: MagicMock, tmp_path: MagicMock) -> None:
        from captionkit.transcriber import Segment, TranscriptionResult, WordSegment

        audio = tmp_path / "test.mp3"
        audio.write_bytes(b"fake audio")

        mock_transcribe.return_value = TranscriptionResult(
            language="en",
            language_probability=0.99,
            duration=2.0,
            segments=[
                Segment(
                    id=1,
                    start=0.0,
                    end=2.0,
                    text="Hello",
                    words=[WordSegment(word="Hello", start=0.0, end=2.0)],
                ),
            ],
        )

        runner = CliRunner()
        result = runner.invoke(main, ["transcribe", str(audio)])
        assert result.exit_code == 0
        assert "Language: en" in result.output


class TestBatchCommand:
    def test_batch_missing_directory(self) -> None:
        runner = CliRunner()
        result = runner.invoke(main, ["batch", "/nonexistent/dir"])
        assert result.exit_code != 0
