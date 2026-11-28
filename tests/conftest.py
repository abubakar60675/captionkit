"""Shared test fixtures."""

from __future__ import annotations

import pytest

from captionkit.transcriber import Segment, TranscriptionResult, WordSegment


@pytest.fixture()
def sample_result() -> TranscriptionResult:
    """A sample transcription result for testing formatters."""
    return TranscriptionResult(
        language="en",
        language_probability=0.98,
        duration=5.5,
        segments=[
            Segment(
                id=1,
                start=0.0,
                end=2.5,
                text="Hello world",
                words=[
                    WordSegment(word="Hello", start=0.0, end=1.2),
                    WordSegment(word="world", start=1.3, end=2.5),
                ],
            ),
            Segment(
                id=2,
                start=3.0,
                end=5.0,
                text="This is a test",
                words=[
                    WordSegment(word="This", start=3.0, end=3.3),
                    WordSegment(word="is", start=3.4, end=3.6),
                    WordSegment(word="a", start=3.7, end=3.8),
                    WordSegment(word="test", start=3.9, end=5.0),
                ],
            ),
        ],
    )


@pytest.fixture()
def sample_result_no_words() -> TranscriptionResult:
    """A sample result without word-level timestamps."""
    return TranscriptionResult(
        language="fr",
        language_probability=0.95,
        duration=3.0,
        segments=[
            Segment(id=1, start=0.0, end=3.0, text="Bonjour le monde", words=[]),
        ],
    )
