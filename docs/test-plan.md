# SilentCatch test plan

## Scope

Test the AST analyzer, CLI, ZIP extraction, configuration, detailed issue views,
and Streamlit interface. Scanned Python code must never be executed.

## Test levels

- Automated unit tests: analyzer rules, configuration, reports, ZIP safety,
  rendering, and UI helpers.
- Automated Streamlit tests: demo scan, filters, search, hiding findings, and
  clear messages.
- Static landing-page tests: app-link config, real section/link wiring,
  reduced-motion fallback, and run instructions.
- Automated browser tests: Demo scan, ZIP upload, and severity filtering.
- Manual test cases: the 20 cases in `test-cases.csv`.

## Environment

- Windows 11 with Python 3.12.
- The project virtual environment in `.venv`.
- Streamlit 1.69 or newer.
- Chromium installed for Playwright tests.

## Commands

```powershell
python -m pytest -q
python -m pytest --cov=silentcatch --cov-report=term-missing
python -m ruff check .
python -m ruff format --check .
python -m pytest -q tests/test_playwright.py
python -m pytest -q tests/test_website.py tests/test_app_style.py
```

## Manual case handling

Open `docs/test-cases.csv`, fill the `actual_result` and `status` columns, and
leave them blank until the case is executed. Use `PASS` or `FAIL` in `status`.

## Exit criteria

- All automated tests pass.
- The manual test cases are completed.
- No reproduced bug is reported without a draft issue description.
- The coverage report is recorded in `docs/coverage.txt`.
- The landing page serves from `http://localhost:8000/website/`.
- The landing page app link resolves to `http://localhost:8501`.
