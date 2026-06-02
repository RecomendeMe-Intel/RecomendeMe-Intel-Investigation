"""
RecomendeMe Intelligence - Módulo de Fontes OSINT
Cadastro, busca e gestão de links e fontes de inteligência aberta.
"""

import streamlit as st
import os
from datetime import date
from db.database import (
    listar_casos, listar_pessoas,
    criar_fonte_osint, listar_fontes_osint,
    atualizar_fonte_osint, excluir_fonte_osint
)

TIPOS_FONTE = [
    "Notícia", "Instagram", "Facebook", "Twitter/X", "TikTok",
    "YouTube", "Diário Oficial", "Receita Federal",
    "Processo Judicial", "LinkedIn", "Outros"
]

TIPO_ICON = {
    "Notícia": "📰", "Instagram": "📸", "Facebook": "👥",
    "Twitter/X": "🐦", "TikTok": "🎵", "YouTube": "▶️",
    "Diário Oficial": "📋", "Receita Federal": "🏛️",
    "Processo Judicial": "⚖️", "LinkedIn": "💼", "Outros": "🔗"
}

CONF_COLOR = {"Alta": "#EF4444", "Média": "#F59E0B", "Baixa": "#22C55E"}

PRINTS_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "assets", "prints")


def render():
    st.markdown(
        '<h1 style="color:#00BFFF;letter-spacing:2px;">🌐 FONTES OSINT</h1>',
        unsafe_allow_html=True
    )
    st.divider()

    casos = listar_casos()
    if not casos:
        st.warning("Crie um caso antes de adicionar fontes OSINT.")
        return

    caso_opcoes = {f"[{c.get('numero_caso','#'+str(c['id']))}] {c['titulo']}": c["id"] for c in casos}

    # Filtros principais
    col_cs, col_search = st.columns([2, 2])
    with col_cs:
        caso_sel = st.selectbox("🔍 Caso", ["Todos"] + list(caso_opcoes.keys()))
    with col_search:
        busca = st.text_input("🔎 Busca (URL, palavra-chave)", "")

    caso_id = caso_opcoes.get(caso_sel) if caso_sel != "Todos" else None

    # Filtro de pessoa (vinculada ao caso selecionado ou sem filtro)
    col_pessoa, col_tipo, col_conf, col_flag = st.columns(4)
    with col_pessoa:
        if caso_id:
            pessoas_caso = listar_pessoas(caso_id)
            pessoa_filtro_opcoes = {"Todas as pessoas": None}
            pessoa_filtro_opcoes.update({p["nome_completo"]: p["id"] for p in pessoas_caso})
        else:
            pessoa_filtro_opcoes = {"Todas as pessoas": None}
        pessoa_filtro_sel = st.selectbox("👤 Filtrar por Pessoa", list(pessoa_filtro_opcoes.keys()))
        pessoa_filtro_id = pessoa_filtro_opcoes[pessoa_filtro_sel]

    with col_tipo:
        filtro_tipo = st.selectbox("Tipo de Fonte", ["Todos"] + TIPOS_FONTE)
    with col_conf:
        filtro_conf = st.selectbox("Confiabilidade", ["Todas", "Alta", "Média", "Baixa"])
    with col_flag:
        filtro_flag = st.selectbox("Flags", ["Todos", "Verificado", "Relevante"])

    aba = st.tabs(["📋 Fontes Cadastradas", "➕ Adicionar Fonte"])

    # ---- ABA: LISTA ----
    with aba[0]:
        fontes = listar_fontes_osint(
            caso_id=caso_id,
            pessoa_id=pessoa_filtro_id,
            busca=busca or None
        )

        if filtro_tipo != "Todos":
            fontes = [f for f in fontes if f.get("tipo_fonte") == filtro_tipo]
        if filtro_conf != "Todas":
            fontes = [f for f in fontes if f.get("confiabilidade") == filtro_conf]
        if filtro_flag == "Verificado":
            fontes = [f for f in fontes if f.get("verificado")]
        elif filtro_flag == "Relevante":
            fontes = [f for f in fontes if f.get("relevante")]

        st.markdown(f"**{len(fontes)} fonte(s) encontrada(s)**")
        st.divider()

        if not fontes:
            st.info("Nenhuma fonte encontrada com os filtros atuais.")
        else:
            for fonte in fontes:
                _card_fonte(fonte)

    # ---- ABA: ADICIONAR ----
    with aba[1]:
        _form_fonte(caso_opcoes, caso_id)


