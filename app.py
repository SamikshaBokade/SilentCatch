from __future__ import annotations

import json

import streamlit as st
from dotenv import load_dotenv

from silentcatch.llm import explain_finding
from silentcatch.report import analyze_folder, finding_to_dict


load_dotenv()

st.set_page_config(page_title="SilentCatch", page_icon="SC", layout="wide")

st.title("SilentCatch")
st.caption("Rules-first Python logging analysis. Scanned code is never executed.")

folder = st.text_input("Local folder to scan", placeholder=r"C:\Users\you\project")
severity = st.multiselect(
    "Severity",
    options=("ERROR", "WARNING", "INFO"),
    default=("ERROR", "WARNING"),
)
use_llm = st.checkbox("Add LLM explanations", value=False)

if st.button("Scan folder", type="primary"):
    if not folder:
        st.error("Enter a local folder path.")
    else:
        try:
            findings = analyze_folder(folder)
        except (FileNotFoundError, NotADirectoryError) as error:
            st.error(str(error))
        else:
            filtered = [finding for finding in findings if finding.severity in severity]
            st.metric("Findings", len(filtered))

            if filtered:
                rows = [finding_to_dict(finding) for finding in filtered]
                st.dataframe(rows, use_container_width=True)

                for finding in filtered:
                    with st.expander(
                        f"{finding.file}:{finding.line} - {finding.rule_id}"
                    ):
                        st.write(finding.problem)
                        st.write(f"Suggested level: **{finding.suggested_level}**")
                        st.write(finding.suggested_fix)
                        if use_llm:
                            try:
                                st.write(explain_finding(finding))
                            except RuntimeError as error:
                                st.warning(str(error))

                st.download_button(
                    "Download JSON report",
                    json.dumps(rows, indent=2),
                    file_name="silentcatch-report.json",
                    mime="application/json",
                )
            else:
                st.success("No findings match the selected severity levels.")
