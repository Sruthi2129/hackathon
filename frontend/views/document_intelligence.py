import time
import pandas as pd
import streamlit as st

from components.ui_components import (
    badge_html,
    render_clinical_disclaimer,
    render_fallback_notice,
    render_kpi_card,
    render_page_header,
    severity_variant,
)
from services.data_service import get_documents, get_patients, ingest_uploaded_document


def render_document_intelligence() -> None:
    render_page_header(
        "Document Intelligence & Ingestion",
        "Upload single or multiple medical PDFs, monitor NER extraction stages, and inspect structured clinical outputs.",
    )

    patients, _ = get_patients()
    documents, notice = get_documents()
    render_fallback_notice(notice)

    completed = sum(1 for d in documents if d["status"] == "Completed")
    processing = sum(1 for d in documents if d["status"] != "Completed")
    total_entities = sum(d.get("entities_extracted", 0) for d in documents)

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        render_kpi_card("Total Documents", str(len(documents)), "PDF & Outlook records", "positive")
    with c2:
        render_kpi_card("Completed", str(completed), "Indexed in Knowledge Graph", "positive")
    with c3:
        render_kpi_card("In Progress", str(processing), "Active pipeline jobs", "warning")
    with c4:
        render_kpi_card("Entities Extracted", str(total_entities), "Avg confidence 94.7%", "positive")

    st.markdown("<div style='height: 0.75rem;'></div>", unsafe_allow_html=True)

    with st.container(border=True):
        st.subheader("Upload Medical PDF Documents")
        u_col1, u_col2 = st.columns([1.4, 1])
        with u_col1:
            uploaded_files = st.file_uploader(
                "Drop one or more medical PDFs (progress notes, lab reports, discharge summaries)",
                type=["pdf"],
                accept_multiple_files=True,
                help="Supports batch upload. In Mock Mode, files are parsed locally into structured demo entities.",
            )
        with u_col2:
            patient_options = {f"{p['name']} ({p['patient_id']})": p for p in patients}
            selected_patient_label = st.selectbox("Assign to Patient", list(patient_options.keys()))
            doc_type = st.selectbox(
                "Document Category",
                [
                    "Clinical Progress Note",
                    "Laboratory Report",
                    "Discharge Summary",
                    "Cardiology Consultation",
                    "Endocrinology Progress Note",
                    "Radiology / Diagnostic Report",
                ],
            )
            process_btn = st.button(
                "Process & Extract Entities",
                type="primary",
                use_container_width=True,
                disabled=not uploaded_files,
            )

        if process_btn and uploaded_files:
            selected_patient = patient_options[selected_patient_label]
            progress_bar = st.progress(0, text="Initializing document ingestion pipeline...")
            stages = [
                "Uploading & validating PDF...",
                "Extracting clinical text & tables (Member 3)...",
                "Running MedGemma NER & ICD-10 mapping (Member 2)...",
                "Indexing entities into Knowledge Graph...",
            ]
            for idx, uploaded_file in enumerate(uploaded_files):
                for s_idx, stage_text in enumerate(stages):
                    pct = int(((idx + (s_idx + 1) / len(stages)) / len(uploaded_files)) * 100)
                    progress_bar.progress(min(pct, 100), text=f"{uploaded_file.name}: {stage_text}")
                    time.sleep(0.15)
                new_doc, ingest_notice = ingest_uploaded_document(
                    filename=uploaded_file.name,
                    file_bytes=uploaded_file.getvalue(),
                    patient_id=selected_patient["patient_id"],
                    patient_name=selected_patient["name"],
                    document_type=doc_type,
                )
                render_fallback_notice(ingest_notice)
            progress_bar.empty()
            st.success(f"Successfully processed {len(uploaded_files)} document(s) and updated Knowledge Intelligence store.")
            st.rerun()

    st.subheader("Uploaded Documents & Processing Status")
    doc_rows = [
        {
            "Doc ID": d["document_id"],
            "Filename": d["filename"],
            "Patient": f"{d['patient_name']} ({d['patient_id']})",
            "Type": d["document_type"],
            "Source": d["source"],
            "Pages": d["pages"],
            "Status": d["status"],
            "Pipeline Stage": d["pipeline_stage"],
            "Entities": d["entities_extracted"],
            "Confidence": f"{int(d['confidence_score'] * 100)}%",
            "Uploaded": d["uploaded_at"],
        }
        for d in documents
    ]
    st.dataframe(pd.DataFrame(doc_rows), use_container_width=True, hide_index=True)

    st.subheader("Inspect Extracted Clinical Information")
    doc_labels = [f"{d['document_id']} - {d['filename']} ({d['patient_name']})" for d in documents]
    selected_idx = st.selectbox("Select a document to inspect extracted entities", range(len(documents)), format_func=lambda i: doc_labels[i])
    selected_doc = documents[selected_idx]

    st.markdown(
        f"""
        <div class="surface-card">
            <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:0.5rem;">
                <div>
                    <strong style="font-size:1.05rem;">{selected_doc['filename']}</strong><br/>
                    <span style="font-size:0.84rem; color:#475569;">
                        Patient: <strong>{selected_doc['patient_name']} ({selected_doc['patient_id']})</strong> &nbsp;|&nbsp;
                        {selected_doc['document_type']} &nbsp;|&nbsp; {selected_doc['pages']} pages
                    </span>
                </div>
                <div>
                    {badge_html(selected_doc['status'], severity_variant(selected_doc['status']))}
                    {badge_html(selected_doc['pipeline_stage'], "info")}
                    {badge_html(f"Confidence {int(selected_doc['confidence_score'] * 100)}%", "teal")}
                </div>
            </div>
            <p style="margin-top:0.85rem; margin-bottom:0; color:#1E293B; font-size:0.9rem;">
                <strong>Extracted Clinical Summary:</strong> {selected_doc['summary']}
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    ext = selected_doc.get("extracted_entities", {})
    e1, e2, e3, e4 = st.columns(4)
    with e1:
        st.markdown("**Diagnoses & ICD-10**")
        st.markdown(" ".join(badge_html(item, "high") for item in ext.get("conditions", [])) or "_None_", unsafe_allow_html=True)
    with e2:
        st.markdown("**Symptoms**")
        st.markdown(" ".join(badge_html(item, "medium") for item in ext.get("symptoms", [])) or "_None_", unsafe_allow_html=True)
    with e3:
        st.markdown("**Medications**")
        st.markdown(" ".join(badge_html(item, "teal") for item in ext.get("medications", [])) or "_None_", unsafe_allow_html=True)
    with e4:
        st.markdown("**Lab Observations**")
        st.markdown(" ".join(badge_html(item, "info") for item in ext.get("labs", [])) or "_None_", unsafe_allow_html=True)

    render_clinical_disclaimer()
