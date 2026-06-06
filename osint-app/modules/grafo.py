"""
RecomendeMe Intelligence - Grafo de Relacionamentos
Visualização de rede de pessoas e conexões por caso com networkx + plotly.
"""

import streamlit as st
import networkx as nx
import plotly.graph_objects as go
import math
from db.database import (
    listar_casos, listar_pessoas, listar_relacionamentos
)

RISCO_COLOR = {
    "Indefinido": "#64748B",
    "Baixo": "#22C55E",
    "Médio": "#F59E0B",
    "Alto": "#F97316",
    "Crítico": "#EF4444"
}

# Paleta para coloração por Tipo / Papel na investigação
TIPO_COLOR = {
    "Investigado": "#EF4444",
    "Suspeito": "#F97316",
    "Testemunha": "#F59E0B",
    "Informante": "#22C55E",
    "Vítima": "#8B5CF6",
    "Associado": "#00BFFF",
    "Operador": "#EC4899",
    "Outro": "#64748B",
}

def _tipo_papel(pessoa: dict) -> str:
    """Infere o tipo/papel com base nas tags de inteligência ou profissão."""
    tags = (pessoa.get("tags_inteligencia") or "").lower()
    prof = (pessoa.get("profissao") or "").lower()
    risco = pessoa.get("nivel_risco", "Indefinido")

    if any(k in tags for k in ["investigado", "alvo", "target"]):
        return "Investigado"
    if any(k in tags for k in ["suspeito"]):
        return "Suspeito"
    if any(k in tags for k in ["testemunha", "witness"]):
        return "Testemunha"
    if any(k in tags for k in ["informante", "fonte"]):
        return "Informante"
    if any(k in tags for k in ["vítima", "vitima", "victim"]):
        return "Vítima"
    if any(k in tags for k in ["operador", "laranja", "testa-de-ferro"]):
        return "Operador"
    if risco in ("Alto", "Crítico"):
        return "Suspeito"
    return "Outro"

FORCA_STYLE = {
    "Confirmado": {"color": "#00BFFF", "dash": "solid", "width": 2},
    "Suspeito": {"color": "#F59E0B", "dash": "dash", "width": 1.5},
    "Possível": {"color": "#64748B", "dash": "dot", "width": 1}
}