def _card_fonte(fonte):
    tipo = fonte.get("tipo_fonte", "Outros")
    icon = TIPO_ICON.get(tipo, "🔗")
    conf = fonte.get("confiabilidade", "Média")
    conf_cor = CONF_COLOR.get(conf, "#F59E0B")

    with st.container():
        col1, col2, col_flags = st.columns([1, 6, 2])
        with col1:
            st.markdown(f"<div style='font-size:32px;text-align:center'>{icon}</div>", unsafe_allow_html=True)
        with col2:
            titulo = fonte.get("titulo", "Sem título")
            url = fonte.get("url", "")
            if url:
                st.markdown(f"### [{titulo}]({url})")
            else:
                st.markdown(f"### {titulo}")
            cols_meta = st.columns(4)
            cols_meta[0].markdown(f"**Tipo:** {tipo}")
            cols_meta[1].markdown(
                f"**Conf:** <span style='color:{conf_cor};font-weight:bold'>{conf}</span>",
                unsafe_allow_html=True
            )
            cols_meta[2].markdown(f"**Caso:** {fonte.get('titulo_caso','—')}")
            cols_meta[3].markdown(f"**Pessoa:** {fonte.get('nome_pessoa','—')}")
            if fonte.get("descricao_resumo"):
                st.markdown(f"_{fonte['descricao_resumo']}_")
            if fonte.get("tags"):
                for tag in fonte["tags"].split(","):
                    st.markdown(f"`{tag.strip()}`", unsafe_allow_html=False)
        with col_flags:
            ver = fonte.get("verificado", 0)
            rel = fonte.get("relevante", 0)
            st.markdown(f"{'✅ Verificado' if ver else '○ Não verificado'}")
            st.markdown(f"{'⭐ Relevante' if rel else '○ Não relevante'}")
            if fonte.get("data_publicacao"):
                st.caption(f"Pub: {fonte['data_publicacao']}")
            st.caption(f"Cap: {fonte.get('data_captura','—')}")

        col_a, col_b, col_c, col_d = st.columns(4)
        with col_a:
            if st.button(f"{'☑' if ver else '☐'} Verificado", key=f"ver_{fonte['id']}"):
                atualizar_fonte_osint(fonte["id"], verificado=int(not bool(ver)))
                st.rerun()
        with col_b:
            if st.button(f"{'⭐' if rel else '☆'} Relevante", key=f"rel_{fonte['id']}"):
                atualizar_fonte_osint(fonte["id"], relevante=int(not bool(rel)))
                st.rerun()
        with col_c:
            if fonte.get("print_screen") and os.path.exists(fonte["print_screen"]):
                with open(fonte["print_screen"], "rb") as f:
                    st.download_button("📥 Print", f.read(),
                                        file_name=os.path.basename(fonte["print_screen"]),
                                        key=f"dl_{fonte['id']}")
        with col_d:
            if st.button("🗑️ Excluir", key=f"del_f_{fonte['id']}"):
                excluir_fonte_osint(fonte["id"])
                st.rerun()
    st.divider()


def _form_fonte(caso_opcoes, caso_id_pre=None):
    with st.form("form_fonte_osint"):
        st.markdown("#### Identificação")
        col1, col2 = st.columns(2)
        with col1:
            caso_form_sel = st.selectbox(
                "Caso *",
                list(caso_opcoes.keys()),
                index=list(caso_opcoes.values()).index(caso_id_pre)
                if caso_id_pre and caso_id_pre in caso_opcoes.values() else 0
            )
            tipo_fonte = st.selectbox("Tipo de Fonte *", TIPOS_FONTE)
            titulo = st.text_input("Título / Nome da Fonte *")
        with col2:
            url = st.text_input("URL / Link")
            data_pub = st.date_input("Data de Publicação", value=None)
            confiabilidade = st.selectbox("Confiabilidade", ["Alta", "Média", "Baixa"], index=1)

        st.markdown("#### Contexto")
        descricao = st.text_area(
            "Descrição / Resumo", height=100,
            placeholder="Resumo do conteúdo. No futuro será preenchido automaticamente por IA."
        )
        tags = st.text_input("Tags (separadas por vírgula)",
                              placeholder="ex: empresa, fraude, sócio")

        st.markdown("#### Vínculo com Pessoa")
        caso_id_form = caso_opcoes[caso_form_sel]
        pessoas_caso = listar_pessoas(caso_id_form)
        pessoa_opcoes = {"— Nenhuma —": None}
        pessoa_opcoes.update({p["nome_completo"]: p["id"] for p in pessoas_caso})
        pessoa_sel = st.selectbox("Vincular a Pessoa", list(pessoa_opcoes.keys()))

        st.markdown("#### Upload de Print da Página")
        print_file = st.file_uploader(
            "Carregar Print Screen (imagem)", type=["png", "jpg", "jpeg", "webp"]
        )

        col_flags = st.columns(2)
        with col_flags[0]:
            verificado = st.checkbox("Marcar como Verificado")
        with col_flags[1]:
            relevante = st.checkbox("Marcar como Relevante")

        submitted = st.form_submit_button("💾 Salvar Fonte OSINT", use_container_width=True)
        if submitted:
            if not titulo:
                st.error("Título é obrigatório.")
                return

            print_path = None
            if print_file:
                os.makedirs(PRINTS_DIR, exist_ok=True)
                fname = f"{caso_id_form}_{print_file.name}"
                print_path = os.path.join(PRINTS_DIR, fname)
                with open(print_path, "wb") as pf:
                    pf.write(print_file.read())

            criar_fonte_osint(
                caso_id=caso_id_form,
                tipo_fonte=tipo_fonte,
                titulo=titulo,
                url=url or None,
                data_publicacao=data_pub.isoformat() if data_pub else None,
                confiabilidade=confiabilidade,
                descricao_resumo=descricao or None,
                tags=tags or None,
                pessoa_id=pessoa_opcoes[pessoa_sel],
                print_screen=print_path,
                verificado=int(verificado),
                relevante=int(relevante)
            )
            st.success("✅ Fonte OSINT salva com sucesso!")
            st.rerun()
