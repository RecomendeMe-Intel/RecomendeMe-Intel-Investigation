"""
RecomendeMe Intelligence - Gestão de Casos
CRUD completo de casos com controle LGPD e prioridade.
"""

import streamlit as st
from datetime import date
from db.database import (
    criar_caso, listar_casos, obter_caso,
    atualizar_caso, excluir_caso
)


TIPOS_INV = [
    "Investigação Patrimonial", "Investigação de Pessoa Física",
    "Investigação Corporativa", "Fraude / Estelionato",
    "Due Diligence", "Contra-Inteligência", "Monitoramento OSINT",
    "Investigação Criminal", "Outros"
]


def _status_color(status):
    cores = {"Ativo": "🟢", "Concluído": "🔵", "Arquivado": "⚪", "Suspenso": "🟡"}
    return cores.get(status, "⚪")


def render():
    st.markdown('<h1 style="color:#00BFFF;letter-spacing:2px;">📁 GESTÃO DE CASOS</h1>', unsafe_allow_html=True)
    st.divider()

    aba = st.tabs(["📋 Lista de Casos", "➕ Novo Caso"])

    # ---- ABA: LISTA ----
    with aba[0]:
        col_f1, col_f2, col_f3 = st.columns([2, 1, 1])
        with col_f1:
            busca = st.text_input("🔍 Buscar caso", placeholder="Título, cliente...")
        with col_f2:
            filtro_status = st.selectbox("Status", ["Todos", "Ativo", "Concluído", "Arquivado", "Suspenso"])
        with col_f3:
            filtro_prior = st.selectbox("Prioridade", ["Todas", "Alta", "Média", "Baixa"])

        casos = listar_casos(None if filtro_status == "Todos" else filtro_status)
        if busca:
            bl = busca.lower()
            casos = [c for c in casos if bl in (c.get("titulo") or "").lower()
                     or bl in (c.get("cliente") or "").lower()
                     or bl in (c.get("numero_caso") or "").lower()]
        if filtro_prior != "Todas":
            casos = [c for c in casos if c.get("prioridade") == filtro_prior]

        if not casos:
            st.info("Nenhum caso encontrado. Crie um novo caso.")
        else:
            for caso in casos:
                with st.expander(
                    f"{_status_color(caso['status'])} [{caso.get('numero_caso','#'+str(caso['id']))}] "
                    f"{caso['titulo']} — {caso.get('prioridade','')}",
                    expanded=False
                ):
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        st.markdown(f"**Status:** {caso['status']}")
                        st.markdown(f"**Prioridade:** {caso.get('prioridade','—')}")
                        st.markdown(f"**Tipo:** {caso.get('tipo_investigacao','—')}")
                    with col2:
                        st.markdown(f"**Cliente:** {caso.get('cliente','—')}")
                        st.markdown(f"**Responsável:** {caso.get('responsavel','—')}")
                        st.markdown(f"**Abertura:** {caso.get('data_abertura','—')}")
                    with col3:
                        st.markdown(f"**LGPD:** {caso.get('sensibilidade_lgpd','Normal')}")
                        st.markdown(f"**Retenção:** {caso.get('prazo_retencao_dias',1825)} dias")
                    if caso.get("descricao"):
                        st.markdown(f"**Descrição:** {caso['descricao']}")
                    if caso.get("tags"):
                        for tag in caso["tags"].split(","):
                            st.markdown(f"`{tag.strip()}`", unsafe_allow_html=False)

                    st.divider()
                    col_ed, col_del = st.columns([1, 1])
                    with col_ed:
                        if st.button("✏️ Editar", key=f"ed_caso_{caso['id']}"):
                            st.session_state["editar_caso_id"] = caso["id"]
                            st.rerun()
                    with col_del:
                        if st.button("🗑️ Excluir", key=f"del_caso_{caso['id']}"):
                            excluir_caso(caso["id"])
                            st.success("Caso excluído.")
                            st.rerun()

        # Edição inline
        if st.session_state.get("editar_caso_id"):
            caso_ed = obter_caso(st.session_state["editar_caso_id"])
            if caso_ed:
                st.divider()
                st.markdown(f"### ✏️ Editando: {caso_ed['titulo']}")
                _form_caso(caso_ed)

    # ---- ABA: NOVO CASO ----
    with aba[1]:
        _form_caso(None)


def _form_caso(caso_existente):
    defaults = caso_existente or {}
    with st.form(key=f"form_caso_{defaults.get('id', 'novo')}"):
        col1, col2 = st.columns(2)
        with col1:
            titulo = st.text_input("Título do Caso *", value=defaults.get("titulo", ""))
            numero_caso = st.text_input("Número do Caso", value=defaults.get("numero_caso", ""))
            tipo_inv = st.selectbox("Tipo de Investigação", TIPOS_INV,
                                    index=TIPOS_INV.index(defaults["tipo_investigacao"])
                                    if defaults.get("tipo_investigacao") in TIPOS_INV else 0)
            cliente = st.text_input("Cliente", value=defaults.get("cliente", ""))
        with col2:
            status = st.selectbox("Status", ["Ativo", "Concluído", "Arquivado", "Suspenso"],
                                  index=["Ativo", "Concluído", "Arquivado", "Suspenso"].index(
                                      defaults.get("status", "Ativo")))
            prioridade = st.selectbox("Prioridade", ["Alta", "Média", "Baixa"],
                                      index=["Alta", "Média", "Baixa"].index(
                                          defaults.get("prioridade", "Média")))
            responsavel = st.text_input("Responsável", value=defaults.get("responsavel", ""))
            data_abertura = st.date_input("Data de Abertura",
                                          value=date.fromisoformat(defaults["data_abertura"])
                                          if defaults.get("data_abertura") else date.today())

        descricao = st.text_area("Descrição / Contexto", value=defaults.get("descricao", ""), height=100)

        st.markdown("##### ⚖️ Controle LGPD")
        col_l1, col_l2 = st.columns(2)
        with col_l1:
            sens = st.selectbox("Nível de Sensibilidade", ["Normal", "Sensível", "Crítico"],
                                index=["Normal", "Sensível", "Crítico"].index(
                                    defaults.get("sensibilidade_lgpd", "Normal")))
        with col_l2:
            retencao = st.number_input("Prazo de Retenção (dias)", min_value=30, max_value=9999,
                                        value=defaults.get("prazo_retencao_dias", 1825))

        tags = st.text_input("Tags (separadas por vírgula)", value=defaults.get("tags", ""))
        observacoes = st.text_area("Observações Internas", value=defaults.get("observacoes", ""), height=80)

        submitted = st.form_submit_button("💾 Salvar Caso", use_container_width=True)
        if submitted:
            if not titulo:
                st.error("Título é obrigatório.")
                return
            dados = dict(
                titulo=titulo, numero_caso=numero_caso or None,
                descricao=descricao or None, status=status, prioridade=prioridade,
                tipo_investigacao=tipo_inv, cliente=cliente or None,
                responsavel=responsavel or None, data_abertura=data_abertura.isoformat(),
                sensibilidade_lgpd=sens, prazo_retencao_dias=retencao,
                tags=tags or None, observacoes=observacoes or None
            )
            if caso_existente:
                atualizar_caso(caso_existente["id"], **{k: v for k, v in dados.items() if k != "titulo" or True})
                st.session_state.pop("editar_caso_id", None)
                st.success("✅ Caso atualizado com sucesso!")
            else:
                criar_caso(**dados)
                st.success("✅ Caso criado com sucesso!")
            st.rerun()