def render():
    st.markdown(
        '<h1 style="color:#00BFFF;letter-spacing:2px;">🕸️ GRAFO DE RELACIONAMENTOS</h1>',
        unsafe_allow_html=True
    )
    st.divider()

    casos = listar_casos()
    if not casos:
        st.warning("Crie um caso com pessoas e relacionamentos para visualizar o grafo.")
        return

    caso_opcoes = {f"[{c.get('numero_caso','#'+str(c['id']))}] {c['titulo']}": c["id"] for c in casos}
    caso_sel = st.selectbox("📁 Selecionar Caso", list(caso_opcoes.keys()))
    caso_id = caso_opcoes[caso_sel]

    pessoas = listar_pessoas(caso_id)
    rels = listar_relacionamentos(caso_id)

    if not pessoas:
        st.info("Nenhuma pessoa cadastrada neste caso.")
        return

    if not rels:
        st.info(
            f"Nenhum relacionamento cadastrado neste caso. "
            f"Cadastre relacionamentos no módulo de Pessoas para visualizar o grafo."
        )
        st.markdown("##### Pessoas no caso (sem conexões):")
        for p in pessoas:
            nivel = p.get("nivel_risco", "Indefinido")
            cor = RISCO_COLOR.get(nivel, "#64748B")
            st.markdown(
                f"<span style='color:{cor}'>●</span> {p['nome_completo']} [{nivel}]",
                unsafe_allow_html=True
            )
        return

    # Construir grafo
    G = nx.Graph()
    pessoa_dict = {p["id"]: p for p in pessoas}

    for p in pessoas:
        G.add_node(
            p["id"],
            label=p["nome_completo"],
            nivel_risco=p.get("nivel_risco", "Indefinido"),
            profissao=p.get("profissao", ""),
            cpf=p.get("cpf", "")
        )

    for r in rels:
        G.add_edge(
            r["pessoa_a_id"], r["pessoa_b_id"],
            tipo=r["tipo_relacao"],
            forca=r.get("forca", "Confirmado"),
            descricao=r.get("descricao", "")
        )

    # Opções visuais
    col_opt1, col_opt2, col_opt3 = st.columns(3)
    with col_opt1:
        layout_tipo = st.selectbox("Layout do Grafo", ["Spring", "Circular", "Kamada-Kawai"])
    with col_opt2:
        mostrar_labels = st.checkbox("Mostrar Labels de Relacionamento", value=True)
    with col_opt3:
        modo_cor = st.selectbox("Colorir nós por", ["Nível de Risco", "Tipo / Papel"])

    if layout_tipo == "Spring":
        pos = nx.spring_layout(G, seed=42, k=2)
    elif layout_tipo == "Circular":
        pos = nx.circular_layout(G)
    else:
        try:
            pos = nx.kamada_kawai_layout(G)
        except Exception:
            pos = nx.spring_layout(G, seed=42)

    # Plotly traces
    fig = go.Figure()

    # Edges por força
    for forca, estilo in FORCA_STYLE.items():
        edges_forca = [(u, v, d) for u, v, d in G.edges(data=True) if d.get("forca", "Confirmado") == forca]
        for u, v, d in edges_forca:
            x0, y0 = pos[u]
            x1, y1 = pos[v]
            mid_x = (x0 + x1) / 2
            mid_y = (y0 + y1) / 2
            fig.add_trace(go.Scatter(
                x=[x0, x1, None],
                y=[y0, y1, None],
                mode="lines",
                line=dict(color=estilo["color"], width=estilo["width"], dash=estilo["dash"]),
                hoverinfo="none",
                showlegend=True,
                name=forca
            ))
            if mostrar_labels:
                fig.add_trace(go.Scatter(
                    x=[mid_x], y=[mid_y],
                    mode="text",
                    text=[d.get("tipo", "")],
                    textfont=dict(size=9, color="#94A3B8"),
                    hoverinfo="none",
                    showlegend=False
                ))

    # Nodes
    for node_id in G.nodes():
        node = G.nodes[node_id]
        pessoa_data = pessoa_dict.get(node_id, {})
        x, y = pos[node_id]
        nivel = node.get("nivel_risco", "Indefinido")

        if modo_cor == "Nível de Risco":
            cor = RISCO_COLOR.get(nivel, "#64748B")
            cor_label = nivel
        else:
            papel = _tipo_papel(pessoa_data)
            cor = TIPO_COLOR.get(papel, "#64748B")
            cor_label = papel

        label = node.get("label", str(node_id))
        hover = (
            f"<b>{label}</b><br>"
            f"Risco: {nivel}<br>"
            f"Papel: {_tipo_papel(pessoa_data)}<br>"
            f"Profissão: {node.get('profissao','—')}<br>"
            f"CPF: {node.get('cpf','—')}"
        )
        fig.add_trace(go.Scatter(
            x=[x], y=[y],
            mode="markers+text",
            marker=dict(size=24, color=cor, line=dict(color="#1E293B", width=2)),
            text=[label[:18] + "…" if len(label) > 18 else label],
            textposition="bottom center",
            textfont=dict(size=10, color="#E2E8F0"),
            hovertext=hover,
            hoverinfo="text",
            showlegend=False
        ))

    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="#0D1117",
        font_color="#E2E8F0",
        height=600,
        margin=dict(t=20, b=20, l=10, r=10),
        xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
        yaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
        legend=dict(
            bgcolor="rgba(17,24,39,0.8)",
            bordercolor="#334155",
            borderwidth=1,
            title="Força do Vínculo"
        )
    )

    st.plotly_chart(fig, use_container_width=True)

    # Legenda dinâmica
    if modo_cor == "Nível de Risco":
        st.markdown("#### Legenda — Nível de Risco")
        mapa_leg = RISCO_COLOR
    else:
        st.markdown("#### Legenda — Tipo / Papel na Investigação")
        mapa_leg = TIPO_COLOR
        st.caption("💡 Dica: defina o papel nas Tags de Inteligência da pessoa (ex: investigado, suspeito, testemunha, vítima, informante, operador)")
    cols_leg = st.columns(len(mapa_leg))
    for i, (label_leg, cor) in enumerate(mapa_leg.items()):
        cols_leg[i].markdown(
            f"<span style='color:{cor};font-size:20px'>●</span> {label_leg}",
            unsafe_allow_html=True
        )

    # Estatísticas da rede
    st.divider()
    st.markdown("#### 📊 Métricas da Rede")
    col_m1, col_m2, col_m3, col_m4 = st.columns(4)
    col_m1.metric("Nós (Pessoas)", G.number_of_nodes())
    col_m2.metric("Conexões", G.number_of_edges())
    try:
        density = nx.density(G)
        col_m3.metric("Densidade", f"{density:.2%}")
    except Exception:
        col_m3.metric("Densidade", "—")
    if G.number_of_nodes() > 0:
        graus = dict(G.degree())
        mais_conectado_id = max(graus, key=graus.get)
        mais_conectado = pessoa_dict.get(mais_conectado_id, {})
        col_m4.metric("Mais Conectado", mais_conectado.get("nome_completo", "—")[:20])
