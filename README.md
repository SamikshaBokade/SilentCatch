# SilentCatch

SilentCatch finds logging mistakes in Python projects before they reach production.
It uses deterministic AST rules first, then offers optional AI explanations without
executing scanned code.

![Current SilentCatch UI](docs/silentcatch-demo.png)

## Live app

[Open the live SilentCatch application](https://silentcatch.streamlit.app/)

[Read the nontechnical SilentCatch user manual](docs/USER_MANUAL.md)

[Open the terminal-style landing page](website/index.html)

The live app uses the `copilot/silentcatch-improvements` branch. It is a public
demo: folder scanning is not available in the hosted environment, but Demo and
ZIP uploads work.

## Features

- Scans Python files without importing or running the scanned project.
- Skips virtual environments, tests, generated files, caches, and build folders.
- Detects unlogged exceptions, `print()` calls, secret references in logs,
  duplicate messages, API/database calls without error logging, requests calls
  without a timeout, and HTTP responses whose status is never checked.
- Supports `# silentcatch: ignore` comments on the same line or the next line.
- Shows relative file paths, line numbers, function names, and masked code
  previews with three lines of context.
- Stores static titles, explanations, fix steps, and before/after examples in
  a separate file, so detailed views work without an AI API.
- Gives each issue a High, Medium, or Low confidence level.
- Filters findings by `ERROR` and `WARNING`.
- Searches findings and filters by severity or rule.
- Shows a findings chart and clickable Overview rows.
- Lets you hide or restore findings marked as false positives.
- Supports local folders and ZIP uploads.
- Includes a one-click demo.
- Requests AI explanations only when you click **Explain this issue**.
- Exports findings as JSON.

## Setup

Create a virtual environment and install SilentCatch with development tools:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
```

On macOS or Linux:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
```

For optional AI explanations, copy `.env.example` to `.env` and add your key:

```text
OPENAI_API_KEY=your_key_here
```

Never commit `.env`.

## Configuration

Create `.silentcatch.json` in the scanned folder to change rules or teach
SilentCatch about project-specific logger names:

```json
{
  "rules": {
    "except-no-log": true,
    "print-instead-of-log": false
  },
  "custom_loggers": ["audit"],
  "custom_wrappers": ["custom_log"]
}
```

- Set a rule to `false` to turn it off.
- Add logger variable names to `custom_loggers`.
- Add wrapper function names to `custom_wrappers`.
- The config file is read by the CLI, local-folder scans, and ZIP scans.

## Free hosting

SilentCatch is ready for Streamlit Community Cloud. The repository includes
`requirements.txt`, which installs the project and its runtime dependencies.

Deployment settings:

- Repository: `SamikshaBokade/SilentCatch`
- Branch: `copilot/silentcatch-improvements`
- Main file: `app.py`
- App URL: `https://silentcatch.streamlit.app/`

## CLI

```powershell
silentcatch .
silentcatch . --format json --output report.json
silentcatch ./demo
```

The CLI scans `.py` files only and writes a text report by default.
JSON reports include the function name, masked code preview, static explanation,
fix steps, and labelled before/after example.

## Streamlit UI

```powershell
streamlit run app.py
```

Open `http://localhost:8501`. Choose Demo, ZIP, or Folder in the sidebar, then
select **Scan**. The main page has summary cards, an Overview tab, and an Issues
tab with detailed issue views.

## Landing page

The static terminal-style landing page is in `website/`. It links to the local
Streamlit app, the GitHub repository, and the user manual.

Run it from the repository root:

```powershell
python -m http.server 8000 --directory .
```

Open `http://localhost:8000/website/`. The app link is stored once in
`website/config.js` and is currently `http://localhost:8501`.

## Tests and style

```powershell
python -m pytest -q
python -m pytest -q tests/test_playwright.py
python -m pytest -q tests/test_website.py tests/test_app_style.py
python -m pytest --cov=silentcatch --cov-report=term-missing
python -m ruff check .
python -m ruff format --check .
```

The manual QA plan and 20-case checklist are in `docs/test-plan.md` and
`docs/test-cases.csv`.

Latest measured QA results:

- 94 automated tests passed.
- 93% package coverage from `pytest-cov`.
- 3 Playwright browser tests passed.
- 45 labelled accuracy cases measured 100% precision, recall, and accuracy.

The full coverage output is recorded in
[`docs/coverage.txt`](docs/coverage.txt).

## CI and SARIF

The GitHub Actions workflow runs tests, coverage, Playwright, and the serious-
finding gate. It also exports a SARIF report as a build artifact.

Run the same serious-finding check locally:

```powershell
python -m silentcatch.cli src --fail-on-serious
```

Export a SARIF report:

```powershell
python -m silentcatch.cli src --format sarif --output silentcatch.sarif
```

## Proof examples

The labelled examples in `examples/` and the proof script show real behavior:

```powershell
python scripts/proof.py
```

Current output:

```text
SilentCatch proof

caught.py
  Caught: api-db-no-error-log, duplicate-log-message, except-no-log, http-status-unchecked, print-instead-of-log, requests-no-timeout, secret-in-log, secret-in-print
  Missed: none
  Wrongly flagged: none

missed.py
  Caught: none
  Missed: secret-in-log
  Wrongly flagged: none

wrongly_flagged.py
  Caught: none
  Missed: none
  Wrongly flagged: except-no-log
```

The `missed.py` example shows a custom logging wrapper that the deterministic
rules do not understand. The `wrongly_flagged.py` example shows the same
limitation in the opposite direction: the wrapper is real logging, but the
analyzer reports a silent exception because it cannot follow the custom helper.

## Accuracy baseline

The labelled accuracy dataset contains 45 examples: 35 tuning cases and 10
held-out cases. The held-out cases are never used to tune rules.

Run the measurement script:

```powershell
python scripts/accuracy.py
```

The starting results, recorded before changing any rule, are:

| Dataset | Cases | Precision | Recall | Accuracy |
|---|---:|---:|---:|---:|
| Tuning | 35 | 94.12% | 80.00% | 86.49% |
| Held out | 10 | 66.67% | 40.00% | 60.00% |
| Combined | 45 | 90.00% | 72.00% | 80.85% |

The detailed misses and false alarms are stored in
[`docs/accuracy-baseline.json`](docs/accuracy-baseline.json).

After the Phase 2 analyzer fixes, the same 45 cases measured:

| Dataset | Cases | Precision | Recall | Accuracy |
|---|---:|---:|---:|---:|
| Tuning | 35 | 100.00% | 100.00% | 100.00% |
| Held out | 10 | 100.00% | 100.00% | 100.00% |
| Combined | 45 | 100.00% | 100.00% | 100.00% |

The detailed current results are stored in
[`docs/accuracy-current.json`](docs/accuracy-current.json). These results are
limited to the labelled dataset and are not a claim about every Python project.

## Why AST?

Python's `ast` module turns source code into a structured syntax tree. SilentCatch
can inspect exception handlers, calls, and log messages without importing or
running the scanned project. This avoids side effects and makes rule results
repeatable.

## Current limitations

- Rules are deterministic and intentionally conservative; dynamic logging,
  metaprogramming, aliases, and custom wrappers may not be recognized.
- Custom logging wrappers can be missed or wrongly flagged because the analyzer
  does not perform cross-function call analysis.
- HTTP response tracking is direct and function-local; helper functions that
  check status may not be recognized.
- Requests timeout detection requires an explicit `timeout` keyword.
- The analyzer does not judge whether a log message contains enough context.
- API/database detection covers common libraries and object names, not every
  framework.
- AI explanations require internet access and a valid OpenAI API key.
- ZIP extraction is capped to protect the host, but large projects can still
  take time to scan.
- SARIF export is available, but the workflow does not upload to GitHub Code
  Scanning.
- The measured accuracy is limited to the labelled 45-case dataset.

## What I'd build next

- Add configurable rules and project-level settings.
- Improve cross-function taint and alias tracking.
- Add SARIF/GitHub Code Scanning output.
- Add an opt-in background scan for larger projects.

## License

MIT. See [LICENSE](LICENSE).
