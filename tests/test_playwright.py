from __future__ import annotations

import io
from zipfile import ZipFile

import pytest
from playwright.sync_api import Page, expect

pytestmark = pytest.mark.playwright
APP_URL = "http://127.0.0.1:8501"


def test_demo_scan_in_browser(page: Page, streamlit_server) -> None:
    page.goto(APP_URL)

    page.get_by_role("radio", name="Demo").check()
    page.get_by_role("button", name="Scan", exact=True).click()

    expect(page.get_by_text("Findings", exact=True)).to_be_visible()
    expect(page.get_by_text("5", exact=True)).to_be_visible()


def test_zip_upload_in_browser(page: Page, streamlit_server, tmp_path) -> None:
    buffer = io.BytesIO()
    with ZipFile(buffer, "w") as archive:
        archive.writestr("app.py", "print('status')\n")
    zip_path = tmp_path / "project.zip"
    zip_path.write_bytes(buffer.getvalue())

    page.goto(APP_URL)
    page.get_by_role("radio", name="ZIP").check(force=True)
    page.locator('input[type="file"]').set_input_files(zip_path)
    page.get_by_role("button", name="Scan", exact=True).click()

    findings_metric = page.get_by_test_id("stMetric").filter(has_text="Findings")
    expect(findings_metric.get_by_text("1", exact=True)).to_be_visible()
    page.get_by_role("tab", name="Issues", exact=True).click()
    expect(
        page.get_by_text("app.py:1 - print-instead-of-log", exact=True)
    ).to_be_visible()


def test_filters_in_browser(page: Page, streamlit_server) -> None:
    page.goto(APP_URL)
    page.get_by_role("radio", name="Demo").check()
    page.get_by_role("button", name="Scan", exact=True).click()

    findings_metric = page.get_by_test_id("stMetric").filter(has_text="Findings")

    search = page.get_by_placeholder("file, function, rule, or problem")
    search.fill("secret")
    search.press("Enter")
    expect(findings_metric.get_by_text("1", exact=True)).to_be_visible()

    search.fill("")
    search.press("Enter")
    page.get_by_role("button", name="Remove ERROR").click()
    expect(findings_metric.get_by_text("2", exact=True)).to_be_visible()
