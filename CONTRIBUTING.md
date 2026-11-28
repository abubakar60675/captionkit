# Contributing to CaptionKit

Thanks for your interest in contributing! CaptionKit is a community project and every contribution makes captions more accessible to creators worldwide.

## Getting started

1. Fork the repository and clone your fork
2. Create a virtual environment:
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # or .venv\Scripts\activate on Windows
   ```
3. Install in development mode:
   ```bash
   pip install -e ".[dev]"
   ```
4. Run tests to make sure everything works:
   ```bash
   pytest -v
   ```

## Development workflow

1. Create a branch for your work:
   ```bash
   git checkout -b my-feature
   ```
2. Make your changes with clear commit messages
3. Run the linter and tests:
   ```bash
   ruff check src/ tests/
   ruff format src/ tests/
   pytest -v
   ```
4. Push your branch and open a pull request

## Code style

- We use [ruff](https://docs.astral.sh/ruff/) for linting and formatting
- Add type hints to all function signatures
- Write docstrings for public functions
- Keep functions focused — one function, one job

## Testing

- All new features need tests
- Mock external dependencies (Whisper models, ffmpeg) so tests run fast
- Use `pytest` fixtures for shared test data (see `tests/conftest.py`)

## Areas where help is welcome

Check the [ROADMAP](ROADMAP.md) for planned features and look for issues labeled [`good first issue`](../../labels/good%20first%20issue).

Some beginner-friendly areas:
- Adding more burn presets
- Improving documentation and examples
- Adding support for more output formats
- Writing integration tests with short audio clips

## Reporting bugs

Please use the [bug report template](../../issues/new?template=bug_report.md) and include:
- Your OS, Python version, and CaptionKit version
- The command you ran
- The full error output

## Code of Conduct

This project follows the [Contributor Covenant Code of Conduct](CODE_OF_CONDUCT.md). By participating, you agree to uphold it.
