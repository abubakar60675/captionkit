"""Tests for batch processing."""

from __future__ import annotations

from pathlib import Path

from captionkit.batch import MEDIA_EXTENSIONS, find_media_files


class TestFindMediaFiles:
    def test_finds_media_files(self, tmp_path: Path) -> None:
        (tmp_path / "video.mp4").write_bytes(b"fake")
        (tmp_path / "audio.mp3").write_bytes(b"fake")
        (tmp_path / "readme.txt").write_text("not media")
        (tmp_path / "image.png").write_bytes(b"fake")

        files = find_media_files(tmp_path)
        names = {f.name for f in files}
        assert "video.mp4" in names
        assert "audio.mp3" in names
        assert "readme.txt" not in names
        assert "image.png" not in names

    def test_empty_directory(self, tmp_path: Path) -> None:
        assert find_media_files(tmp_path) == []

    def test_case_insensitive_extensions(self, tmp_path: Path) -> None:
        (tmp_path / "video.MP4").write_bytes(b"fake")
        files = find_media_files(tmp_path)
        assert len(files) == 1

    def test_all_expected_extensions(self) -> None:
        expected = {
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
        assert expected == MEDIA_EXTENSIONS
