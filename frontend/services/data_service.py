import json
from datetime import datetime
from typing import Any, Dict, List, Optional, Tuple
import streamlit as st

from services.api_client import ApiClient, ApiClientError
from services.config import MEMBER2_API_URL, MEMBER3_API_URL, MOCK_DATA_DIR


def _load_json(filename: str) -> Any:
    with open(MOCK_DATA_DIR / filename, "r", encoding="utf-8") as fh:
        return json.load(fh)


def _get_mode() -> bool:
    return bool(st.session_state.get("use_mock_data", True))


def _member2_client() -> ApiClient:
    url = st.session_state.get("member2_api_url", MEMBER2_API_URL)
    return ApiClient(url)


def _member3_client() -> ApiClient:
    url = st.session_state.get("member3_api_url", MEMBER3_API_URL)
    return ApiClient(url)


def init_session_store() -> None:
    if "patients_store" not in st.session_state:
        st.session_state["patients_store"] = _load_json("patients.json")
    if "documents_store" not in st.session_state:
        st.session_state["documents_store"] = _load_json("documents.json")
    if "entities_store" not in st.session_state:
        st.session_state["entities_store"] = _load_json("entities.json")
    if "data_quality_store" not in st.session_state:
        st.session_state["data_quality_store"] = _load_json("data_quality.json")
    if "knowledge_graph_store" not in st.session_state:
        st.session_state["knowledge_graph_store"] = _load_json("knowledge_graph.json")
    if "agents_store" not in st.session_state:
        st.session_state["agents_store"] = _load_json("agents.json")


def get_patients() -> Tuple[List[Dict[str, Any]], Optional[str]]:
    init_session_store()
    if not _get_mode():
        try:
            data = _member3_client().get("/api/knowledge/patients")
            return data, None
        except ApiClientError as exc:
            return st.session_state["patients_store"], f"Live API unavailable, showing cached mock data ({exc})"
    return st.session_state["patients_store"], None


def get_documents() -> Tuple[List[Dict[str, Any]], Optional[str]]:
    init_session_store()
    if not _get_mode():
        try:
            data = _member3_client().get("/api/documents")
            return data, None
        except ApiClientError as exc:
            return st.session_state["documents_store"], f"Live API unavailable, showing cached mock data ({exc})"
    return st.session_state["documents_store"], None


def get_dashboard_overview() -> Tuple[Dict[str, Any], Optional[str]]:
    init_session_store()
    entities_data = st.session_state["entities_store"]
    patients = st.session_state["patients_store"]
    documents = st.session_state["documents_store"]
    issues = st.session_state["data_quality_store"]

    open_issues = [i for i in issues if i.get("status") == "Open"]
    resolved_issues = [i for i in issues if i.get("status") == "Resolved"]
    quality_score = min(100, 84 + len(resolved_issues) * 3)

    summary = {
        "total_patients": len(patients),
        "total_documents": len(documents),
        "total_entities_extracted": sum(d.get("entities_extracted", 0) for d in documents),
        "active_risk_alerts": len(entities_data.get("risk_alerts", [])),
        "documentation_gaps": len(open_issues),
        "data_quality_score": quality_score,
    }
    return {
        "summary_metrics": summary,
        "risk_alerts": entities_data.get("risk_alerts", []),
        "knowledge_insights": entities_data.get("knowledge_insights", []),
    }, None


