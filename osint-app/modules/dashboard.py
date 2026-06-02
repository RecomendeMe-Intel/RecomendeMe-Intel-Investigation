"""
RecomendeMe Intelligence - Dashboard
Visão geral executiva: KPIs, atividade recente, fontes OSINT.
"""

import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
from db.database import (
    stats_casos, listar_casos, listar_pessoas,
    fontes_osint_recentes, listar_evidencias
)


def _badge_status(status: str) -> str:
    cores = {"Ativo": "🟢", "Concluído": "🔵", "Arquivado": "⚪", "Suspenso": "🟡"}
    return cores.get(status, "⚪") + " " + status


def _badge_conf(conf: str) -> str:
    cores = {"Alta": "🔴", "Média": "🟡", "Baixa": "🟢"}
    return cores.get(conf, "") + " " + conf


def render():
    st.markdown(
        '<h1 style="color:#00BFFF;letter-spacing:2px;">⚡ INTELLIGENCE DASHBOARD</h1>',
        unsafe_allow_html=True
    )
    st.markdown(
        '<p style="color:#64748B;margin-top:-12px;">RecomendeMe Intelligence · Visão Executiva em Tempo Real</p>',
        unsafe_allow_html=True
    )
    st.divider()

    stats = stats_casos()
    casos_lista = listar_casos()
    pessoas_lista = listar_pessoas()
    fontes_rec = fontes_osint_recentes(8)

    # KPIs
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("📁 Total de Casos", stats["total"])
    with col2:
        st.metric("🔴 Casos Ativos", stats["ativos"])
    with col3:
        st.metric("👤 Pessoas Perfis", len(pessoas_lista))
    with col4:
        st.metric("🔗 Fontes OSINT", len(fontes_rec))

    st.divider()

    # Gráfico de status + atividade recente
    col_graf, col_recent = st.columns([1, 2])

    with col_graf:
        st.markdown("#### 📊 Casos por Status")
        if stats["por_status"]:
            df_status = pd.DataFrame(stats["por_status"])
            fig = go.Figure(go.Pie(
                labels=df_status["status"],
                values=df_status["qtd"],
                hole=0.55,
                marker=dict(colors=["#00BFFF", "#3B82F6", "#64748B", "#F59E0B"]),
                textinfo="label+percent",
                textfont_color="white"
            ))
            fig.update_layout(
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                showlegend=False,
                margin=dict(t=10, b=10, l=10, r=10),
                height=260
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Nenhum caso cadastrado ainda.")

    with col_recent:
        st.markdown("#### 🕐 Casos Recentes")
        if casos_lista:
            for caso in casos_lista[:6]:
                with st.container():
                    c1, c2, c3 = st.columns([3, 1, 1])
                    with c1:
                        st.markdown(f"**{caso['titulo']}**")
                    with c2:
                        st.markdown(_badge_status(caso["status"]))
                    with c3:
                        prioridade_cor = {"Alta": "🔴", "Média": "🟡", "Baixa": "🟢"}
                        st.markdown(prioridade_cor.get(caso.get("prioridade", "Média"), "") + f" {caso.get('prioridade','')}")
                    st.caption(f"Aberto em: {caso.get('data_abertura', 'N/D')} · Responsável: {caso.get('responsavel', '—')}")
                    st.divider()
        else:
            st.info("Nenhum caso cadastrado. Comece criando um caso.")

    # Fontes OSINT Recentes
    st.markdown("#### 🌐 Fontes OSINT Recentes")
    if fontes_rec:
        for fonte in fontes_rec:
            tipo_icon = {
                "Notícia": "📰", "Instagram": "📸", "Facebook": "👥",
                "Twitter/X": "🐦", "TikTok": "🎵", "YouTube": "▶️",
                "Diário Oficial": "📋", "Receita Federal": "🏛️",
                "Processo Judicial": "⚖️", "LinkedIn": "💼", "Outros": "🔗"
            }.get(fonte.get("tipo_fonte", ""), "🔗")
            conf_cor = {"Alta": "#EF4444", "Média": "#F59E0B", "Baixa": "#22C55E"}
            conf = fonte.get("confiabilidade", "Média")
            with st.container():
                c1, c2, c3, c4 = st.columns([1, 4, 2, 1])
                with c1:
                    st.markdown(f"<span style='font-size:24px'>{tipo_icon}</span>", unsafe_allow_html=True)
                with c2:
                    titulo = fonte.get("titulo", "Sem título")
                    url = fonte.get("url", "")
                    if url:
                        st.markdown(f"**[{titulo}]({url})**")
                    else:
                        st.markdown(f"**{titulo}**")
                    st.caption(f"Caso: {fonte.get('titulo_caso', '—')} · {fonte.get('tipo_fonte', '')}")
                with c3:
                    st.markdown(
                        f"<span style='color:{conf_cor.get(conf,'#F59E0B')};font-weight:bold'>{conf}</span>",
                        unsafe_allow_html=True
                    )
                with c4:
                    if fonte.get("verificado"):
                        st.markdown("✅")
                    if fonte.get("relevante"):
                        st.markdown("⭐")
            st.divider()
    else:
        st.info("Nenhuma fonte OSINT registrada ainda.")
