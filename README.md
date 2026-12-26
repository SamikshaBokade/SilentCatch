# SilentCatch

SilentCatch scans Python source files for logging mistakes without executing the scanned code. It uses deterministic `ast` rules first and optional LLM explanations second.

## Features

- Finds Python files while skipping virtual environments, tests, generated files, caches, and build folders.
- Detects unlogged exception handlers, `print()` calls, secret references in logs, duplicate log messages, and API/database calls with no error logging.
- Recommends `DEBUG`, `INFO`, `WARNING`, or `ERROR` levels.
- Produces text or JSON reports.
- Offers a Streamlit UI and optional OpenAI explanations.

## Setup

```powershell
C:\Users\Samiksha\Desktop\SilentCatch\.venv\Scripts\python.exe -m pip install -e .
```

Activate the environment:

```powershell
.\.venv\Scripts\Activate.ps1
```

For optional LLM explanations, copy `.env.example` to `.env` and add your own key:

```text
OPENAI_API_KEY=your_key_here
```

Never commit `.env`.

## CLI

```powershell
silentcatch C:\path\to\project
silentcatch C:\path\to\project --format json --output report.json
```

Run the demo:

```powershell
silentcatch .\demo
```

## Streamlit UI

```powershell
streamlit run app.py
```

Enter a local folder, select severity levels, and scan. The UI never executes the scanned code.

## Tests

```powershell
python -m pytest -q
```

## Why `ast`?

`ast` parses source code into a structured syntax tree. SilentCatch can inspect exception handlers, calls, and log messages without importing or running the scanned project. This avoids side effects and makes rule results repeatable.

## How levels are chosen

- `DEBUG`: detailed developer diagnostics.
- `INFO`: normal application progress.
- `WARNING`: unexpected but recoverable conditions.
- `ERROR`: failures that need attention, especially exceptions and secret exposure.

## Limitations

- Dynamic logging calls and metaprogrammed code may not be recognized.
- A log call in an exception handler is assumed to be adequate; the analyzer does not judge message quality.
- API/database detection covers common names and libraries. Custom wrappers may need additional rules.
- LLM explanations are optional and are not used to decide rule findings.
