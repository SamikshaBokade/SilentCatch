# SilentCatch user manual

This manual is for people with no technical background.

## One-page quick start

1. Open the SilentCatch project folder.
2. Open PowerShell in that folder.
3. Activate the app environment by typing:

   ```powershell
   .\.venv\Scripts\Activate.ps1
   ```

   You should see `(.venv)` at the start of the PowerShell line.

4. Start the app by typing:

   ```powershell
   streamlit run app.py
   ```

   You should see a local address such as `http://localhost:8501`.

5. Open `http://localhost:8501` in your browser.
6. In the sidebar, choose **Demo**.
7. Select **Scan**.
8. Read the three numbers at the top:
   - **Findings**: the number of issues shown.
   - **High**: the number of serious `ERROR` issues.
   - **Warning**: the number of `WARNING` issues.
9. Open the **Issues** tab to read each issue.
10. Close the app by pressing `Ctrl+C` in PowerShell.

[Screenshot: local app after a Demo scan]

## 1. What SilentCatch is

Imagine a shop that keeps a diary.

A shop worker writes down problems, orders, and customer actions. If an error
happens, the diary should explain what went wrong. SilentCatch is like an
inspector who reads that diary-writing code.

SilentCatch reads Python code. Python is a programming language. The app looks
for missing or weak logging. Logging means writing a record about an event.

SilentCatch does not run the scanned Python code. It reads the code as text and
checks its structure. It does not test a website or call an API.

An API is a way for one computer program to talk to another program. SilentCatch
can notice API-related code patterns, but it does not send a real request.

## 2. Who it is for

SilentCatch is useful for:

- Managers who want a simple report before a release.
- QA testers who want to find common logging mistakes.
- Developers who want a quick first check.
- Teams that want to protect secrets from logs.

Logging matters because it creates a record of what happened. A good log helps
a developer find the cause of a failure. A missing log can hide the failure.

## 3. What SilentCatch can check

SilentCatch can find these issue types:

| Issue type | Severity | Simple meaning |
|---|---|---|
| Silent exception | ERROR | An error is caught, but it is not recorded. |
| API or database call without error log | ERROR | A call can fail, but the handler does not log the failure. |
| Secret written to a log | ERROR | A password, token, key, or secret may be written to a log. |
| Secret printed to output | ERROR | A secret may be printed in a terminal or captured output. |
| Python syntax error | ERROR | Python cannot read the file because its text is not valid Python. |
| Print used instead of logging | WARNING | `print()` is used instead of a logger. |
| Repeated log message | WARNING | The same message is logged more than once. |
| Requests call has no timeout | WARNING | A request can wait forever because no timeout is set. |
| HTTP response status unchecked | WARNING | A response status is never checked. |

SilentCatch scans `.py` files only. A `.py` file is a Python source code file.

The app also gives each issue a confidence level:

- **High**: the rule is more certain.
- **Medium**: the rule is likely.
- **Low**: the rule is less certain.

Confidence is not the same as severity. A `High` confidence issue can still be
a `WARNING`.

## 4. What SilentCatch cannot check

SilentCatch cannot:

- Run your Python project.
- Import your project.
- Test a website.
- Send a request to an API.
- Check whether a website is online.
- Check every possible custom logging helper.
- Understand every unusual code pattern.
- Decide whether every log message has enough detail.
- Check every database or API framework.
- Guarantee that every result is correct.

The rules are intentionally careful. They may miss a problem or flag something
that is not a problem. Review the result with a developer.

## 5. Install SilentCatch on Windows

You need:

- A Windows computer.
- A copy of the SilentCatch project folder.
- Internet access for the installation.
- Python 3.10 or newer.

### Step 1: Install Python

1. Open a browser.
2. Visit the official Python download page at `python.org`.
3. Download Python 3.10 or newer.
4. Run the downloaded installer.
5. Tick **Add python.exe to PATH**.
6. Select **Install Now**.

You should see a successful installation message.

### Step 2: Check Python

1. Open PowerShell.

   PowerShell is a text window where you type commands.

2. Type:

   ```powershell
   python --version
   ```

3. Press `Enter`.

You should see a line starting with `Python 3.`.

### Step 3: Get the project folder

1. Ask your developer for a copy of the SilentCatch project folder.
2. Save it in a simple place, such as your Desktop.

You should see a folder containing files such as `app.py`, `README.md`, and
`pyproject.toml`.

### Step 4: Open the project folder in PowerShell

1. Open PowerShell.
2. Type this example:

   ```powershell
   cd "C:\Users\YourName\Desktop\SilentCatch"
   ```

3. Replace the example path with your real folder path.
4. Press `Enter`.

You should see the project folder name in the PowerShell prompt.

A folder path is the address of a folder on your computer.

### Step 5: Create a virtual environment

A virtual environment is a private Python space for this app.

1. Type:

   ```powershell
   python -m venv .venv
   ```

2. Press `Enter`.
3. Wait for the command to finish.

You should see a new `.venv` folder inside the project.

### Step 6: Activate the virtual environment

1. Type:

   ```powershell
   .\.venv\Scripts\Activate.ps1
   ```

