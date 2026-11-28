# CaptionKit Roadmap

This roadmap outlines planned features and improvements. Contributions are welcome — look for items marked with 🏷️ `good first issue` for beginner-friendly tasks.

## v0.2 — Quality of life

- [ ] **Live progress bar during transcription** — show real-time progress with estimated time remaining 🏷️ `good first issue`
- [ ] **`--max-words-per-line` option** — limit words per subtitle line for better readability 🏷️ `good first issue`
- [ ] **More output formats** — add TXT (plain transcript) and TSV output 🏷️ `good first issue`
- [ ] **Custom ASS style templates** — load styles from a user config file
- [ ] **Speaker diarization** — detect and label different speakers (via pyannote or similar)
- [ ] **Automatic line breaking** — smart line breaks based on punctuation and phrase boundaries

## v0.3 — Editor integrations

- [ ] **SRT/VTT editor TUI** — terminal-based subtitle editor for quick timing corrections
- [ ] **Watch mode** — monitor a folder and auto-transcribe new files 🏷️ `good first issue`
- [ ] **Premiere Pro / DaVinci Resolve markers** — export to timeline markers format
- [ ] **EDL export** — export to Edit Decision List for NLE import

## v0.4 — Advanced styling

- [ ] **More burn presets** — cinematic, documentary, news ticker styles 🏷️ `good first issue`
- [ ] **Animated text effects** — fade in/out, typewriter effect in ASS
- [ ] **Background box styles** — rounded pill, full-width bar, word-fit box
- [ ] **Emoji and special character support** — proper rendering in burned captions
- [ ] **Custom font embedding** — bundle a TTF/OTF font with the burn

## v0.5 — Performance and scale

- [ ] **Streaming transcription** — start outputting results before the file finishes processing
- [ ] **Parallel batch processing** — transcribe multiple files concurrently
- [ ] **Model caching** — keep the model loaded between batch files for faster processing 🏷️ `good first issue`
- [ ] **GPU memory management** — graceful fallback when VRAM is insufficient

## Future ideas

- [ ] **Python API** — `import captionkit` for programmatic use
- [ ] **Plugin system** — custom formatters and post-processors
- [ ] **Subtitle translation** — translate captions between languages using local models
- [ ] **Confidence scores** — per-word confidence in JSON output for quality review 🏷️ `good first issue`
- [ ] **Audio extraction** — extract audio from video before transcription for speed
- [ ] **Docker image** — pre-built container with all dependencies

## How to contribute

See [CONTRIBUTING.md](CONTRIBUTING.md) for setup instructions. Pick an item from above, open an issue to claim it, and submit a PR. Items marked 🏷️ `good first issue` are great starting points.
