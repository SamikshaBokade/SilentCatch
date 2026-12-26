# SilentCatch

SilentCatch finds logging mistakes in Python projects before they reach production.
It uses deterministic AST rules first, then offers optional AI explanations without
executing scanned code.

![SilentCatch demo](docs/silentcatch-demo.png)

## Features

- Scans Python files without importing or running the scanned project.
- Skips virtual environments, tests, generated files, caches, and build folders.
- Detects unlogged exceptions, `print()` calls, secret references in logs,
  duplicate messages, and API/database calls without error logging.
- Filters findings by `ERROR` and `WARNING`.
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

## CLI

```powershell
silentcatch .
silentcatch . --format json --output report.json
silentcatch ./demo
```

The CLI scans `.py` files only and writes a text report by default.

## Streamlit UI

```powershell
streamlit run app.py
```

Open `http://localhost:8501`. Choose a local folder or upload a ZIP, then scan
the project. Use **Try demo** to run the included example without configuring
a project.

## Tests and style

```powershell
python -m pytest -q
python -m ruff check .
python -m ruff format --check .
```

## Why AST?

Python's `ast` module turns source code into a structured syntax tree. SilentCatch
can inspect exception handlers, calls, and log messages without importing or
running the scanned project. This avoids side effects and makes rule results
repeatable.

## Current limitations

- Rules are deterministic and intentionally conservative; dynamic logging,
  metaprogramming, aliases, and custom wrappers may not be recognized.
- The analyzer does not judge whether a log message contains enough context.
- API/database detection covers common libraries and object names, not every
  framework.
- AI explanations require internet access and a valid OpenAI API key.
- ZIP extraction is capped to protect the host, but large projects can still
  take time to scan.

## What I'd build next

- Add configurable rules and project-level settings.
- Improve taint and alias tracking across assignments and functions.
- Add source links and exact code snippets to findings.
- Add SARIF/GitHub Code Scanning output.
- Add an opt-in background scan for larger projects.

## License

MIT. See [LICENSE](LICENSE).
