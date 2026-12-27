from __future__ import annotations

import json
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import BadZipFile

import streamlit as st
from dotenv import load_dotenv

from silentcatch.config import RULE_IDS
from silentcatch.explanations import get_rule_explanation
from silentcatch.help_content import load_user_manual, search_faq
from silentcatch.llm import explain_finding
from silentcatch.rendering import code_preview_html
from silentcatch.report import analyze_folder, finding_to_dict
from silentcatch.ui import filter_findings, finding_key
from silentcatch.zip_utils import extract_zip

load_dotenv()

st.set_page_config(page_title="SilentCatch", page_icon="SC", layout="wide")

THEME_CSS = """
<style>
:root {
  --bg: #0D1117;
  --panel: #161B22;
  --lime: #B6FF3C;
  --violet: #A78BFA;
  --red: #FF5C7A;
  --amber: #FFC857;
  --border: #30363D;
  --text: #F5F7FA;
  --muted: #A9B1BD;
  --font-mono: "SFMono-Regular", Consolas, "Liberation Mono", Menlo, monospace;
  --font-sans: Inter, system-ui, -apple-system, "Segoe UI", sans-serif;
}
[data-testid="stAppViewContainer"] {
  background: var(--bg);
  color: var(--text);
  font-family: var(--font-sans);
}
[data-testid="stSidebar"] {
  background: #11161D;
  border-right: 1px solid var(--border);
}
[data-testid="stMetric"] {
  background: var(--panel);
  border: 1px solid var(--border);
  border-radius: 10px;
  padding: 0.75rem;
  transition: transform 160ms ease, border-color 160ms ease;
}
[data-testid="stMetric"]:hover {
  transform: translateY(-3px);
  border-color: var(--lime);
}
[data-testid="stExpander"] {
  transition: transform 160ms ease, border-color 160ms ease;
}
[data-testid="stExpander"]:hover {
  transform: translateY(-2px);
  border-color: var(--violet);
}
[data-testid="stMetricLabel"], [data-testid="stMetricValue"] {
  color: var(--text);
}
[data-testid="stButton"] button {
  transition: transform 160ms ease, filter 160ms ease;
}
[data-testid="stButton"] button:hover {
  transform: translateY(-2px);
  filter: brightness(1.12);
}
[data-testid="stButton"] button:active {
  transform: translateY(1px);
}
[data-testid="stButton"] button[kind="primary"] {
  background: var(--lime);
  border-color: var(--lime);
  color: var(--bg);
}
[data-baseweb="tab"][aria-selected="true"] {
  border-bottom-color: var(--lime);
  color: var(--lime);
}
h1, h2, h3, [data-testid="stMetricLabel"], [data-testid="stMetricValue"] {
  font-family: var(--font-mono);
}
@media (prefers-reduced-motion: reduce) {
  [data-testid="stMetric"],
  [data-testid="stExpander"],
  [data-testid="stButton"] button {
    transition: none;
  }
  [data-testid="stMetric"]:hover,
  [data-testid="stExpander"]:hover,
  [data-testid="stButton"] button:hover,
  [data-testid="stButton"] button:active {
    transform: none;
  }
}
</style>
"""

st.markdown(THEME_CSS, unsafe_allow_html=True)

st.session_state.setdefault("findings", [])
st.session_state.setdefault("explanations", {})
st.session_state.setdefault("scan_complete", False)
st.session_state.setdefault("hidden_findings", set())


def _scan_source(source: str, folder: str, uploaded_zip) -> list:
    if source == "Demo":
        demo_folder = Path(__file__).resolve().parent / "demo"
        return analyze_folder(demo_folder, relative_paths=True)

    if source == "Folder":
        if not folder:
            raise ValueError("Enter a local folder path.")
        return analyze_folder(folder, relative_paths=True)

    if uploaded_zip is None:
        raise ValueError("Upload a ZIP file first.")

    with TemporaryDirectory() as temporary_folder:
        extraction_folder = Path(temporary_folder)
        extract_zip(uploaded_zip, extraction_folder)
        return analyze_folder(extraction_folder, relative_paths=True)


def _render_issue(finding, use_llm: bool) -> None:
    explanation = get_rule_explanation(finding.rule_id)
    st.markdown(f"### {explanation.title}")
    st.write(
        f"**Location:** `{finding.file}:{finding.line}` in `{finding.function_name}`"
    )
    st.write(f"**Confidence:** {finding.confidence}")
    if finding.code_preview:
        st.markdown(code_preview_html(finding), unsafe_allow_html=True)
    else:
        st.caption("Code preview unavailable.")

    st.markdown("**Why it matters**")
    st.write(explanation.why_it_matters)
    st.markdown("**How to fix**")
    for step in explanation.how_to_fix:
        st.write(f"- {step}")

    st.markdown("**Example fix (may need changes)**")
    st.markdown("**Before**")
    st.code(explanation.example_before, language="python")
    st.markdown("**After**")
    st.code(explanation.example_after, language="python")

    finding_identifier = finding_key(finding)
    hidden_findings = st.session_state.hidden_findings
    if finding_identifier in hidden_findings:
        if st.button("Restore finding", key=f"restore-{finding_identifier}"):
            hidden_findings.remove(finding_identifier)
            st.rerun()
    elif st.button("Hide false positive", key=f"hide-{finding_identifier}"):
        hidden_findings.add(finding_identifier)
        st.rerun()

    if use_llm:
        ai_explanation = st.session_state.explanations.get(finding_identifier)
        if ai_explanation:
            st.write(ai_explanation)
        elif st.button("Explain this issue", key=f"explain-{finding_identifier}"):
            try:
                ai_explanation = explain_finding(finding)
            except RuntimeError as error:
                st.warning(str(error))
            else:
                st.session_state.explanations[finding_identifier] = ai_explanation
                st.write(ai_explanation)


