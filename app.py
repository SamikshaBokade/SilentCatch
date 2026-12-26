from __future__ import annotations

import json
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Protocol
from zipfile import BadZipFile, ZipFile

import streamlit as st
from dotenv import load_dotenv

from silentcatch.llm import explain_finding
from silentcatch.report import analyze_folder, finding_to_dict


load_dotenv()

st.set_page_config(page_title="SilentCatch", page_icon="SC", layout="wide")

st.session_state.setdefault("findings", [])
st.session_state.setdefault("explanations", {})
st.session_state.setdefault("scan_complete", False)


class _UploadedFile(Protocol):
    def getvalue(self) -> bytes: ...


def _extract_zip(uploaded_file: _UploadedFile, destination: Path) -> None:
    zip_path = destination / "upload.zip"
    zip_path.write_bytes(uploaded_file.getvalue())

    with ZipFile(zip_path) as archive:
        root = destination.resolve()
        for member in archive.infolist():
            target = (destination / member.filename).resolve()
            try:
                target.relative_to(root)
            except ValueError as error:
                raise ValueError("The ZIP contains a path outside its extraction folder.") from error

            if member.is_dir():
                target.mkdir(parents=True, exist_ok=True)
            else:
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(archive.read(member))


st.title("SilentCatch")
st.caption("Rules-first Python logging analysis. Scanned code is never executed.")

folder = st.text_input("Local folder to scan", placeholder=r"C:\Users\you\project")
uploaded_zip = st.file_uploader("Upload a ZIP project", type=["zip"])
severity = st.multiselect(
    "Severity",
    options=("ERROR", "WARNING"),
    default=("ERROR", "WARNING"),
)
use_llm = st.checkbox("Enable AI explanations", value=False)

scan_folder = st.button("Scan folder", type="primary")
scan_zip = st.button("Scan uploaded ZIP")
try_demo = st.button("Try demo")

if scan_folder:
    if not folder:
        st.error("Enter a local folder path.")
    else:
        try:
            st.session_state.findings = analyze_folder(folder)
            st.session_state.scan_complete = True
        except (FileNotFoundError, NotADirectoryError) as error:
            st.error(str(error))

if scan_zip:
    if uploaded_zip is None:
        st.error("Upload a ZIP file first.")
    else:
        try:
            with TemporaryDirectory() as temporary_folder:
                extraction_folder = Path(temporary_folder)
                _extract_zip(uploaded_zip, extraction_folder)
                st.session_state.findings = analyze_folder(extraction_folder)
                st.session_state.scan_complete = True
        except (BadZipFile, OSError, ValueError) as error:
            st.error(str(error))

if try_demo:
    demo_folder = Path(__file__).resolve().parent / "demo"
    st.session_state.findings = analyze_folder(demo_folder)
    st.session_state.scan_complete = True

findings = st.session_state.findings
filtered = [finding for finding in findings if finding.severity in severity]

if st.session_state.scan_complete:
    metric_columns = st.columns(3)
    metric_columns[0].metric("Findings", len(filtered))
    metric_columns[1].metric("High", sum(finding.severity == "ERROR" for finding in filtered))
    metric_columns[2].metric("Warning", sum(finding.severity == "WARNING" for finding in filtered))

    if filtered:
        rows = [finding_to_dict(finding) for finding in filtered]
        st.dataframe(rows, width="stretch")

        for finding in filtered:
            with st.expander(
                f"{finding.file}:{finding.line} - {finding.rule_id}"
            ):
                st.write(finding.problem)
                st.write(f"Suggested level: **{finding.suggested_level}**")
                st.write(finding.suggested_fix)
                if use_llm:
                    finding_key = (
                        f"{finding.file}:{finding.line}:{finding.rule_id}:{finding.problem}"
                    )
                    explanation = st.session_state.explanations.get(finding_key)
                    if explanation:
                        st.write(explanation)
                    elif st.button("Explain this issue", key=f"explain-{finding_key}"):
                        try:
                            explanation = explain_finding(finding)
                        except RuntimeError as error:
                            st.warning(str(error))
                        else:
                            st.session_state.explanations[finding_key] = explanation
                            st.write(explanation)

        st.download_button(
            "Download JSON report",
            json.dumps(rows, indent=2),
            file_name="silentcatch-report.json",
            mime="application/json",
        )
    else:
        st.success("No findings match the selected severity levels.")
