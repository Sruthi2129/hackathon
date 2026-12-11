import pandas as pd
import streamlit as st

from components.ui_components import (
    badge_html,
    render_clinical_disclaimer,
    render_fallback_notice,
    render_page_header,
)
from services.data_service import search_datavision


PRESET_QUERIES = [
    "Which patients have diabetes?",
    "Which patients have abnormal glucose levels?",
    "Which medications are associated with diabetes?",
    "Which patients have chronic kidney disease or hypertension?",
]


def render_datavision() -> None:
    render_page_header(
        "DataVision - Semantic Clinical Search",
        "Ask natural-language questions across patient records, extracted diagnoses, labs, and medications.",
    )

    if "datavision_history" not in st.session_state:
        st.session_state["datavision_history"] = []
    if "datavision_query_input" not in st.session_state:
        st.session_state["datavision_query_input"] = PRESET_QUERIES[0]

    st.markdown("**Quick Clinical Queries:**")
    q_cols = st.columns(len(PRESET_QUERIES))
    for idx, preset in enumerate(PRESET_QUERIES):
        with q_cols[idx]:
            if st.button(preset, key=f"preset_q_{idx}", use_container_width=True):
                st.session_state["datavision_query_input"] = preset

    with st.form("datavision_search_form", clear_on_submit=False):
        s_col, b_col = st.columns([4, 1])
        with s_col:
            query = st.text_input(
                "Ask a clinical knowledge question",
                value=st.session_state["datavision_query_input"],
                placeholder="e.g., Which patients have abnormal glucose levels?",
                label_visibility="collapsed",
            )
        with b_col:
            submitted = st.form_submit_button("Search Knowledge", type="primary", use_container_width=True)

    active_query = query.strip() if submitted else st.session_state["datavision_query_input"]

    if active_query:
        result, notice = search_datavision(active_query)
        render_fallback_notice(notice)

        if submitted and active_query not in st.session_state["datavision_history"]:
            st.session_state["datavision_history"].insert(0, active_query)
            st.session_state["datavision_history"] = st.session_state["datavision_history"][:6]

        conf_pct = int(result.get("confidence", 0.9) * 100)
        citation_html = "".join(
            f'<span class="citation-pill">{doc_id}</span>' for doc_id in result.get("citations", [])
        ) or '<span class="citation-pill">No source doc</span>'

        st.markdown(
            f"""
            <div class="surface-card">
                <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:0.5rem;">
                    <strong>Grounded Semantic Answer</strong>
                    {badge_html(f"Grounding Confidence: {conf_pct}%", "teal")}
                </div>
                <p style="font-size:0.95rem; color:#0F172A; line-height:1.55; margin-bottom:0.75rem;">
                    {result['answer']}
                </p>
                <div style="font-size:0.8rem; color:#475569;">
                    <strong>Evidence Citations:</strong> {citation_html}
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        matches = result.get("matches", [])
        st.subheader(f"Matched Clinical Records ({len(matches)})")
        if matches:
            st.dataframe(pd.DataFrame(matches), use_container_width=True, hide_index=True)
        else:
            st.info("No matching records found. Try broadening your clinical query or using one of the preset queries above.")

    if st.session_state["datavision_history"]:
        with st.expander("Recent Search History"):
            for past_q in st.session_state["datavision_history"]:
                st.markdown(f"- {past_q}")

    render_clinical_disclaimer()
