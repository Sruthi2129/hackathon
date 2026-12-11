import pandas as pd
import streamlit as st

from components.ui_components import (
    badge_html,
    render_clinical_disclaimer,
    render_fallback_notice,
    render_page_header,
    severity_variant,
)
from services.data_service import get_patients


def render_knowledge_explorer() -> None:
    render_page_header(
        "Clinical Knowledge Explorer",
        "Browse patients, diagnoses, symptoms, medications, lab results, and structured medical relationships.",
    )

    patients, notice = get_patients()
    render_fallback_notice(notice)

    f1, f2 = st.columns([2, 1])
    with f1:
        search_term = st.text_input(
            "Filter across patients, conditions, ICD-10 codes, medications, or labs",
            placeholder="e.g., Diabetes, Metformin, HbA1c, E11, Eleanor...",
        ).strip().lower()
    with f2:
        risk_filter = st.multiselect(
            "Risk Tier",
            ["High", "Medium", "Low"],
            default=["High", "Medium", "Low"],
        )

    filtered_patients = []
    for p in patients:
        if p["risk_level"] not in risk_filter:
            continue
        if search_term and search_term not in str(p).lower():
            continue
        filtered_patients.append(p)

    tab_patients, tab_conditions, tab_meds, tab_labs, tab_relations = st.tabs(
        [
            f"Patients ({len(filtered_patients)})",
            "Medical Conditions & Symptoms",
            "Medications",
            "Lab Results",
            "Patient Entity Relationships",
        ]
    )

    with tab_patients:
        if not filtered_patients:
            st.info("No patients match the current filters.")
        else:
            p_rows = [
                {
                    "Patient ID": p["patient_id"],
                    "Name": p["name"],
                    "Age": p["age"],
                    "Gender": p["gender"],
                    "Risk Level": p["risk_level"],
                    "Primary Physician": p["primary_physician"],
                    "Conditions": ", ".join(c["name"] for c in p["conditions"]),
                    "Medications": len(p["medications"]),
                    "Last Visit": p["last_visit"],
                }
                for p in filtered_patients
            ]
            st.dataframe(pd.DataFrame(p_rows), use_container_width=True, hide_index=True)

    with tab_conditions:
        cond_rows = []
        for p in filtered_patients:
            for c in p["conditions"]:
                cond_rows.append(
                    {
                        "Patient ID": p["patient_id"],
                        "Patient": p["name"],
                        "Condition": c["name"],
                        "ICD-10": c["icd10"],
                        "Status": c["status"],
                        "Diagnosed Date": c["diagnosed"],
                        "Associated Symptoms": ", ".join(p["symptoms"]),
                    }
                )
        st.dataframe(pd.DataFrame(cond_rows), use_container_width=True, hide_index=True)

    with tab_meds:
        med_rows = []
        for p in filtered_patients:
            for m in p["medications"]:
                med_rows.append(
                    {
                        "Patient ID": p["patient_id"],
                        "Patient": p["name"],
                        "Medication": m["name"],
                        "Dosage": m["dosage"],
                        "Frequency": m["frequency"],
                        "Status": m["status"],
                        "Patient Conditions": ", ".join(c["name"] for c in p["conditions"]),
                    }
                )
        st.dataframe(pd.DataFrame(med_rows), use_container_width=True, hide_index=True)

    with tab_labs:
        lab_status_filter = st.radio(
            "Lab Status Filter",
            ["All", "Abnormal", "Borderline", "Normal"],
            horizontal=True,
        )
        lab_rows = []
        for p in filtered_patients:
            for lab in p["lab_results"]:
                if lab_status_filter != "All" and lab["status"] != lab_status_filter:
                    continue
                lab_rows.append(
                    {
                        "Patient ID": p["patient_id"],
                        "Patient": p["name"],
                        "Lab Test": lab["test"],
                        "Value": f"{lab['value']} {lab['unit']}",
                        "Reference Range": lab["reference"],
                        "Status": lab["status"],
                        "Date": lab["date"],
                    }
                )
        st.dataframe(pd.DataFrame(lab_rows), use_container_width=True, hide_index=True)

    with tab_relations:
        if not filtered_patients:
            st.info("Select or broaden filters to inspect patient relationships.")
        else:
            p_map = {f"{p['name']} ({p['patient_id']})": p for p in filtered_patients}
            chosen_label = st.selectbox("Inspect Patient Clinical Profile & Relationships", list(p_map.keys()))
            p = p_map[chosen_label]

            st.markdown(
                f"""
                <div class="surface-card">
                    <div style="display:flex; justify-content:space-between; align-items:center;">
                        <div>
                            <strong style="font-size:1.1rem;">{p['name']} ({p['patient_id']})</strong><br/>
                            <span style="font-size:0.85rem; color:#475569;">
                                {p['age']} y/o {p['gender']} &nbsp;|&nbsp; Physician: {p['primary_physician']} &nbsp;|&nbsp; Last Visit: {p['last_visit']}
                            </span>
                        </div>
                        <div>{badge_html(f"{p['risk_level']} Risk", severity_variant(p['risk_level']))}</div>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

            r1, r2, r3 = st.columns(3)
            with r1:
                st.markdown("**Diagnosed Conditions**")
                for c in p["conditions"]:
                    st.markdown(
                        f"- **{c['name']}** `{c['icd10']}` ({c['status']}, since {c['diagnosed']})"
                    )
                st.markdown("**Reported Symptoms**")
                st.markdown(
                    " ".join(badge_html(s, "medium") for s in p["symptoms"]),
                    unsafe_allow_html=True,
                )
            with r2:
                st.markdown("**Prescribed Medications**")
                for m in p["medications"]:
                    st.markdown(f"- **{m['name']}** — {m['dosage']}, {m['frequency']}")
            with r3:
                st.markdown("**Clinical Lab Observations**")
                for lab in p["lab_results"]:
                    badge = badge_html(lab["status"], severity_variant(lab["status"]))
                    st.markdown(
                        f"- **{lab['test']}**: {lab['value']} {lab['unit']} (Ref: {lab['reference']}) {badge}",
                        unsafe_allow_html=True,
                    )

    render_clinical_disclaimer()
