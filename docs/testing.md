# Testing and Contribution

## Test commands

```bash
make test
make coverage
make lint
make format-check
make format
```

Direct Python virtual-environment commands are:

```bash
venv/bin/python3 -m pytest
venv/bin/python3 -m pytest --cov=kikx --cov-report=term-missing
venv/bin/python3 -m ruff check .
venv/bin/python3 -m ruff format --check .
venv/bin/python3 -m ruff format .
```

Coverage output is informational unless a threshold is added. New tests should
verify behavior rather than implementation details.

## Test conventions

- Use `tmp_path` for filesystem behavior.
- Use `monkeypatch` for environment variables and platform-specific APIs.
- Mock network and external process operations; tests must not require Docker or
  production credentials.
- Add successful and relevant failure cases.
- Preserve existing test names and behavior unless a test is demonstrably wrong.

## Linting

Ruff is configured in `pyproject.toml` for Python 3.12+. The checked rule groups
cover lint errors, undefined/unused names, import ordering, and actionable Bugbear
findings.

## Contribution workflow

1. Inspect `git status` and preserve existing work.
2. Make a narrow, testable change.
3. Add or update regression tests.
4. Run the relevant test file, then `make lint`, `make format-check`, and
   `make test`.
5. Inspect the final diff for unrelated files.

Do not add real secrets or production storage to tests, fixtures, logs, or
documentation.
