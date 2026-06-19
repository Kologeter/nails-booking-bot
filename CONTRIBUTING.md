# Contributing

Thanks for your interest! This started as a hobby project, so contributions are welcome and reviewed best-effort.

## Getting started

```bash
pip install -r requirements-dev.txt
pre-commit install            # hooks: ruff lint + format on every commit
cp .env.example .env          # fill in BOT_TOKEN and DB/Redis settings
make check                    # ruff + ruff-format + mypy + pytest (same as CI)
```

No `make`? The individual commands:

```bash
ruff check .          # lint
ruff format --check . # formatting
mypy                  # type-check the curated core (see pyproject.toml)
pytest                # unit tests
```

## Guidelines

- Keep the **core** runnable with only a bot token, PostgreSQL and Redis. New external services go behind an `ENABLE_*` flag in `data/config.py`.
- Run `make check` before opening a PR — CI runs the same steps.
- `ruff` and `ruff format` are the single source of truth for style (config in `pyproject.toml`); let them autofix instead of hand-formatting.
- Add a test for new pure logic where practical (`tests/`).
- Small, focused PRs are easier to review.

## Good first issues

The cleanup backlog is tracked in [KNOWN_ISSUES.md](KNOWN_ISSUES.md). Good entry points:

- Fix one of the documented `F821` latent bugs and remove its entry from `[tool.ruff.lint.per-file-ignores]`.
- Expand type hints to one more module and add it to `[tool.mypy].files`.
- Remove leftover commented-out code blocks in `handlers/`.
- Add unit tests for more pure helpers.

By contributing you agree your work is licensed under the project's [MIT License](LICENSE).
