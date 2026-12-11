from collections import Counter
import pandas as pd
import plotly.express as px
import streamlit as st

from components.ui_components import (
    badge_html,
    render_clinical_disclaimer,
    render_fallback_notice,
    render_kpi_card,
    render_page_header,
    severity_variant,
)
from services.data_service import get_dashboard_overview, get_documents, get_patients


def render_dashboard() -> None:
    render_page_header(
        "Healthcare Knowledge Intelligence Dashboard",
        "Unified clinical overview of ingested medical records, extracted entities, risk alerts, and documentation quality.",
    )

    overview, notice = get_dashboard_overview()
    render_fallback_notice(notice)
    patients, p_notice = get_patients()
    render_fallback_notice(p_notice)
    documents, d_notice = get_documents()
    render_fallback_notice(d_notice)

    metrics = overview["summary_metrics"]

    c1, c2, c3, c4, c5, c6 = st.columns(6)
    with c1:
        render_kpi_card("Patients", str(metrics["total_patients"]), "Active cohort", "positive")
    with c2:
        render_kpi_card("Medical Docs", str(metrics["total_documents"]), "PDF & Outlook", "positive")
    with c3:
        render_kpi_card("Extracted Entities", str(metrics["total_entities_extracted"]), "MedGemma NER", "positive")
    with c4:
        render_kpi_card("Risk Alerts", str(metrics["active_risk_alerts"]), "3 High Priority", "critical")
    with c5:
        render_kpi_card("Doc Gaps", str(metrics["documentation_gaps"]), "Open in Data Doctor", "warning")
    with c6:
        render_kpi_card("Data Quality", f"{metrics['data_quality_score']}%", "Ontology verified", "positive")

    st.markdown("<div style='height: 1rem;'></div>", unsafe_allow_html=True)

    left_col, right_col = st.columns([1.35, 1])

    with left_col:
        st.subheader("Top Diagnoses Across Cohort")
        cond_counter = Counter(
            cond["name"] for p in patients for cond in p.get("conditions", [])
        )
        diag_df = pd.DataFrame(
            [{"Diagnosis": k, "Patients": v} for k, v in cond_counter.most_common(8)]
        )
        fig_diag = px.bar(
            diag_df,
            x="Patients",
            y="Diagnosis",
            orientation="h",
            color="Patients",
            color_continuous_scale=["#99F6E4", "#0F766E"],
            text="Patients",
        )
        fig_diag.update_layout(
            height=330,
            margin=dict(l=10, r=20, t=10, b=10),
            yaxis=dict(autorange="reversed"),
            coloraxis_showscale=False,
            plot_bgcolor="rgba(0,0,0,0)",
            paper_bgcolor="rgba(0,0,0,0)",
        )
        st.plotly_chart(fig_diag, use_container_width=True)

    with right_col:
        st.subheader("Extracted Medical Entities Breakdown")
        entity_counts = {
            "Conditions": sum(len(d.get("extracted_entities", {}).get("conditions", [])) for d in documents),
            "Medications": sum(len(d.get("extracted_entities", {}).get("medications", [])) for d in documents),
            "Lab Results": sum(len(d.get("extracted_entities", {}).get("labs", [])) for d in documents),
            "Symptoms": sum(len(d.get("extracted_entities", {}).get("symptoms", [])) for d in documents),
        }
        ent_df = pd.DataFrame(
            [{"Category": k, "Count": v} for k, v in entity_counts.items()]
        )
        fig_ent = px.pie(
            ent_df,
            names="Category",
            values="Count",
            hole=0.55,
            color_discrete_sequence=["#0F766E", "#0284C7", "#D97706", "#6366F1"],
        )
        fig_ent.update_layout(
            height=330,
            margin=dict(l=10, r=10, t=10, b=10),
            legend=dict(orientation="h", yanchor="bottom", y=-0.15, xanchor="center", x=0.5),
            paper_bgcolor="rgba(0,0,0,0)",
        )
        st.plotly_chart(fig_ent, use_container_width=True)

    alert_col, insight_col = st.columns([1.45, 1])

    with alert_col:
        st.subheader("Clinical Risk Alerts & Documentation Gaps")
        for alert in overview.get("risk_alerts", []):
            sev = alert["severity"]
            sev_class = sev.lower()
            st.markdown(
                f"""
                <div class="alert-row {sev_class}">
                    <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:0.25rem;">
                        <strong>{alert['title']}</strong>
                        {badge_html(sev, severity_variant(sev))}
                    </div>
                    <div style="font-size:0.84rem; color:#334155; margin-bottom:0.35rem;">
                        {alert['detail']}
                    </div>
                    <div style="font-size:0.78rem; color:#64748B;">
                        Patient: <strong>{alert['patient_name']} ({alert['patient_id']})</strong> &nbsp;|&nbsp;
                        Category: {alert['category']} &nbsp;|&nbsp; Source: <code>{alert['source_doc']}</code>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    with insight_col:
        st.subheader("Knowledge Intelligence Insights")
        for idx, insight in enumerate(overview.get("knowledge_insights", []), start=1):
            st.markdown(
                f"""
                <div class="surface-card">
                    {badge_html(f"Insight #{idx}", "teal")}
                    <p style="margin:0.45rem 0 0 0; font-size:0.88rem; color:#1E293B; line-height:1.45;">
                        {insight}
                    </p>
                </div>
                """,
                unsafe_allow_html=True,
            )

        st.subheader("Patient Risk Tier Summary")
        risk_counts = Counter(p["risk_level"] for p in patients)
        risk_df = pd.DataFrame(
            [{"Risk Tier": tier, "Patients": risk_counts.get(tier, 0)} for tier in ["High", "Medium", "Low"]]
        )
        fig_risk = px.bar(
            risk_df,
            x="Risk Tier",
            y="Patients",
            color="Risk Tier",
            color_discrete_map={"High": "#DC2626", "Medium": "#D97706", "Low": "#16A34A"},
            text="Patients",
        )
        fig_risk.update_layout(
            height=210,
            margin=dict(l=10, r=10, t=10, b=10),
            showlegend=False,
            plot_bgcolor="rgba(0,0,0,0)",
            paper_bgcolor="rgba(0,0,0,0)",
        )
        st.plotly_chart(fig_risk, use_container_width=True)

    render_clinical_disclaimer()
