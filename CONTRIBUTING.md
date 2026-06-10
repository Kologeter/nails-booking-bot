# Contributing

Thanks for your interest! This is a hobby project, so contributions are welcome and reviewed best-effort.

## Getting started

```bash
pip install -r requirements-dev.txt
cp .env.example .env        # fill in BOT_TOKEN and DB/Redis settings
pytest                      # run the tests
python -m compileall .      # syntax check
```

## Guidelines

- Keep the **core** runnable with only a bot token, PostgreSQL and Redis. New external services go behind an `ENABLE_*` flag in `data/config.py`.
- Run `pytest` and `python -m compileall .` before opening a PR — CI runs the same.
- Add a test for new pure logic where practical (`tests/`).
- Small, focused PRs are easier to review.

## Good first issues

- Remove leftover commented-out code blocks in `handlers/`.
- Add tests for more pure helpers.
- Improve type hints and docstrings.

By contributing you agree your work is licensed under the project's [MIT License](LICENSE).
