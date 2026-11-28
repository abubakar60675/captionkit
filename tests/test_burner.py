"""Tests for the caption burner."""

from __future__ import annotations

from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from captionkit.burner import (
    PRESETS,
    BurnPreset,
    _find_ffmpeg,
    burn_captions,
    get_preset,
    preset_to_ass_kwargs,
    preset_to_karaoke_kwargs,
)


class TestPresets:
    def test_all_presets_exist(self) -> None:
        expected = {
            "clean",
            "minimal",
            "shorts",
            "shorts-karaoke",
            "reels",
            "reels-karaoke",
            "tiktok",
            "tiktok-karaoke",
        }
        assert set(PRESETS.keys()) == expected

    def test_get_preset_valid(self) -> None:
        preset = get_preset("clean")
        assert isinstance(preset, BurnPreset)
        assert preset.name == "clean"

    def test_get_preset_invalid(self) -> None:
        with pytest.raises(KeyError, match="Unknown preset"):
            get_preset("nonexistent")

    def test_shorts_presets_are_portrait(self) -> None:
        for name in [
            "shorts",
            "shorts-karaoke",
            "reels",
            "reels-karaoke",
            "tiktok",
            "tiktok-karaoke",
        ]:
            preset = get_preset(name)
            assert preset.play_res_x == 1080
            assert preset.play_res_y == 1920

    def test_karaoke_presets_have_flag(self) -> None:
        for name, preset in PRESETS.items():
            if "karaoke" in name:
                assert preset.karaoke is True
            else:
                assert preset.karaoke is False


class TestPresetConversion:
    def test_ass_kwargs(self) -> None:
        preset = get_preset("clean")
        kwargs = preset_to_ass_kwargs(preset)
        assert kwargs["font_name"] == "Arial"
        assert "font_size" in kwargs
        assert "alignment" in kwargs

    def test_karaoke_kwargs(self) -> None:
        preset = get_preset("shorts-karaoke")
        kwargs = preset_to_karaoke_kwargs(preset)
        assert "highlight_color" in kwargs
        assert kwargs["highlight_color"] == "&H0000FFFF"


class TestFindFfmpeg:
    @patch("shutil.which", return_value="/usr/bin/ffmpeg")
    def test_found(self, _mock_which: MagicMock) -> None:
        assert _find_ffmpeg() == "/usr/bin/ffmpeg"

    @patch("shutil.which", return_value=None)
    def test_not_found(self, _mock_which: MagicMock) -> None:
        with pytest.raises(RuntimeError, match="ffmpeg not found"):
            _find_ffmpeg()


class TestBurnCaptions:
    def test_missing_video(self, tmp_path: Path) -> None:
        ass_file = tmp_path / "test.ass"
        ass_file.write_text("[Script Info]\n")
        with pytest.raises(FileNotFoundError, match="Video not found"):
            burn_captions(tmp_path / "missing.mp4", ass_file)

    def test_missing_ass(self, tmp_path: Path) -> None:
        video = tmp_path / "test.mp4"
        video.write_bytes(b"fake video")
        with pytest.raises(FileNotFoundError, match="ASS file not found"):
            burn_captions(video, tmp_path / "missing.ass")

    def test_output_exists_no_overwrite(self, tmp_path: Path) -> None:
        video = tmp_path / "test.mp4"
        video.write_bytes(b"fake")
        ass_file = tmp_path / "test.ass"
        ass_file.write_text("[Script Info]\n")
        output = tmp_path / "test_captioned.mp4"
        output.write_bytes(b"existing")

        with pytest.raises(FileExistsError, match="Output already exists"):
            burn_captions(video, ass_file, output)

    @patch("captionkit.burner.subprocess.run")
    @patch("captionkit.burner._find_ffmpeg", return_value="/usr/bin/ffmpeg")
    def test_successful_burn(
        self,
        _mock_ffmpeg: MagicMock,
        mock_run: MagicMock,
        tmp_path: Path,
    ) -> None:
        video = tmp_path / "test.mp4"
        video.write_bytes(b"fake video")
        ass_file = tmp_path / "test.ass"
        ass_file.write_text("[Script Info]\n")

        mock_run.return_value = MagicMock(returncode=0, stderr="")

        output = burn_captions(video, ass_file, overwrite=True)
        assert output == tmp_path / "test_captioned.mp4"
        mock_run.assert_called_once()

    @patch("captionkit.burner.subprocess.run")
    @patch("captionkit.burner._find_ffmpeg", return_value="/usr/bin/ffmpeg")
    def test_ffmpeg_failure(
        self,
        _mock_ffmpeg: MagicMock,
        mock_run: MagicMock,
        tmp_path: Path,
    ) -> None:
        video = tmp_path / "test.mp4"
        video.write_bytes(b"fake video")
        ass_file = tmp_path / "test.ass"
        ass_file.write_text("[Script Info]\n")

        mock_run.return_value = MagicMock(returncode=1, stderr="Error: bad input")

        with pytest.raises(RuntimeError, match="ffmpeg failed"):
            burn_captions(video, ass_file, overwrite=True)
