from pathlib import Path
import streamlit as st

from services.config import DEFAULT_USE_MOCK_DATA, MEMBER2_API_URL, MEMBER3_API_URL
from services.data_service import init_session_store
from views.agent_forge import render_agent_forge
from views.dashboard import render_dashboard
from views.data_doctor import render_data_doctor
from views.datavision import render_datavision
from views.document_intelligence import render_document_intelligence
from views.knowledge_explorer import render_knowledge_explorer
from views.knowledge_graph import render_knowledge_graph


st.set_page_config(
    page_title="Healthcare Knowledge Intelligence",
    page_icon="H",
    layout="wide",
    initial_sidebar_state="expanded",
)


def _load_css() -> None:
    css_path = Path(__file__).resolve().parent / "assets" / "styles.css"
    if css_path.exists():
        st.markdown(f"<style>{css_path.read_text(encoding='utf-8')}</style>", unsafe_allow_html=True)


def _init_settings() -> None:
    if "use_mock_data" not in st.session_state:
        st.session_state["use_mock_data"] = DEFAULT_USE_MOCK_DATA
    if "member2_api_url" not in st.session_state:
        st.session_state["member2_api_url"] = MEMBER2_API_URL
    if "member3_api_url" not in st.session_state:
        st.session_state["member3_api_url"] = MEMBER3_API_URL


NAV_ITEMS = {
    "Dashboard": render_dashboard,
    "Document Intelligence": render_document_intelligence,
    "Knowledge Explorer": render_knowledge_explorer,
    "Data Doctor": render_data_doctor,
    "DataVision": render_datavision,
    "Knowledge Graph": render_knowledge_graph,
    "Agent Forge": render_agent_forge,
}


def main() -> None:
    _load_css()
    _init_settings()
    init_session_store()

    with st.sidebar:
        st.markdown(
            """
            <div class="sidebar-brand">
                <div class="sidebar-brand-title">MedIntel Knowledge OS</div>
                <div class="sidebar-brand-sub">Healthcare Knowledge Intelligence</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        selected_page = st.radio(
            "Navigation",
            list(NAV_ITEMS.keys()),
            index=0,
        )

        st.markdown("---")
        mode_label = "Mock JSON Mode" if st.session_state["use_mock_data"] else "Live Backend APIs"
        st.caption(f"Data Source: {mode_label}")

        with st.expander("Backend Integration Settings", expanded=False):
            st.session_state["use_mock_data"] = st.toggle(
                "Use Mock JSON Data",
                value=st.session_state["use_mock_data"],
                help="Disable to connect to live Member 2 (Medical AI) & Member 3 (Knowledge/Ingestion) APIs.",
            )
            st.session_state["member2_api_url"] = st.text_input(
                "Member 2 API (MedGemma/NER)",
                value=st.session_state["member2_api_url"],
            )
            st.session_state["member3_api_url"] = st.text_input(
                "Member 3 API (KG/Data Doctor)",
                value=st.session_state["member3_api_url"],
            )

    NAV_ITEMS[selected_page]()


if __name__ == "__main__":
    main()
