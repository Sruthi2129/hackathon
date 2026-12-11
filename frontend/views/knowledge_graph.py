import networkx as nx
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
import streamlit.components.v1 as components

from components.ui_components import (
    badge_html,
    render_clinical_disclaimer,
    render_fallback_notice,
    render_page_header,
)
from services.data_service import get_knowledge_graph

try:
    from pyvis.network import Network
    PYVIS_AVAILABLE = True
except ImportError:
    PYVIS_AVAILABLE = False


NODE_COLORS = {
    "Patient": "#0F766E",
    "Disease": "#DC2626",
    "Symptom": "#D97706",
    "Medication": "#0284C7",
    "Observation": "#7C3AED",
}


def _build_pyvis_html(nodes: list, edges: list) -> str:
    net = Network(height="560px", width="100%", bgcolor="#FFFFFF", font_color="#0F172A", directed=True)
    net.barnes_hut(gravity=-4200, central_gravity=0.25, spring_length=140, spring_strength=0.04)

    for node in nodes:
        node_type = node["type"]
        net.add_node(
            node["id"],
            label=node["label"],
            title=f"{node['label']} ({node_type}) - {node.get('meta', '')}",
            color=NODE_COLORS.get(node_type, "#64748B"),
            size=24 if node_type == "Patient" else 18,
            shape="dot",
        )

    for edge in edges:
        net.add_edge(
            edge["source"],
            edge["target"],
            label=edge["relation"],
            color="#94A3B8",
            font={"size": 9, "color": "#475569", "align": "middle"},
            arrows="to",
        )

    return net.generate_html()


def _build_plotly_graph(nodes: list, edges: list) -> go.Figure:
    g = nx.DiGraph()
    for n in nodes:
        g.add_node(n["id"], **n)
    for e in edges:
        g.add_edge(e["source"], e["target"], relation=e["relation"])

    pos = nx.spring_layout(g, seed=42, k=0.8)

    edge_x, edge_y = [], []
    for src, dst in g.edges():
        x0, y0 = pos[src]
        x1, y1 = pos[dst]
        edge_x.extend([x0, x1, None])
        edge_y.extend([y0, y1, None])

    edge_trace = go.Scatter(
        x=edge_x,
        y=edge_y,
        line=dict(width=1.2, color="#CBD5E1"),
        hoverinfo="none",
        mode="lines",
    )

    fig = go.Figure(data=[edge_trace])
    for n_type, color in NODE_COLORS.items():
        typed_nodes = [n for n in nodes if n["type"] == n_type and n["id"] in pos]
        if not typed_nodes:
            continue
        fig.add_trace(
            go.Scatter(
                x=[pos[n["id"]][0] for n in typed_nodes],
                y=[pos[n["id"]][1] for n in typed_nodes],
                mode="markers+text",
                name=n_type,
                text=[n["label"] for n in typed_nodes],
                textposition="top center",
                hovertext=[f"{n['label']} ({n_type})<br>{n.get('meta', '')}" for n in typed_nodes],
                hoverinfo="text",
                marker=dict(size=16 if n_type == "Patient" else 12, color=color, line=dict(width=1.5, color="#FFFFFF")),
            )
        )

    fig.update_layout(
        height=540,
        margin=dict(l=10, r=10, t=20, b=10),
        xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
        yaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
        plot_bgcolor="#FFFFFF",
        paper_bgcolor="#FFFFFF",
        legend=dict(orientation="h", yanchor="bottom", y=1.01, xanchor="center", x=0.5),
    )
    return fig


def render_knowledge_graph() -> None:
    render_page_header(
        "Clinical Knowledge Graph Visualization",
        "Explore interactive ontology relationships linking patients, diseases, symptoms, medications, and lab observations.",
    )

    graph_data, notice = get_knowledge_graph()
    render_fallback_notice(notice)

    all_nodes = graph_data.get("nodes", [])
    all_edges = graph_data.get("edges", [])

    patient_nodes = [n for n in all_nodes if n["type"] == "Patient"]
    patient_options = {"All Patients (Full Cohort Graph)": None}
    for p in patient_nodes:
        patient_options[f"{p['label']} ({p['id']})"] = p["id"]

    c1, c2, c3 = st.columns([1.4, 1.8, 0.9])
    with c1:
        selected_patient_label = st.selectbox("Focus Scope", list(patient_options.keys()))
        focus_patient_id = patient_options[selected_patient_label]
    with c2:
        all_types = list(NODE_COLORS.keys())
        selected_types = st.multiselect("Visible Entity Types", all_types, default=all_types)
    with c3:
        renderer_choices = ["PyVis Interactive", "Plotly Network"] if PYVIS_AVAILABLE else ["Plotly Network"]
        renderer = st.radio("Renderer", renderer_choices, horizontal=False)

    # Filter nodes and edges
    if focus_patient_id:
        direct_edges = [e for e in all_edges if e["source"] == focus_patient_id or e["target"] == focus_patient_id]
        connected_ids = {focus_patient_id}
        for e in direct_edges:
            connected_ids.add(e["source"])
            connected_ids.add(e["target"])
        # Include 2-hop disease-medication edges between connected entities
        scoped_edges = [
            e for e in all_edges if e["source"] in connected_ids and e["target"] in connected_ids
        ]
        scoped_nodes = [
            n for n in all_nodes if n["id"] in connected_ids and n["type"] in selected_types
        ]
    else:
        scoped_nodes = [n for n in all_nodes if n["type"] in selected_types]
        scoped_edges = all_edges

    valid_ids = {n["id"] for n in scoped_nodes}
    final_edges = [e for e in scoped_edges if e["source"] in valid_ids and e["target"] in valid_ids]

    legend_html = " ".join(
        f'<span class="badge" style="background:{color}; color:#FFFFFF; border:none;">{n_type}</span>'
        for n_type, color in NODE_COLORS.items()
    )
    st.markdown(
        f"<div style='margin-bottom:0.65rem;'><strong>Legend:</strong> &nbsp; {legend_html} &nbsp; "
        f"{badge_html(f'{len(scoped_nodes)} Nodes', 'neutral')} {badge_html(f'{len(final_edges)} Relationships', 'neutral')}</div>",
        unsafe_allow_html=True,
    )

    if not scoped_nodes:
        st.info("Select at least one entity type to render the Knowledge Graph.")
    elif renderer == "PyVis Interactive" and PYVIS_AVAILABLE:
        html_str = _build_pyvis_html(scoped_nodes, final_edges)
        components.html(html_str, height=580, scrolling=False)
    else:
        fig = _build_plotly_graph(scoped_nodes, final_edges)
        st.plotly_chart(fig, use_container_width=True)

    with st.expander(f"Inspect Graph Triples ({len(final_edges)} relationships)"):
        node_lookup = {n["id"]: f"{n['label']} ({n['type']})" for n in all_nodes}
        triple_rows = [
            {
                "Source Entity": node_lookup.get(e["source"], e["source"]),
                "Relationship": e["relation"],
                "Target Entity": node_lookup.get(e["target"], e["target"]),
            }
            for e in final_edges
        ]
        st.dataframe(pd.DataFrame(triple_rows), use_container_width=True, hide_index=True)

    render_clinical_disclaimer()
