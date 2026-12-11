import html
from typing import Optional
import streamlit as st


def render_page_header(title: str, subtitle: str) -> None:
    st.markdown(
        f"""
        <div class="page-header">
            <h1>{html.escape(title)}</h1>
            <p>{html.escape(subtitle)}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_kpi_card(label: str, value: str, delta: str = "", delta_tone: str = "positive") -> None:
    delta_html = (
        f'<div class="kpi-delta {html.escape(delta_tone)}">{html.escape(delta)}</div>'
        if delta
        else ""
    )
    st.markdown(
        f"""
        <div class="kpi-card">
            <div class="kpi-label">{html.escape(label)}</div>
            <div class="kpi-value">{html.escape(str(value))}</div>
            {delta_html}
        </div>
        """,
        unsafe_allow_html=True,
    )


def badge_html(text: str, variant: str = "neutral") -> str:
    return f'<span class="badge badge-{html.escape(variant)}">{html.escape(text)}</span>'


def severity_variant(severity: str) -> str:
    sev = severity.lower()
    if sev in ("high", "critical", "abnormal"):
        return "high"
    if sev in ("medium", "borderline", "processing"):
        return "medium"
    if sev in ("low", "normal", "completed", "resolved", "active"):
        return "low"
    return "info"


def render_fallback_notice(notice: Optional[str]) -> None:
    if notice:
        st.warning(notice)


def render_clinical_disclaimer() -> None:
    st.markdown(
        """
        <div class="clinical-disclaimer">
            <strong>Clinical Decision Support Notice:</strong> This Healthcare Knowledge Intelligence Platform
            synthesizes extracted medical entities and quality signals for clinician review and hackathon demonstration.
            All outputs require verification by a qualified healthcare professional before clinical action.
        </div>
        """,
        unsafe_allow_html=True,
    )
