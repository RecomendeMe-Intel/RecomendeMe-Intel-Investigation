"""
RecomendeMe Intelligence - Módulo de Inteligência Histórica
Busca global, pessoas em múltiplos casos, nuvem de tags, análises.
"""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from db.database import (
    busca_global, pessoas_multiplos_casos,
    criar_inteligencia, listar_inteligencia, excluir_inteligencia,
    listar_casos, get_connection
)

TIPOS_INTEL = ["Análise", "Conexão", "Padrão", "Alerta", "Conclusão", "Outros"]
NIVEL_COLOR = {"Baixo": "#64748B", "Médio": "#F59E0B", "Alto": "#EF4444"}


def _tag_cloud_plotly(tags_count: list):
    """Renderiza nuvem de tags usando scatter plotly com tamanho proporcional."""
    import math, random

    if not tags_count:
        return None

    labels = [t[0] for t in tags_count]
    counts = [t[1] for t in tags_count]
    max_c = max(counts) if counts else 1

    # Posições em espiral simples
    x_vals, y_vals, sizes, colors = [], [], [], []
    color_pool = ["#00BFFF", "#3B82F6", "#8B5CF6", "#EC4899", "#F59E0B", "#22C55E", "#EF4444"]
    random.seed(42)
    for i, (label, count) in enumerate(zip(labels, counts)):
        angle = i * 2.4
        r = 0.3 + i * 0.15
        x_vals.append(r * math.cos(angle) + random.uniform(-0.05, 0.05))
        y_vals.append(r * math.sin(angle) + random.uniform(-0.05, 0.05))
        sizes.append(12 + int(count / max_c * 28))
        colors.append(color_pool[i % len(color_pool)])

    fig = go.Figure(go.Scatter(
        x=x_vals, y=y_vals,
        mode="text",
        text=labels,
        textfont=dict(
            size=sizes,
            color=colors
        ),
        hovertext=[f"{lbl}: {cnt} ocorrência(s)" for lbl, cnt in zip(labels, counts)],
        hoverinfo="text"
    ))
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="#0D1117",
        height=380,
        margin=dict(t=10, b=10, l=10, r=10),
        xaxis=dict(showgrid=False, zeroline=False, showticklabels=False, visible=False),
        yaxis=dict(showgrid=False, zeroline=False, showticklabels=False, visible=False)
    )
    return fig


