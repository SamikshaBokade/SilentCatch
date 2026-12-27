from __future__ import annotations

import subprocess
import sys
import time
import urllib.request
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
APP_URL = "http://127.0.0.1:8501"


@pytest.fixture(scope="session")
def streamlit_server():
    process = subprocess.Popen(
        [
            sys.executable,
            "-m",
            "streamlit",
            "run",
            "app.py",
            "--server.headless",
            "true",
            "--server.port",
            "8501",
        ],
        cwd=ROOT,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
    )
    deadline = time.monotonic() + 30
    while time.monotonic() < deadline:
        if process.poll() is not None:
            output = process.stdout.read() if process.stdout else ""
            raise RuntimeError(f"Streamlit server exited early:\n{output}")
        try:
            with urllib.request.urlopen(
                f"{APP_URL}/_stcore/health",
                timeout=1,
            ) as response:
                if response.status == 200:
                    break
        except OSError:
            time.sleep(0.25)
    else:
        process.terminate()
        raise RuntimeError("Streamlit server did not become ready.")

    yield

    process.terminate()
    process.wait(timeout=10)
