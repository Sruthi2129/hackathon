import streamlit as st

from components.ui_components import (
    badge_html,
    render_clinical_disclaimer,
    render_fallback_notice,
    render_page_header,
)
from services.data_service import get_agents, get_patients, run_agent


def render_agent_forge() -> None:
    render_page_header(
        "Agent Forge - Healthcare AI Agents",
        "Interact with specialized clinical AI agents powered by MedGemma, NER extraction, and the Knowledge Graph.",
    )

    agents = get_agents()
    patients, _ = get_patients()

    if "selected_agent_id" not in st.session_state:
        st.session_state["selected_agent_id"] = agents[0]["agent_id"]
    if "agent_chats" not in st.session_state:
        st.session_state["agent_chats"] = {}

    cols = st.columns(len(agents))
    for idx, agent in enumerate(agents):
        is_selected = st.session_state["selected_agent_id"] == agent["agent_id"]
        with cols[idx]:
            with st.container(border=True):
                st.markdown(
                    f"**{agent['name']}**<br/>"
                    f"{badge_html(agent['status'], 'low')} {badge_html(agent['model'], 'info')}",
                    unsafe_allow_html=True,
                )
                st.caption(agent["description"])
                btn_label = "Selected" if is_selected else "Open Agent"
                if st.button(
                    btn_label,
                    key=f"select_agent_{agent['agent_id']}",
                    type="primary" if is_selected else "secondary",
                    use_container_width=True,
                ):
                    st.session_state["selected_agent_id"] = agent["agent_id"]
                    st.rerun()

    active_agent = next(a for a in agents if a["agent_id"] == st.session_state["selected_agent_id"])
    agent_id = active_agent["agent_id"]
    chat_history = st.session_state["agent_chats"].setdefault(agent_id, [])

    st.markdown("---")
    h1, h2 = st.columns([2, 1])
    with h1:
        st.subheader(f"Active Workspace: {active_agent['name']}")
        st.caption(f"Role: {active_agent['role']}  |  Engine: {active_agent['model']}")
    with h2:
        patient_map = {"Full Cohort (All Patients)": None}
        for p in patients:
            patient_map[f"{p['name']} ({p['patient_id']})"] = p["patient_id"]
        selected_scope_label = st.selectbox("Patient Context Scope", list(patient_map.keys()))
        scoped_patient_id = patient_map[selected_scope_label]

    st.markdown("**Suggested Agent Tasks:**")
    prompt_cols = st.columns(len(active_agent["sample_prompts"]))
    triggered_prompt = None
    for idx, sample in enumerate(active_agent["sample_prompts"]):
        with prompt_cols[idx]:
            if st.button(sample, key=f"sample_{agent_id}_{idx}", use_container_width=True):
                triggered_prompt = sample

    user_prompt = st.chat_input(f"Ask {active_agent['name']} a clinical question...")
    prompt_to_run = triggered_prompt or user_prompt

    if prompt_to_run:
        chat_history.append({"role": "user", "content": prompt_to_run})
        result, notice = run_agent(agent_id=agent_id, prompt=prompt_to_run, patient_id=scoped_patient_id)
        render_fallback_notice(notice)
        chat_history.append(
            {
                "role": "assistant",
                "content": result["response"],
                "sources": result.get("sources", []),
                "confidence": result.get("confidence", 0.94),
            }
        )

    if not chat_history:
        st.info(
            f"Select a suggested task above or type a prompt below to run **{active_agent['name']}**."
        )
    else:
        for msg in chat_history:
            with st.chat_message(msg["role"]):
                st.markdown(msg["content"])
                if msg["role"] == "assistant" and msg.get("sources"):
                    pills = "".join(f'<span class="citation-pill">{s}</span>' for s in msg["sources"])
                    conf = int(msg.get("confidence", 0.94) * 100)
                    st.markdown(
                        f"<div style='margin-top:0.4rem; font-size:0.78rem; color:#475569;'>"
                        f"<strong>Sources:</strong> {pills} &nbsp; {badge_html(f'Confidence {conf}%', 'teal')}</div>",
                        unsafe_allow_html=True,
                    )

        if st.button("Clear Conversation", key=f"clear_{agent_id}"):
            st.session_state["agent_chats"][agent_id] = []
            st.rerun()

    render_clinical_disclaimer()
