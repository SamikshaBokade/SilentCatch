from __future__ import annotations

from pathlib import Path

MANUAL_PATH = Path(__file__).resolve().parents[2] / "docs" / "USER_MANUAL.md"

FALLBACK_MANUAL = """# SilentCatch Help

SilentCatch reads Python code and looks for logging mistakes. It does not run
the scanned code.

Choose Demo to try the included example. Choose ZIP to upload a project ZIP.
Choose Folder to scan a local folder.

The result cards show the number of findings, ERROR issues, and WARNING issues.
Open the Issues tab to read each finding and its suggested fix.
"""

FAQ_ITEMS = (
    (
        "What does SilentCatch do?",
        "SilentCatch reads Python source code and looks for common logging "
        "mistakes. It shows the file, line, function, severity, explanation, "
        "and suggested fix.",
    ),
    (
        "What is a log, and why does it matter?",
        "A log is a record that software writes about an event. A good log helps "
        "a developer understand what happened when an error occurred. A missing "
        "log can hide the cause of a failure.",
    ),
    (
        "Does it run my code?",
        "No. SilentCatch parses Python code with the AST module. It does not "
        "import or run the scanned project.",
    ),
    (
        "Which files can it check?",
        "SilentCatch checks `.py` Python source files. It skips common virtual "
        "environment, test, build, cache, generated, and site-package folders.",
    ),
    (
        "Can it check a website, app link or API?",
        "No. SilentCatch does not test websites or send API requests. It can "
        "notice API-related code patterns, such as a requests call without a "
        "timeout, but it does not contact the service.",
    ),
    (
        "How do I try it without my own project?",
        "Choose **Demo** in the sidebar and select **Scan**. The demo uses the "
        "included `demo/sample_project.py` file.",
    ),
    (
        "How do I upload a ZIP, and what are the size limits?",
        "Choose **ZIP** in the sidebar, upload a `.zip` file, and select **Scan**."
        " The app allows 10 MB compressed, 50 MB after extraction, and 1,000 "
        "files.",
    ),
    (
        "What folder path should I enter?",
        "Enter the full local folder path, such as "
        "`C:\\Users\\YourName\\Desktop\\MyProject`. Folder scanning works in the "
        "local app. The hosted app cannot read folders on your computer.",
    ),
    (
        "Why are some files, such as tests, skipped?",
        "The scanner excludes test folders and common generated or temporary "
        "folders. It also skips virtual environments, build folders, caches, "
        "and site-packages.",
    ),
    (
        "What do ERROR and WARNING mean?",
        "`ERROR` means the rule considers the issue serious. `WARNING` means it "
        "is less serious. Confidence is separate: High, Medium, or Low shows "
        "how certain the rule is.",
    ),
    (
        "What does each issue type mean?",
        "SilentCatch reports silent exceptions, API/database calls without error "
        "logs, secrets in logs or print output, syntax errors, print use, "
        "duplicate messages, requests calls without timeouts, and unchecked HTTP "
        "response status. Open the issue detail to see the exact meaning and fix.",
    ),
    (
        "Why did it find no issues? Does that mean my code is perfect?",
        "No issues may mean the selected code has no matching rule. It can also "
        "mean filters hid findings or a rule could not understand the code. "
        "SilentCatch does not prove that code is perfect.",
    ),
    (
        "What if a finding is wrong?",
        "Open the issue and select **Hide false positive**. The issue leaves the "
        "current view. Tick **Show hidden false positives** to restore it.",
    ),
    (
        "How do I fix an issue?",
        "Open the issue detail and read **Why it matters**, **How to fix**, and "
        "the before-and-after example. Ask a developer to apply the fix and "
        "review it in the project.",
    ),
    (
        "How do I download the report?",
        "Open the **Overview** tab and select **Download JSON report**. The "
        "downloaded file is named `silentcatch-report.json`.",
    ),
    (
        "Do I need AI or an API key?",
        "No. SilentCatch has built-in explanations and does not need AI for "
        "normal use. AI explanations are optional and require an OpenAI API key.",
    ),
    (
        "What is sent to the AI, and can it cost money?",
        "The app sends only finding metadata: rule name, problem text, severity, "
        "suggested level, and rule fix. It does not send source code. An API "
        "request may cost money, so check OpenAI pricing.",
    ),
    (
        "Is my uploaded code stored?",
        "The app does not save source code in its report or session state. A ZIP "
        "is extracted to a temporary folder and the folder is deleted after "
        "scanning. The hosting provider may have its own upload handling.",
    ),
    (
        "Why is my ZIP or folder scan failing?",
        "A folder may not exist or may not be a folder. A ZIP may be wrong, "
        "damaged, unsafe, larger than 10 MB compressed, or too large after "
        "extraction. Check the path and ZIP, then try again.",
    ),
)


def load_user_manual(path: Path = MANUAL_PATH) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except FileNotFoundError:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(FALLBACK_MANUAL, encoding="utf-8")
        return FALLBACK_MANUAL


def search_faq(query: str) -> list[tuple[str, str]]:
    normalized = query.strip().lower()
    if not normalized:
        return list(FAQ_ITEMS)
    return [
        (question, answer)
        for question, answer in FAQ_ITEMS
        if normalized in f"{question} {answer}".lower()
    ]