def ingest_uploaded_document(
    filename: str,
    file_bytes: bytes,
    patient_id: str,
    patient_name: str,
    document_type: str,
) -> Tuple[Dict[str, Any], Optional[str]]:
    init_session_store()
    if not _get_mode():
        try:
            result = _member3_client().post(
                "/api/documents/ingest",
                payload={"patient_id": patient_id, "document_type": document_type},
                files={"file": (filename, file_bytes, "application/pdf")},
            )
            st.session_state["documents_store"].insert(0, result)
            return result, None
        except ApiClientError as exc:
            fallback_note = f"Live ingestion unavailable, processed locally with mock extractor ({exc})"
    else:
        fallback_note = None

    next_num = 201 + len(st.session_state["documents_store"])
    doc_id = f"DOC-{next_num}"
    approx_pages = max(1, min(12, len(file_bytes) // 35000 + 2))
    new_doc = {
        "document_id": doc_id,
        "filename": filename,
        "patient_id": patient_id,
        "patient_name": patient_name,
        "document_type": document_type,
        "source": "PDF Upload",
        "uploaded_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "pages": approx_pages,
        "status": "Completed",
        "pipeline_stage": "Indexed in Knowledge Graph",
        "entities_extracted": 14,
        "confidence_score": 0.94,
        "summary": (
            f"Automated MedGemma extraction completed for {filename} ({document_type}) "
            f"linked to {patient_name} ({patient_id}). Key diagnoses, medications, and labs indexed."
        ),
        "extracted_entities": {
            "conditions": ["Type 2 Diabetes Mellitus (E11.9)", "Essential Hypertension (I10)"],
            "symptoms": ["Fatigue", "Intermittent dizziness"],
            "medications": ["Metformin 1000 mg BID", "Lisinopril 20 mg QD"],
            "labs": ["Fasting Glucose: 162 mg/dL", "HbA1c: 7.9%", "BP: 136/84 mmHg"],
        },
    }
    st.session_state["documents_store"].insert(0, new_doc)
    return new_doc, fallback_note


def get_data_quality_issues() -> Tuple[List[Dict[str, Any]], Optional[str]]:
    init_session_store()
    if not _get_mode():
        try:
            data = _member3_client().get("/api/data-doctor/issues")
            return data, None
        except ApiClientError as exc:
            return st.session_state["data_quality_store"], f"Live API unavailable, showing mock issues ({exc})"
    return st.session_state["data_quality_store"], None


def update_issue_status(issue_id: str, new_status: str) -> None:
    init_session_store()
    for issue in st.session_state["data_quality_store"]:
        if issue["issue_id"] == issue_id:
            issue["status"] = new_status
            break


def get_knowledge_graph() -> Tuple[Dict[str, Any], Optional[str]]:
    init_session_store()
    if not _get_mode():
        try:
            data = _member3_client().get("/api/knowledge/graph")
            return data, None
        except ApiClientError as exc:
            return st.session_state["knowledge_graph_store"], f"Live API unavailable, showing mock graph ({exc})"
    return st.session_state["knowledge_graph_store"], None


def search_datavision(query: str) -> Tuple[Dict[str, Any], Optional[str]]:
    init_session_store()
    if not _get_mode():
        try:
            data = _member3_client().post("/api/datavision/search", payload={"query": query})
            return data, None
        except ApiClientError as exc:
            fallback_note = f"Live DataVision API unavailable, answering from local mock index ({exc})"
    else:
        fallback_note = None

    q = query.strip().lower()
    patients = st.session_state["patients_store"]
    matches: List[Dict[str, Any]] = []
    citations: List[str] = []

    if "abnormal" in q and "glucose" in q:
        for p in patients:
            for lab in p["lab_results"]:
                if "glucose" in lab["test"].lower() and lab["status"] in ("Abnormal", "Borderline"):
                    matches.append({
                        "Patient ID": p["patient_id"],
                        "Patient": p["name"],
                        "Lab Test": lab["test"],
                        "Value": f"{lab['value']} {lab['unit']}",
                        "Reference": lab["reference"],
                        "Status": lab["status"],
                        "Conditions": ", ".join(c["name"] for c in p["conditions"]),
                    })
                    citations.extend(p["document_ids"])
        answer = (
            f"Found {len(matches)} patients with abnormal fasting glucose (>99 mg/dL). "
            "Highest elevation is Eleanor Vance (184 mg/dL, HbA1c 8.6%), followed by Marcus Holloway (156 mg/dL) "
            "and Robert Chen (142 mg/dL)."
        )
    elif "diabetes" in q and ("medication" in q or "drug" in q or "prescribed" in q):
        med_rows = []
        for p in patients:
            if any("diabetes" in c["name"].lower() for c in p["conditions"]):
                for m in p["medications"]:
                    med_rows.append({
                        "Patient ID": p["patient_id"],
                        "Patient": p["name"],
                        "Medication": m["name"],
                        "Dosage": m["dosage"],
                        "Frequency": m["frequency"],
                    })
                citations.extend(p["document_ids"])
        matches = med_rows
        answer = (
            "Medications associated with Type 2 Diabetes patients in the knowledge base include "
            "Metformin, Empagliflozin, and Insulin Glargine, alongside cardiometabolic co-therapies "
            "(Lisinopril, Losartan, Atorvastatin)."
        )
    elif "diabetes" in q or "diabetic" in q:
        for p in patients:
            matched_conds = [c for c in p["conditions"] if "diabet" in c["name"].lower()]
            if matched_conds:
                hba1c = next((f"{l['value']}%" for l in p["lab_results"] if l["test"] == "HbA1c"), "N/A")
                glucose = next((f"{l['value']} mg/dL" for l in p["lab_results"] if "Glucose" in l["test"]), "N/A")
                matches.append({
                    "Patient ID": p["patient_id"],
                    "Patient": p["name"],
                    "Diagnosis": ", ".join(f"{c['name']} ({c['icd10']})" for c in matched_conds),
                    "HbA1c": hba1c,
                    "Fasting Glucose": glucose,
                    "Risk Level": p["risk_level"],
                })
                citations.extend(p["document_ids"])
        answer = (
            f"Identified {len(matches)} patients diagnosed with diabetes or prediabetes across indexed clinical records. "
            "Three patients have active Type 2 Diabetes Mellitus (Eleanor Vance, Marcus Holloway, Robert Chen), and "
            "one patient has Prediabetes (David Kim)."
        )
    elif "medication" in q or "drug" in q:
        for p in patients:
            cond_text = " ".join(c["name"].lower() for c in p["conditions"])
            med_text = " ".join(m["name"].lower() for m in p["medications"])
            tokens = [t for t in q.split() if len(t) > 3 and t not in ("which", "what", "with", "associated", "medications", "medication", "condition", "patients")]
            if not tokens or any(t in cond_text or t in med_text for t in tokens):
                for m in p["medications"]:
                    matches.append({
                        "Patient ID": p["patient_id"],
                        "Patient": p["name"],
                        "Medication": m["name"],
                        "Dosage": m["dosage"],
                        "Associated Conditions": ", ".join(c["name"] for c in p["conditions"]),
                    })
                citations.extend(p["document_ids"])
        answer = f"Matched {len(matches)} active medication-to-condition associations from extracted clinical records."
    else:
        tokens = [t for t in q.split() if len(t) > 2]
        for p in patients:
            blob = json.dumps(p).lower()
            if not tokens or any(t in blob for t in tokens):
                matches.append({
                    "Patient ID": p["patient_id"],
                    "Patient": p["name"],
                    "Age/Gender": f"{p['age']} / {p['gender']}",
                    "Conditions": ", ".join(c["name"] for c in p["conditions"]),
                    "Medications": ", ".join(m["name"] for m in p["medications"]),
                    "Risk Level": p["risk_level"],
                })
                citations.extend(p["document_ids"])
        answer = (
            f"Semantic search matched {len(matches)} patient record(s) relevant to '{query}' "
            "across extracted conditions, symptoms, medications, and laboratory panels."
        )

    unique_citations = sorted(set(citations))
    return {
        "query": query,
        "answer": answer,
        "confidence": 0.94 if matches else 0.62,
        "matches": matches,
        "citations": unique_citations,
    }, fallback_note


def get_agents() -> List[Dict[str, Any]]:
    init_session_store()
    return st.session_state["agents_store"]


def run_agent(agent_id: str, prompt: str, patient_id: Optional[str] = None) -> Tuple[Dict[str, Any], Optional[str]]:
    init_session_store()
    if not _get_mode():
        try:
            data = _member2_client().post(
                "/api/agents/run",
                payload={"agent_id": agent_id, "prompt": prompt, "patient_id": patient_id},
            )
            return data, None
        except ApiClientError as exc:
            fallback_note = f"Live Member 2 Agent API unavailable, using local mock reasoning ({exc})"
    else:
        fallback_note = None

    patients = st.session_state["patients_store"]
    issues = st.session_state["data_quality_store"]
    target_patient = next((p for p in patients if p["patient_id"] == patient_id), None)

    if agent_id == "clinical-triage":
        high_risk = [p for p in patients if p["risk_level"] == "High"]
        bullet_lines = []
        for p in high_risk:
            cond_str = ", ".join(c["name"] for c in p["conditions"])
            abnormal_labs = ", ".join(
                f"{lab['test']} {lab['value']} {lab['unit']}"
                for lab in p["lab_results"]
                if lab["status"] == "Abnormal"
            )
            bullet_lines.append(
                f"- **{p['name']} ({p['patient_id']})**: {cond_str} | Key abnormal labs: {abnormal_labs}"
            )
        bullets = "\n".join(bullet_lines)
        response_text = (
            f"**Clinical Risk & Triage Assessment**\n\n"
            f"Evaluated {len(patients)} active patients against ontology risk rules. "
            f"**{len(high_risk)} high-risk patients** require prioritized clinical review:\n\n{bullets}\n\n"
            "**Recommended Immediate Actions:**\n"
            "1. Repeat Basic Metabolic Panel within 7 days for Robert Chen (Potassium 5.3 mEq/L, eGFR 36).\n"
            "2. Reconcile Metformin dosage and intensify glycemic follow-up for Eleanor Vance (HbA1c 8.6%).\n"
            "3. Evaluate lipid-lowering intensification for Marcus Holloway (LDL 148 mg/dL in CAD)."
        )
        sources = ["DOC-201", "DOC-202", "DOC-205"]
    elif agent_id == "data-quality-auditor":
        open_issues = [i for i in issues if i["status"] == "Open"]
        bullets = "\n".join(
            f"- **[{i['severity']}] {i['patient_name']} - {i['field']}** ({i['issue_type']}): {i['suggested_correction']}"
            for i in open_issues
        )
        response_text = (
            f"**Data Doctor Audit Report**\n\n"
            f"Detected **{len(open_issues)} open data quality issues** across indexed records:\n\n{bullets}"
        )
        sources = ["DOC-201", "DOC-204", "DOC-205", "DOC-207"]
    elif agent_id == "med-safety":
        med_lines = []
        for p in patients:
            if target_patient and p["patient_id"] != target_patient["patient_id"]:
                continue
            meds = ", ".join(f"{m['name']} ({m['dosage']})" for m in p["medications"])
            icds = ", ".join(f"{c['icd10']}" for c in p["conditions"])
            med_lines.append(f"- **{p['name']}** [{icds}]: {meds}")
        response_text = (
            "**Medication & ICD-10 Verification Summary**\n\n"
            + "\n".join(med_lines)
            + "\n\n**Safety & Guideline Notes:**\n"
            "- Monitor serum potassium & eGFR for Losartan in CKD Stage 3b (PT-1004).\n"
            "- High-intensity statin or ezetimibe add-on recommended for LDL 148 mg/dL in CAD (PT-1002)."
        )
        sources = ["DOC-201", "DOC-202", "DOC-205"]
    else:
        p = target_patient or patients[0]
        conds = ", ".join(f"{c['name']} ({c['icd10']})" for c in p["conditions"])
        meds = ", ".join(f"{m['name']} {m['dosage']} {m['frequency']}" for m in p["medications"])
        labs = ", ".join(f"{l['test']}: {l['value']} {l['unit']} ({l['status']})" for l in p["lab_results"])
        response_text = (
            f"**Patient 360 Clinical Synthesis - {p['name']} ({p['patient_id']})**\n\n"
            f"- **Demographics:** {p['age']} y/o {p['gender']} | Risk Tier: **{p['risk_level']}** | Physician: {p['primary_physician']}\n"
            f"- **Active Conditions:** {conds}\n"
            f"- **Current Medications:** {meds}\n"
            f"- **Recent Labs:** {labs}\n"
            f"- **Reported Symptoms:** {', '.join(p['symptoms'])}"
        )
        sources = p["document_ids"]

    return {
        "agent_id": agent_id,
        "prompt": prompt,
        "response": response_text,
        "sources": sources,
        "confidence": 0.95,
    }, fallback_note
