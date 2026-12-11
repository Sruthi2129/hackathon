import streamlit as st

from components.ui_components import (
    badge_html,
    render_clinical_disclaimer,
    render_fallback_notice,
    render_kpi_card,
    render_page_header,
    severity_variant,
)
from services.data_service import get_data_quality_issues, update_issue_status


def render_data_doctor() -> None:
    render_page_header(
        "Data Doctor - Clinical Data Quality Auditor",
        "Detect missing medical information, record contradictions, duplicates, and ontology issues with suggested fixes.",
    )

    issues, notice = get_data_quality_issues()
    render_fallback_notice(notice)

    open_issues = [i for i in issues if i["status"] == "Open"]
    resolved_issues = [i for i in issues if i["status"] == "Resolved"]
    high_open = [i for i in open_issues if i["severity"] == "High"]
    contradictions = [i for i in open_issues if i["issue_type"] == "Contradiction"]
    quality_score = min(100, 84 + len(resolved_issues) * 3)

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        render_kpi_card("Quality Score", f"{quality_score}%", f"+{len(resolved_issues) * 3}% from fixes", "positive")
    with c2:
        render_kpi_card("Open Issues", str(len(open_issues)), f"{len(high_open)} High Severity", "critical" if high_open else "positive")
    with c3:
        render_kpi_card("Contradictions", str(len(contradictions)), "Cross-document conflicts", "warning")
    with c4:
        render_kpi_card("Resolved", str(len(resolved_issues)), "Verified corrections", "positive")

    st.markdown("<div style='height: 0.75rem;'></div>", unsafe_allow_html=True)

    f1, f2, f3 = st.columns(3)
    with f1:
        issue_types = sorted({i["issue_type"] for i in issues})
        selected_types = st.multiselect("Issue Category", issue_types, default=issue_types)
    with f2:
        selected_severities = st.multiselect("Severity", ["High", "Medium", "Low"], default=["High", "Medium", "Low"])
    with f3:
        status_filter = st.radio("Status", ["All", "Open", "Resolved", "Dismissed"], horizontal=True)

    filtered = [
        i
        for i in issues
        if i["issue_type"] in selected_types
        and i["severity"] in selected_severities
        and (status_filter == "All" or i["status"] == status_filter)
    ]

    if not filtered:
        st.success("No data quality issues match the selected filters.")
    else:
        for issue in filtered:
            sev_variant = severity_variant(issue["severity"])
            status_variant = severity_variant(issue["status"])
            with st.container(border=True):
                h_left, h_right = st.columns([3, 1])
                with h_left:
                    st.markdown(
                        f"**{issue['issue_id']} - {issue['field']}** &nbsp; "
                        f"{badge_html(issue['issue_type'], 'info')} "
                        f"{badge_html(issue['severity'], sev_variant)} "
                        f"{badge_html(issue['status'], status_variant)}",
                        unsafe_allow_html=True,
                    )
                    st.caption(f"Patient: {issue['patient_name']} ({issue['patient_id']})")
                with h_right:
                    if issue["status"] == "Open":
                        b1, b2 = st.columns(2)
                        with b1:
                            if st.button("Apply Fix", key=f"fix_{issue['issue_id']}", type="primary", use_container_width=True):
                                update_issue_status(issue["issue_id"], "Resolved")
                                st.rerun()
                        with b2:
                            if st.button("Dismiss", key=f"dismiss_{issue['issue_id']}", use_container_width=True):
                                update_issue_status(issue["issue_id"], "Dismissed")
                                st.rerun()
                    else:
                        if st.button("Reopen", key=f"reopen_{issue['issue_id']}", use_container_width=True):
                            update_issue_status(issue["issue_id"], "Open")
                            st.rerun()

                st.write(issue["description"])
                e_col1, e_col2 = st.columns(2)
                with e_col1:
                    st.info(f"**Source Evidence A:** {issue['source_a']}")
                with e_col2:
                    st.warning(f"**Source Evidence B:** {issue['source_b']}")
                st.success(f"**Suggested Correction:** {issue['suggested_correction']}")

    render_clinical_disclaimer()