2. Press `Enter`.

You should see `(.venv)` at the start of the PowerShell line.

If PowerShell blocks the command, type:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

Then run the activation command again.

### Step 7: Install SilentCatch

1. Type:

   ```powershell
   python -m pip install -e ".[dev]"
   ```

2. Press `Enter`.
3. Wait for the installation to finish.

You should see messages saying that packages were installed.

### Step 8: Start the app

1. Type:

   ```powershell
   streamlit run app.py
   ```

2. Press `Enter`.

You should see a local address, normally `http://localhost:8501`.

### Step 9: Open the app

1. Open your browser.
2. Visit `http://localhost:8501`.

You should see the SilentCatch title and a sidebar.

[Screenshot: first local app screen]

## 6. Open and close the app

### Open the local app

1. Open PowerShell.
2. Go to the SilentCatch folder.
3. Activate `.venv`.
4. Type `streamlit run app.py`.
5. Press `Enter`.
6. Open `http://localhost:8501` in your browser.

### Open the live app

1. Open this link:

   https://silentcatch.streamlit.app/

2. Choose **Demo** or **ZIP**.

The hosted app cannot scan a folder on your computer.

### Close the local app

1. Return to the PowerShell window.
2. Press `Ctrl+C`.

You should see the server stop.

3. Close the browser tab.

## 7. Try the demo

The demo uses the included `demo/sample_project.py` file.

1. Open the app.
2. In the sidebar, choose **Demo**.
3. Select **Scan**.

You should see:

- A **Findings** number.
- A **High** number.
- A **Warning** number.
- An **Overview** tab.
- An **Issues** tab.

[Screenshot: demo selected and Scan button]

[Screenshot: results screen]

## 8. Upload a ZIP

A ZIP is a compressed folder. It can contain several files in one package.

1. In the sidebar, choose **ZIP**.
2. Use the ZIP upload area to choose a `.zip` file.
3. Select **Scan**.

The app allows:

- Up to 10 MB of compressed ZIP data.
- Up to 50 MB after extraction.
- Up to 1,000 files.

You should see findings for Python files inside the ZIP.

The app reads the extracted files before deleting its temporary folder.

[Screenshot: ZIP source and upload area]

## 9. Scan a folder

Use this only with the local app. The live hosted app cannot access local
folders.

1. In the sidebar, choose **Folder**.
2. Enter the folder path in **Local folder**.
3. Select **Scan**.

Example:

```text
C:\Users\YourName\Desktop\MyProject
```

You should see findings for Python files in that folder.

SilentCatch skips common folders such as `.venv`, `venv`, `tests`, `build`, and
`dist`. It also skips generated files.

## 10. Read the results

### The three numbers

**Findings**

- This is the number of issues shown after filters.
- It is not the number of files.

**High**

- This is the number of `ERROR` findings.
- `ERROR` means the rule considers the issue serious.

**Warning**

- This is the number of `WARNING` findings.
- `WARNING` means the rule considers the issue less serious.

### Severity and issue types

#### Silent exception

- Rule: `except-no-log`
- Severity: `ERROR`
- Meaning: An error is caught, but the code does not record it.
- Why it matters: The failure can disappear.
- Ask a developer to: Log the exception and add useful context.

#### API or database call without error log

- Rule: `api-db-no-error-log`
- Severity: `ERROR`
- Meaning: A call can fail, but the handler does not log the failure.
- Why it matters: A network or database problem is hard to trace.
- Ask a developer to: Catch the expected error and log it with context.

#### Secret written to a log

- Rule: `secret-in-log`
- Severity: `ERROR`
- Meaning: A secret may be written to a log.
- Why it matters: A secret in a log may be copied or reused.
- Ask a developer to: Remove the secret and log a safe request ID instead.

#### Secret printed to output

- Rule: `secret-in-print`
- Severity: `ERROR`
- Meaning: A secret may be printed.
- Why it matters: A terminal or CI log may store the secret.
- Ask a developer to: Stop printing it and use a safe log message.

#### Python syntax error

- Rule: `syntax-error`
- Severity: `ERROR`
- Meaning: Python cannot read the file.
- Why it matters: The file cannot be checked normally and may not run.
- Ask a developer to: Fix the punctuation or syntax on the reported line.

#### Print used instead of logging

- Rule: `print-instead-of-log`
- Severity: `WARNING`
- Meaning: `print()` is used instead of a logger.
- Why it matters: `print()` has no log level and is harder to filter.
- Ask a developer to: Replace it with a logger method.

#### Repeated log message

- Rule: `duplicate-log-message`
- Severity: `WARNING`
- Meaning: The same message is logged more than once.
- Why it matters: Repeated text can make logs noisy.
- Ask a developer to: Add distinct context or reuse a constant.

#### Requests call has no timeout

- Rule: `requests-no-timeout`
- Severity: `WARNING`
- Meaning: A request has no timeout.
- Why it matters: The request can wait forever.
- Ask a developer to: Add a positive timeout or project timeout policy.

#### HTTP response status unchecked

