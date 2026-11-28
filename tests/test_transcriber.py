"""Tests for the transcription engine (mocked — no actual Whisper model needed)."""

from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

import pytest

from captionkit.transcriber import (
    Segment,
    TranscriptionResult,
    WordSegment,
    _pick_device,
    transcribe,
)


class TestPickDevice:
    def test_default_cpu(self) -> None:
        with (
            patch.dict("os.environ", {"CAPTIONKIT_DEVICE": ""}, clear=True),
            patch.dict("sys.modules", {"torch": None}),
        ):
            device, ct = _pick_device()
            assert device == "cpu"
            assert ct == "int8"

    def test_env_cuda(self) -> None:
        with patch.dict("os.environ", {"CAPTIONKIT_DEVICE": "cuda"}):
            device, ct = _pick_device()
            assert device == "cuda"
            assert ct == "float16"

    def test_env_cpu(self) -> None:
        with patch.dict("os.environ", {"CAPTIONKIT_DEVICE": "cpu"}):
            device, ct = _pick_device()
            assert device == "cpu"
            assert ct == "int8"


class TestTranscribe:
    def _make_mock_segment(
        self,
        start: float,
        end: float,
        text: str,
        words: list[tuple[str, float, float]] | None = None,
    ) -> SimpleNamespace:
        word_objs = None
        if words:
            word_objs = [SimpleNamespace(word=w, start=s, end=e) for w, s, e in words]
        return SimpleNamespace(start=start, end=end, text=text, words=word_objs)

    @patch("captionkit.transcriber.WhisperModel")
    def test_basic_transcription(self, mock_model_cls: MagicMock, tmp_path: Path) -> None:
        audio_file = tmp_path / "test.mp3"
        audio_file.write_bytes(b"fake audio data")

        mock_seg = self._make_mock_segment(
            0.0,
            2.0,
            " Hello world ",
            words=[("Hello", 0.0, 1.0), ("world", 1.0, 2.0)],
        )
        mock_info = SimpleNamespace(
            language="en",
            language_probability=0.99,
            duration=2.0,
        )
        mock_model = MagicMock()
        mock_model.transcribe.return_value = ([mock_seg], mock_info)
        mock_model_cls.return_value = mock_model

        result = transcribe(audio_file, model_size="tiny", device="cpu", compute_type="int8")

        assert isinstance(result, TranscriptionResult)
        assert result.language == "en"
        assert len(result.segments) == 1
        assert result.segments[0].text == "Hello world"
        assert len(result.segments[0].words) == 2
        assert result.segments[0].words[0].word == "Hello"

    @patch("captionkit.transcriber.WhisperModel")
    def test_translate_flag(self, mock_model_cls: MagicMock, tmp_path: Path) -> None:
        audio_file = tmp_path / "test.wav"
        audio_file.write_bytes(b"fake")

        mock_model = MagicMock()
        mock_model.transcribe.return_value = (
            [],
            SimpleNamespace(language="fr", language_probability=0.9, duration=1.0),
        )
        mock_model_cls.return_value = mock_model

        transcribe(audio_file, translate=True, device="cpu", compute_type="int8")

        call_kwargs = mock_model.transcribe.call_args
        assert call_kwargs[1]["task"] == "translate"

    @patch("captionkit.transcriber.WhisperModel")
    def test_language_override(self, mock_model_cls: MagicMock, tmp_path: Path) -> None:
        audio_file = tmp_path / "test.wav"
        audio_file.write_bytes(b"fake")

        mock_model = MagicMock()
        mock_model.transcribe.return_value = (
            [],
            SimpleNamespace(language="ar", language_probability=0.95, duration=1.0),
        )
        mock_model_cls.return_value = mock_model

        transcribe(audio_file, language="ar", device="cpu", compute_type="int8")

        call_kwargs = mock_model.transcribe.call_args
        assert call_kwargs[1]["language"] == "ar"

    def test_file_not_found(self) -> None:
        with pytest.raises(FileNotFoundError):
            transcribe("/nonexistent/file.mp3")

    @patch("captionkit.transcriber.WhisperModel")
    def test_no_words(self, mock_model_cls: MagicMock, tmp_path: Path) -> None:
        audio_file = tmp_path / "test.wav"
        audio_file.write_bytes(b"fake")

        mock_seg = self._make_mock_segment(0.0, 1.0, "Hello")
        mock_info = SimpleNamespace(language="en", language_probability=0.9, duration=1.0)
        mock_model = MagicMock()
        mock_model.transcribe.return_value = ([mock_seg], mock_info)
        mock_model_cls.return_value = mock_model

        result = transcribe(audio_file, word_timestamps=False, device="cpu", compute_type="int8")
        assert result.segments[0].words == []


class TestDataclasses:
    def test_word_segment(self) -> None:
        ws = WordSegment(word="hello", start=0.0, end=0.5)
        assert ws.word == "hello"
        assert ws.start == 0.0
        assert ws.end == 0.5

    def test_segment(self) -> None:
        seg = Segment(id=1, start=0.0, end=1.0, text="test")
        assert seg.id == 1
        assert seg.words == []

    def test_result(self) -> None:
        result = TranscriptionResult(language="en", language_probability=0.99, segments=[])
        assert result.duration == 0.0
