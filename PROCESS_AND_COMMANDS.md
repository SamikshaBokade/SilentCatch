# SilentCatch: Process and Commands

## Project links

- GitHub repository: https://github.com/SamikshaBokade/SilentCatch
- Local Streamlit UI: http://localhost:8501

## 1. Create and activate a virtual environment

```powershell
cd C:\Users\Samiksha\Desktop\SilentCatch
C:\Users\Samiksha\AppData\Local\Programs\Python\Python312\python.exe -m venv .venv
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

## 2. Install the project

```powershell
python -m pip install -e .
python -m pip install pytest
```

## 3. Run tests

```powershell
python -m pytest -q
```

The suite includes analyzer, report, LLM error handling, and Streamlit UI tests.

## 4. Run the CLI

```powershell
silentcatch C:\path\to\project
silentcatch C:\path\to\project --format json --output report.json
silentcatch .\demo
```

## 5. Run the Streamlit UI

```powershell
streamlit run app.py
```

Open `http://localhost:8501`.

The UI supports:

- Scanning a local folder
- Uploading and scanning a ZIP project
- Trying the included demo
- Filtering by ERROR or WARNING
- Viewing total, High, and Warning counts
- Requesting an AI explanation for one issue at a time
- Downloading a JSON report

## 6. Optional LLM explanation

Copy `.env.example` to `.env` and add your key:

```text
OPENAI_API_KEY=your_key_here
```

Never commit `.env`.

## 7. Git commands

```powershell
git init
git add .
git commit -m "Build SilentCatch rules-first logging analyzer"
git remote add origin https://github.com/SamikshaBokade/SilentCatch.git
git push -u origin master
```

For later changes:

```powershell
git add .
git commit -m "Describe the change"
git push
```

To update the public repository with the current changes:

```powershell
git add app.py src tests PROCESS_AND_COMMANDS.md SilentCatch_Process_and_Commands.zip SilentCatch_Test_Data.zip
git commit -m "Update SilentCatch fixes and UI"
git push origin master
```

## 8. Project behavior

- The scanner finds `.py` files only.
- It skips virtual environments, tests, generated files, caches, and build folders.
- It parses source with Python's `ast` module without running scanned code.
- Rules detect unlogged exceptions, `print()` calls, secret references in logs, duplicate log messages, and API/database calls without error logging.
- LLM explanations receive finding metadata only, not source code.
- AI explanation requests happen only when the user clicks **Explain this issue**.
- Scan results remain available while severity filters change.

## 9. Create the test-data ZIP

The test ZIP contains the demo project and can be uploaded in the Streamlit UI.

```powershell
Compress-Archive -LiteralPath .\demo -DestinationPath .\SilentCatch_Test_Data.zip -CompressionLevel Optimal
```

To verify the ZIP's findings:

```powershell
silentcatch .\demo
```

The demo should report five findings: API/database call, unlogged exception,
`print()` usage, secret reference, and duplicate log message.
