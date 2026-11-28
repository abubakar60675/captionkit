# Changelog

All notable changes to CaptionKit will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.0] - 2026-11-28

### Added

- `captionkit transcribe` command — transcribe video/audio to SRT, VTT, ASS, and JSON with word-level timestamps
- Auto-detect language from 90+ Whisper-supported languages, with `--language` override
- `--translate` flag to translate output to English
- Model size selection: tiny, base, small, medium, large-v3
- CPU and CUDA device support with auto-detection
- `captionkit burn` command — burn styled ASS captions into video via ffmpeg
- 8 burn presets: clean, minimal, shorts, shorts-karaoke, reels, reels-karaoke, tiktok, tiktok-karaoke
- Word-by-word karaoke highlight mode for 9:16 short-form video
- Custom font, size, color, position, and max-chars overrides for burn
- RTL and CJK font fallback support
- `captionkit batch` command — process all media files in a folder (transcribe or burn mode)
- `captionkit presets` command — list all available burn presets
- VAD (Voice Activity Detection) filter for cleaner transcription
- 58 unit tests with mocked Whisper (runs in ~0.1s)
- GitHub Actions CI: lint + test matrix across Python 3.9–3.13
- PyPI release workflow with Trusted Publishing
- README with install guide, demos, examples, and language support tables
- CONTRIBUTING.md, CODE_OF_CONDUCT.md, ROADMAP.md
- Issue and PR templates

[0.1.0]: https://github.com/abubakar60675/captionkit/releases/tag/v0.1.0