- Rule: `http-status-unchecked`
- Severity: `WARNING`
- Meaning: A response status is never checked.
- Why it matters: An error response may be used as if it were valid.
- Ask a developer to: Call `raise_for_status()` or check `status_code`.

### Read an issue

1. Open the **Issues** tab.
2. Select an issue row.

You should see:

- A readable title.
- File path.
- Line number.
- Function name.
- Confidence.
- Code preview.
- Why it matters.
- How to fix.
- A before-and-after example.

The problem line is highlighted. Secret values are masked as `[REDACTED]`.

[Screenshot: issue detail]

### Overview tab

The **Overview** tab shows:

- A table of findings.
- A chart by rule.
- A table of rule counts.
- A **Download JSON report** button.

You can select a table row. The selected issue detail appears below the table.

[Screenshot: Overview tab]

## 11. Filter the results

### Filter by severity

1. Find **Severity** in the sidebar.
2. Remove `ERROR` or `WARNING`.

The numbers and issue list update.

### Filter by rule

1. Find **Rules** in the sidebar.
2. Remove rules you do not want to see.

The numbers and issue list update.

### Search

1. Find **Search findings** in the main area.
2. Type a file name, function name, rule name, or problem word.
3. Press `Enter`.

The results update.

### Hide a false positive

A false positive is a result that is wrong for your code.

1. Open an issue detail.
2. Select **Hide false positive**.

The issue leaves the current view.

### Restore a hidden issue

1. Tick **Show hidden false positives** in the sidebar.
2. Open the hidden issue.
3. Select **Restore finding**.

The issue returns to the normal view.

[Screenshot: filter controls]

## 12. Download a report

1. Open the **Overview** tab.
2. Select **Download JSON report**.

You should receive a file named `silentcatch-report.json`.

JSON is a text format that computers can read. The report includes the finding,
file, line, function, severity, confidence, explanation, fix steps, example,
and masked code preview.

[Screenshot: JSON download button]

## 13. Optional AI explanations

AI explanations are optional. The app has built-in explanations without AI.

The AI feature sends only finding metadata. It does not send source code.

The metadata includes:

- Rule name.
- Problem text.
- Severity.
- Suggested level.
- Rule fix.

The app does not send the file path or source code.

The AI request may cost money. Check the current OpenAI pricing before using it.

### Set up the API key

An API key is a private password for an API service.

1. Open the SilentCatch project folder.
2. Copy `.env.example`.
3. Name the copy `.env`.
4. Open `.env` in Notepad.
5. Replace `your_openai_api_key_here` with your own key.
6. Save the file.

Never share the key. Never put it in GitHub or a screenshot.

### Use AI explanations

1. Open the app.
2. Tick **Enable AI explanations** in the sidebar.
3. Scan a project.
4. Open an issue.
5. Select **Explain this issue**.

The app uses the key only when you click this button.

If the key is missing, the app shows a warning.

## 14. Common problems

### `python` is not recognized

1. Install Python 3.10 or newer.
2. Tick **Add python.exe to PATH** during installation.
3. Close and reopen PowerShell.
4. Run `python --version`.

### PowerShell blocks activation

1. Run:

   ```powershell
   Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
   ```

2. Run the activation command again.

### `streamlit` is not recognized

1. Activate `.venv`.
2. Run:

   ```powershell
   python -m pip install -e ".[dev]"
   ```

3. Start the app again.

### The app says the folder does not exist

1. Check the folder path.
2. Check spelling.
3. Check that the folder is still on your computer.

### The app says to upload a ZIP

1. Choose **ZIP** in the sidebar.
2. Upload a `.zip` file.

### The ZIP is rejected

The ZIP may be:

- Larger than 10 MB compressed.
- Larger than 50 MB after extraction.
- A wrong file type.
- Unsafe or damaged.

Use a smaller, valid ZIP.

### The app says no issues were found

Check:

- Severity filters.
- Rule filters.
- Search text.
- The selected source.

The app may also have found no issues in the selected code.

### The live app cannot scan a folder

The hosted app cannot read folders on your computer.

Use:

- **Demo** on the hosted app.
- **ZIP** on the hosted app.
- **Folder** on the local app.

### AI explanation does not work

Check:

- `.env` exists.
- The key is in `.env`.
- Internet access is available.
- The key is valid.
- The account has enough API credit.

## 15. Short glossary

**API**

A way for one computer program to talk to another program.

**Error**

A problem that stopped or disrupted an action.

**Folder path**

The address of a folder on your computer.

**JSON**

A text format used to store and share structured data.

**Log**

A record of an event created by software.

**Python**

A programming language used to write software.

**Severity**

How serious SilentCatch considers a finding.

**Terminal**

A text window where you type commands.

**Warning**

A less serious issue that still needs review.

**ZIP**

A compressed folder that can hold several files.

## 16. What this manual could not verify

The following items were not verified on a fresh Windows computer:

- Every Python installation method.
- Every Windows PowerShell setting.
- Every antivirus or company security rule.

The following items were not tested:

- A real OpenAI API request.
- OpenAI billing or API credit.
- Every possible ZIP file.
- Every custom logger or wrapper.

The app and its current features were checked through the project code and
automated tests. The local app was started and answered on `localhost:8501`.
