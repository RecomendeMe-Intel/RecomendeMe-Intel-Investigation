"""
RecomendeMe Intelligence - Dashboard
Visão geral executiva: KPIs, atividade recente, fontes OSINT, pessoas recorrentes.
"""

import streamlit as st
import plotly.graph_objects as go
import pandas as pd
from db.database import (
    stats_casos, listar_casos, listar_pessoas,
    fontes_osint_recentes, pessoas_multiplos_casos, get_connection
)


def _badge_status(status: str) -> str:
    cores = {"Ativo": "🟢", "Concluído": "🔵", "Arquivado": "⚪", "Suspenso": "🟡"}
    return cores.get(status, "⚪") + " " + status


def _osint_this_week() -> int:
    with get_connection() as conn:
        row = conn.execute(
            "SELECT COUNT(*) FROM fontes_osint WHERE date(data_captura) >= date('now', '-7 days')"
        ).fetchone()
        return row[0] if row else 0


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
    osint_semana = _osint_this_week()
    recorrentes = pessoas_multiplos_casos()

    # ---- KPIs ----
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("📁 Total de Casos", stats["total"])
    with col2:
        st.metric("🔴 Casos Ativos", stats["ativos"])
    with col3:
        st.metric("👤 Pessoas Perfis", len(pessoas_lista))
    with col4:
        st.metric("🌐 OSINT (7 dias)", osint_semana)

    st.divider()

    # ---- Gráfico de status + casos recentes ----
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
                height=240
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Nenhum caso cadastrado ainda.")

    with col_recent:
        st.markdown("#### 🕐 Casos Recentes")
        if casos_lista:
            for caso in casos_lista[:6]:
                c1, c2, c3 = st.columns([3, 1, 1])
                with c1:
                    st.markdown(f"**{caso['titulo']}**")
                with c2:
                    st.markdown(_badge_status(caso["status"]))
                with c3:
                    prio_icon = {"Alta": "🔴", "Média": "🟡", "Baixa": "🟢"}
                    st.markdown(prio_icon.get(caso.get("prioridade", "Média"), "") + f" {caso.get('prioridade','')}")
                st.caption(f"Aberto: {caso.get('data_abertura','N/D')} · Resp.: {caso.get('responsavel','—')}")
                st.divider()
        else:
            st.info("Comece criando um caso.")

    # ---- Pessoas Recorrentes (multiplos casos) ----
    st.markdown("#### 👥 Pessoas Recorrentes em Múltiplos Casos")
    if recorrentes:
        col_r = st.columns(min(len(recorrentes), 4))
        for i, p in enumerate(recorrentes[:4]):
            with col_r[i]:
                st.markdown(
                    f"<div style='background:#111827;border:1px solid #1E293B;border-radius:8px;"
                    f"padding:12px;text-align:center'>"
                    f"<div style='color:#00BFFF;font-size:22px'>👤</div>"
                    f"<div style='color:#E2E8F0;font-weight:bold;font-size:12px'>{p['nome_completo'][:20]}</div>"
                    f"<div style='color:#EF4444;font-size:20px;font-weight:bold'>{p['qtd_casos']}</div>"
                    f"<div style='color:#64748B;font-size:10px'>casos</div>"
                    f"</div>",
                    unsafe_allow_html=True
                )
    else:
        st.info("Nenhuma pessoa aparece em mais de um caso ainda.")

    # ---- Fontes OSINT Recentes ----
    st.divider()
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
                st.caption(f"Caso: {fonte.get('titulo_caso','—')} · {fonte.get('tipo_fonte','')}")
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