def render():
    st.markdown(
        '<h1 style="color:#00BFFF;letter-spacing:2px;">🧠 INTELIGÊNCIA HISTÓRICA</h1>',
        unsafe_allow_html=True
    )
    st.divider()

    aba = st.tabs([
        "🔍 Busca Global",
        "👥 Pessoas em Múltiplos Casos",
        "🏷️ Nuvem de Tags",
        "📋 Análises Registradas",
        "➕ Nova Análise"
    ])

    # ---- BUSCA GLOBAL ----
    with aba[0]:
        st.markdown("#### Busca Full-Text em Todas as Tabelas")
        termo = st.text_input("🔎 Termo de busca", placeholder="Nome, CPF, URL, tag, palavra-chave...")
        if termo and len(termo) >= 2:
            resultados = busca_global(termo)
            total = sum(len(v) for v in resultados.values())
            st.markdown(f"**{total} resultado(s) encontrado(s) para: `{termo}`**")

            if resultados["casos"]:
                st.markdown("##### 📁 Casos")
                for r in resultados["casos"]:
                    st.markdown(
                        f"- **{r['titulo']}** · Status: {r.get('status','—')} · Nº: {r.get('numero_caso','—')}"
                    )

            if resultados["pessoas"]:
                st.markdown("##### 👤 Pessoas")
                for r in resultados["pessoas"]:
                    st.markdown(
                        f"- **{r['nome_completo']}** · CPF: {r.get('cpf','—')} · Caso: {r.get('caso','—')}"
                    )

            if resultados["fontes_osint"]:
                st.markdown("##### 🌐 Fontes OSINT")
                for r in resultados["fontes_osint"]:
                    url = r.get("url", "")
                    titulo = r.get("titulo", "—")
                    if url:
                        st.markdown(
                            f"- [{titulo}]({url}) · {r.get('tipo_fonte','—')} · Caso: {r.get('caso','—')}"
                        )
                    else:
                        st.markdown(
                            f"- **{titulo}** · {r.get('tipo_fonte','—')} · Caso: {r.get('caso','—')}"
                        )

            if resultados["evidencias"]:
                st.markdown("##### 📝 Evidências")
                for r in resultados["evidencias"]:
                    st.markdown(
                        f"- **{r['titulo']}** [{r.get('tipo','—')}] · Caso: {r.get('caso','—')}"
                    )

            if resultados["inteligencia"]:
                st.markdown("##### 🧠 Registros de Inteligência")
                for r in resultados["inteligencia"]:
                    st.markdown(
                        f"- **{r['titulo']}** [{r.get('tipo','—')}] · Tags: {r.get('tags','—')}"
                    )

            if total == 0:
                st.info("Nenhum resultado encontrado.")
        else:
            st.info("Digite pelo menos 2 caracteres para buscar.")

    # ---- PESSOAS EM MÚLTIPLOS CASOS ----
    with aba[1]:
        st.markdown("#### Pessoas que Aparecem em Múltiplos Casos")
        multiplos = pessoas_multiplos_casos()
        if not multiplos:
            st.info("Nenhuma pessoa registrada em mais de um caso ainda.")
        else:
            df = pd.DataFrame(multiplos)
            df.columns = ["Nome Completo", "CPF", "Qtd. Casos", "IDs dos Casos"]
            st.dataframe(
                df, use_container_width=True, hide_index=True,
                column_config={
                    "Nome Completo": st.column_config.TextColumn(width="large"),
                    "Qtd. Casos": st.column_config.NumberColumn(width="small"),
                }
            )
            st.markdown(
                f"**{len(multiplos)} pessoa(s)** aparecem em mais de um caso. "
                "Estas são as conexões de maior valor investigativo."
            )

    # ---- NUVEM DE TAGS ----
    with aba[2]:
        st.markdown("#### Nuvem de Tags de Inteligência")
        with get_connection() as conn:
            rows_p = conn.execute(
                "SELECT tags_inteligencia FROM pessoas "
                "WHERE tags_inteligencia IS NOT NULL AND tags_inteligencia != ''"
            ).fetchall()
            rows_f = conn.execute(
                "SELECT tags FROM fontes_osint WHERE tags IS NOT NULL AND tags != ''"
            ).fetchall()
            rows_i = conn.execute(
                "SELECT tags FROM inteligencia_historica WHERE tags IS NOT NULL AND tags != ''"
            ).fetchall()

        todas_tags = []
        for rows in [rows_p, rows_f, rows_i]:
            for r in rows:
                for tag in (r[0] or "").split(","):
                    t = tag.strip().lower()
                    if t:
                        todas_tags.append(t)

        if todas_tags:
            from collections import Counter
            contagem = Counter(todas_tags).most_common(40)

            # Nuvem de tags (plotly scatter com texto proporcional)
            fig = _tag_cloud_plotly(contagem[:30])
            if fig:
                st.plotly_chart(fig, use_container_width=True)

            # Tabela abaixo
            st.markdown("##### Ranking de Tags")
            df_tags = pd.DataFrame(contagem, columns=["Tag", "Ocorrências"])
            st.dataframe(df_tags, use_container_width=True, hide_index=True, height=250)
        else:
            st.info(
                "Nenhuma tag de inteligência cadastrada ainda. "
                "Adicione tags nos perfis de pessoas, fontes OSINT e análises."
            )

    # ---- ANÁLISES REGISTRADAS ----
    with aba[3]:
        st.markdown("#### Registros de Inteligência")
        casos = listar_casos()
        caso_opcoes = {"Todos": None}
        caso_opcoes.update(
            {f"[{c.get('numero_caso','#'+str(c['id']))}] {c['titulo']}": c["id"] for c in casos}
        )
        col_f1, col_f2 = st.columns(2)
        with col_f1:
            caso_f = st.selectbox("Filtrar por Caso", list(caso_opcoes.keys()), key="intel_caso_filter")
        with col_f2:
            busca_i = st.text_input("Busca", key="intel_busca")

        intel_list = listar_inteligencia(
            caso_id=caso_opcoes[caso_f],
            busca=busca_i or None
        )

        if not intel_list:
            st.info("Nenhuma análise encontrada.")

        for item in intel_list:
            nivel = item.get("nivel_confianca", "Médio")
            cor = NIVEL_COLOR.get(nivel, "#F59E0B")
            with st.expander(
                f"[{item.get('tipo','—')}] {item['titulo']} — Confiança: {nivel}",
                expanded=False
            ):
                st.markdown(item.get("descricao", ""))
                if item.get("tags"):
                    for tag in item["tags"].split(","):
                        st.markdown(f"`{tag.strip()}`", unsafe_allow_html=False)
                c1, c2 = st.columns(2)
                with c1:
                    st.caption(
                        f"Caso: {item.get('titulo_caso','—')} · "
                        f"Pessoa: {item.get('nome_pessoa','—')} · "
                        f"Analista: {item.get('analista','—')}"
                    )
                with c2:
                    if st.button("🗑️ Excluir", key=f"del_intel_{item['id']}"):
                        excluir_inteligencia(item["id"])
                        st.rerun()

    # ---- NOVA ANÁLISE ----
    with aba[4]:
        st.markdown("#### Registrar Nova Análise de Inteligência")
        casos = listar_casos()
        if not casos:
            st.warning("Crie um caso primeiro.")
            return
        caso_opcoes_f = {"— Sem caso específico —": None}
        caso_opcoes_f.update(
            {f"[{c.get('numero_caso','#'+str(c['id']))}] {c['titulo']}": c["id"] for c in casos}
        )

        with st.form("form_intel"):
            col1, col2 = st.columns(2)
            with col1:
                tipo_i = st.selectbox("Tipo", TIPOS_INTEL)
                nivel_conf = st.selectbox("Nível de Confiança", ["Baixo", "Médio", "Alto"], index=1)
                caso_i = st.selectbox("Caso", list(caso_opcoes_f.keys()))
            with col2:
                titulo_i = st.text_input("Título *")
                analista = st.text_input("Analista")
                tags_i = st.text_input("Tags (vírgula)")

            descricao_i = st.text_area(
                "Descrição / Análise *", height=150,
                placeholder="Descreva o padrão, conexão ou conclusão identificada."
            )

            if st.form_submit_button("💾 Salvar Análise", use_container_width=True):
                if not titulo_i or not descricao_i:
                    st.error("Título e descrição são obrigatórios.")
                else:
                    criar_inteligencia(
                        tipo=tipo_i,
                        titulo=titulo_i,
                        descricao=descricao_i,
                        caso_id=caso_opcoes_f[caso_i],
                        nivel_confianca=nivel_conf,
                        analista=analista or None,
                        tags=tags_i or None
                    )
                    st.success("✅ Análise registrada!")
                    st.rerun()