@st.dialog("Help", width="large")
def _show_help_dialog() -> None:
    user_manual_tab, faq_tab = st.tabs(["User Manual", "FAQ"])

    with user_manual_tab:
        st.markdown(load_user_manual())

    with faq_tab:
        query = st.text_input(
            "Search FAQ",
            placeholder="Search questions or answers",
        )
        for question, answer in search_faq(query):
            with st.expander(question):
                st.write(answer)

    if st.button("Close Help", key="close-help"):
        st.rerun()


title_column, help_column = st.columns([8, 1], vertical_alignment="center")
with title_column:
    st.title("SilentCatch")
with help_column:
    if st.button("❓ Help", key="help-button"):
        _show_help_dialog()

st.caption("Rules-first Python logging analysis. Scanned code is never executed.")

source = st.sidebar.radio("Source", options=("Demo", "ZIP", "Folder"), index=0)
folder = ""
uploaded_zip = None

if source == "Folder":
    folder = st.sidebar.text_input(
        "Local folder",
        placeholder=r"C:\Users\you\project",
    )
elif source == "ZIP":
    uploaded_zip = st.sidebar.file_uploader("ZIP project", type=["zip"])
    st.sidebar.caption("ZIP limit: 10 MB compressed, 50 MB extracted.")

severity = st.sidebar.multiselect(
    "Severity",
    options=("ERROR", "WARNING"),
    default=("ERROR", "WARNING"),
)
rule_filter = st.sidebar.multiselect(
    "Rules",
    options=sorted(RULE_IDS),
    default=sorted(RULE_IDS),
)
show_hidden = st.sidebar.checkbox("Show hidden false positives", value=False)
use_llm = st.sidebar.checkbox("Enable AI explanations", value=False)
scan = st.sidebar.button("Scan", type="primary")

if scan:
    st.session_state.scan_complete = False
    try:
        st.session_state.findings = _scan_source(source, folder, uploaded_zip)
    except (BadZipFile, OSError, RuntimeError, ValueError) as error:
        st.sidebar.error(str(error))
    else:
        st.session_state.scan_complete = True

findings = st.session_state.findings
search = st.text_input(
    "Search findings",
    placeholder="file, function, rule, or problem",
)
filtered = filter_findings(
    findings,
    severities=set(severity),
    rule_ids=set(rule_filter),
    query=search,
    hidden_findings=st.session_state.hidden_findings,
    show_hidden=show_hidden,
)

if not st.session_state.scan_complete:
    st.info("Choose a source in the sidebar, then select Scan.")
else:
    metric_columns = st.columns(3)
    metric_columns[0].metric("Findings", len(filtered))
    metric_columns[1].metric(
        "High",
        sum(finding.severity == "ERROR" for finding in filtered),
    )
    metric_columns[2].metric(
        "Warning",
        sum(finding.severity == "WARNING" for finding in filtered),
    )

    overview_tab, issues_tab = st.tabs(["Overview", "Issues"])

    with overview_tab:
        if filtered:
            rows = [finding_to_dict(finding) for finding in filtered]
            table = st.dataframe(
                rows,
                width="stretch",
                on_select="rerun",
                selection_mode="single-row",
                key="overview-table",
            )

            selected_rows = table.selection.rows
            if selected_rows:
                selected_finding = filtered[selected_rows[0]]
                st.markdown("**Selected issue**")
                _render_issue(selected_finding, use_llm)

            rule_counts = Counter(finding.rule_id for finding in filtered)
            st.markdown("**Findings chart**")
            st.bar_chart(
                [
                    {"Rule": rule_id, "Count": count}
                    for rule_id, count in sorted(rule_counts.items())
                ],
                x="Rule",
                y="Count",
            )
            st.markdown("**Findings by rule**")
            st.dataframe(
                [
                    {"Rule": rule_id, "Count": count}
                    for rule_id, count in sorted(rule_counts.items())
                ],
                width="stretch",
            )
            st.download_button(
                "Download JSON report",
                json.dumps(rows, indent=2),
                file_name="silentcatch-report.json",
                mime="application/json",
            )
        else:
            st.info("No issues found for the selected severity levels.")

    with issues_tab:
        if filtered:
            for finding in filtered:
                with st.expander(f"{finding.file}:{finding.line} - {finding.rule_id}"):
                    _render_issue(finding, use_llm)
        else:
            st.info("No issues found for the selected severity levels.")
