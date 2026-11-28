"""Tests for the output formatters."""

from __future__ import annotations

import json
from pathlib import Path

from captionkit.formatter import (
    _ts_ass,
    _ts_srt,
    _ts_vtt,
    to_ass,
    to_ass_karaoke,
    to_json,
    to_srt,
    to_vtt,
    write_all_formats,
)
from captionkit.transcriber import TranscriptionResult


class TestTimestampFormatting:
    def test_srt_zero(self) -> None:
        assert _ts_srt(0.0) == "00:00:00,000"

    def test_srt_fractional(self) -> None:
        assert _ts_srt(3661.5) == "01:01:01,500"

    def test_vtt_zero(self) -> None:
        assert _ts_vtt(0.0) == "00:00:00.000"

    def test_vtt_fractional(self) -> None:
        assert _ts_vtt(90.123) == "00:01:30.123"

    def test_ass_zero(self) -> None:
        assert _ts_ass(0.0) == "0:00:00.00"

    def test_ass_fractional(self) -> None:
        assert _ts_ass(7261.75) == "2:01:01.75"


class TestSRT:
    def test_basic_output(self, sample_result: TranscriptionResult) -> None:
        srt = to_srt(sample_result)
        lines = srt.strip().split("\n")
        assert lines[0] == "1"
        assert "00:00:00,000 --> 00:00:02,500" in lines[1]
        assert lines[2] == "Hello world"

    def test_multiple_segments(self, sample_result: TranscriptionResult) -> None:
        srt = to_srt(sample_result)
        assert "1\n" in srt
        assert "2\n" in srt
        assert "Hello world" in srt
        assert "This is a test" in srt


class TestVTT:
    def test_header(self, sample_result: TranscriptionResult) -> None:
        vtt = to_vtt(sample_result)
        assert vtt.startswith("WEBVTT")

    def test_timestamps(self, sample_result: TranscriptionResult) -> None:
        vtt = to_vtt(sample_result)
        assert "00:00:00.000 --> 00:00:02.500" in vtt


class TestASS:
    def test_header_present(self, sample_result: TranscriptionResult) -> None:
        ass = to_ass(sample_result)
        assert "[Script Info]" in ass
        assert "[V4+ Styles]" in ass
        assert "[Events]" in ass

    def test_dialogue_lines(self, sample_result: TranscriptionResult) -> None:
        ass = to_ass(sample_result)
        assert "Dialogue:" in ass
        assert "Hello world" in ass

    def test_custom_font(self, sample_result: TranscriptionResult) -> None:
        ass = to_ass(sample_result, font_name="Noto Sans Arabic", font_size=28)
        assert "Noto Sans Arabic" in ass
        assert ",28," in ass

    def test_resolution(self, sample_result: TranscriptionResult) -> None:
        ass = to_ass(sample_result, play_res_x=1080, play_res_y=1920)
        assert "PlayResX: 1080" in ass
        assert "PlayResY: 1920" in ass


class TestASSKaraoke:
    def test_highlight_style(self, sample_result: TranscriptionResult) -> None:
        ass = to_ass_karaoke(sample_result)
        assert "Style: Highlight" in ass
        assert "Style: Default" in ass

    def test_word_highlighting(self, sample_result: TranscriptionResult) -> None:
        ass = to_ass_karaoke(sample_result)
        assert r"{\rHighlight}" in ass
        assert r"{\rDefault}" in ass

    def test_no_words_fallback(self, sample_result_no_words: TranscriptionResult) -> None:
        ass = to_ass_karaoke(sample_result_no_words)
        assert "Bonjour le monde" in ass
        assert r"{\rHighlight}" not in ass


class TestJSON:
    def test_valid_json(self, sample_result: TranscriptionResult) -> None:
        raw = to_json(sample_result)
        data = json.loads(raw)
        assert data["language"] == "en"
        assert len(data["segments"]) == 2

    def test_word_timestamps(self, sample_result: TranscriptionResult) -> None:
        data = json.loads(to_json(sample_result))
        words = data["segments"][0]["words"]
        assert len(words) == 2
        assert words[0]["word"] == "Hello"
        assert words[0]["start"] == 0.0


class TestWriteAllFormats:
    def test_creates_all_files(self, sample_result: TranscriptionResult, tmp_path: Path) -> None:
        paths = write_all_formats(sample_result, tmp_path, "test")
        assert set(paths.keys()) == {"srt", "vtt", "ass", "json"}
        for p in paths.values():
            assert p.exists()
            assert p.stat().st_size > 0

    def test_karaoke_mode(self, sample_result: TranscriptionResult, tmp_path: Path) -> None:
        paths = write_all_formats(sample_result, tmp_path, "test", karaoke=True)
        ass_content = paths["ass"].read_text()
        assert "Style: Highlight" in ass_content

    def test_creates_output_dir(self, sample_result: TranscriptionResult, tmp_path: Path) -> None:
        nested = tmp_path / "sub" / "dir"
        paths = write_all_formats(sample_result, nested, "test")
        assert nested.exists()
        for p in paths.values():
            assert p.exists()
