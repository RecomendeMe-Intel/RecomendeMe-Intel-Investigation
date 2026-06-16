"""
RecomendeMe Intelligence - Perfilamento de Pessoas
Cadastro rico: dados pessoais, endereços, contatos, veículos, relacionamentos.
"""

import streamlit as st
from db.database import (
    listar_casos, criar_pessoa, listar_pessoas, obter_pessoa,
    atualizar_pessoa, excluir_pessoa,
    criar_endereco, listar_enderecos, excluir_endereco,
    criar_contato, listar_contatos, excluir_contato,
    criar_veiculo, listar_veiculos, excluir_veiculo,
    criar_relacionamento, listar_relacionamentos, excluir_relacionamento
)
from modules.perfil_comportamental import render_perfil

NIVEIS_RISCO = ["Indefinido", "Baixo", "Médio", "Alto", "Crítico"]


def _risco_badge(nivel):
    cores = {"Indefinido": "⚪", "Baixo": "🟢", "Médio": "🟡", "Alto": "🟠", "Crítico": "🔴"}
    return cores.get(nivel, "⚪") + " " + nivel


def render():
    st.markdown('<h1 style="color:#00BFFF;letter-spacing:2px;">👤 PERFILAMENTO DE PESSOAS</h1>', unsafe_allow_html=True)
    st.divider()

    casos = listar_casos()
    if not casos:
        st.warning("Crie um caso antes de adicionar pessoas.")
        return

    caso_opcoes = {f"[{c.get('numero_caso','#'+str(c['id']))}] {c['titulo']}": c["id"] for c in casos}
    caso_sel = st.selectbox("🔍 Selecionar Caso", list(caso_opcoes.keys()))
    caso_id = caso_opcoes[caso_sel]

    aba = st.tabs(["👥 Pessoas do Caso", "➕ Nova Pessoa"])

    # ---- ABA: LISTA ----
    with aba[0]:
        pessoas = listar_pessoas(caso_id)
        if not pessoas:
            st.info("Nenhuma pessoa cadastrada neste caso.")
        else:
            for p in pessoas:
                with st.expander(
                    f"{_risco_badge(p.get('nivel_risco','Indefinido'))} {p['nome_completo']} "
                    f"{'· ' + p['cpf'] if p.get('cpf') else ''}",
                    expanded=False
                ):
                    _exibir_pessoa(p, caso_id)

    # ---- ABA: NOVA PESSOA ----
    with aba[1]:
        _form_pessoa(caso_id)


def _exibir_pessoa(p, caso_id):
    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown("**Dados Pessoais**")
        st.markdown(f"Nome Social: {p.get('nome_social','—')}")
        st.markdown(f"Apelidos: {p.get('apelidos','—')}")
        st.markdown(f"CPF: {p.get('cpf','—')}")
        st.markdown(f"RG: {p.get('rg','—')}")
        st.markdown(f"Nascimento: {p.get('data_nascimento','—')}")
        st.markdown(f"Nacionalidade: {p.get('nacionalidade','—')}")
        st.markdown(f"Estado Civil: {p.get('estado_civil','—')}")
    with col2:
        st.markdown("**Profissional**")
        st.markdown(f"Profissão: {p.get('profissao','—')}")
        st.markdown(f"Empresa: {p.get('empresa','—')}")
        st.markdown(f"Cargo: {p.get('cargo','—')}")
        st.markdown(f"E-mail: {p.get('email','—')}")
        st.markdown(f"Telefone: {p.get('telefone','—')}")
    with col3:
        st.markdown("**Redes Sociais**")
        if p.get("instagram"):
            st.markdown(f"📸 [Instagram]({p['instagram']})")
        if p.get("facebook"):
            st.markdown(f"👥 [Facebook]({p['facebook']})")
        if p.get("twitter"):
            st.markdown(f"🐦 [Twitter/X]({p['twitter']})")
        if p.get("linkedin"):
            st.markdown(f"💼 [LinkedIn]({p['linkedin']})")
        if p.get("tiktok"):
            st.markdown(f"🎵 [TikTok]({p['tiktok']})")

    if p.get("tags_inteligencia"):
        st.markdown("**🏷️ Tags de Inteligência:**")
        for tag in p["tags_inteligencia"].split(","):
            st.markdown(f"`{tag.strip()}`", unsafe_allow_html=False)

    # Sub-seções
    sub = st.tabs(["📍 Endereços", "📞 Contatos", "🚗 Veículos", "🔗 Relacionamentos", "🧠 Perfil Comportamental"])

    with sub[0]:
        enderecos = listar_enderecos(p["id"])
        for e in enderecos:
            st.markdown(
                f"**{e['tipo']}:** {e.get('logradouro','')} {e.get('numero','')} {e.get('complemento','')} — "
                f"{e.get('bairro','')}, {e.get('cidade','')}/{e.get('estado','')}, CEP: {e.get('cep','')}"
            )
            if st.button("🗑️", key=f"del_end_{e['id']}"):
                excluir_endereco(e["id"])
                st.rerun()
        with st.form(f"form_end_{p['id']}"):
            c1, c2, c3 = st.columns(3)
            with c1:
                tipo_end = st.selectbox("Tipo", ["Residencial", "Comercial", "Outro"])
                logradouro = st.text_input("Logradouro")
                numero = st.text_input("Número")
            with c2:
                complemento = st.text_input("Complemento")
                bairro = st.text_input("Bairro")
                cidade = st.text_input("Cidade")
            with c3:
                estado = st.text_input("Estado (UF)")
                cep = st.text_input("CEP")
            if st.form_submit_button("➕ Adicionar Endereço"):
                criar_endereco(p["id"], tipo=tipo_end, logradouro=logradouro,
                                numero=numero, complemento=complemento, bairro=bairro,
                                cidade=cidade, estado=estado, cep=cep)
                st.rerun()

    with sub[1]:
        contatos = listar_contatos(p["id"])
        for c in contatos:
            col_c, col_del = st.columns([4, 1])
            with col_c:
                st.markdown(f"**{c['tipo']}:** {c['valor']} {'✅' if c['confirmado'] else ''}")
            with col_del:
                if st.button("🗑️", key=f"del_cont_{c['id']}"):
                    excluir_contato(c["id"])
                    st.rerun()
        with st.form(f"form_cont_{p['id']}"):
            cc1, cc2, cc3 = st.columns(3)
            with cc1:
                tipo_cont = st.selectbox("Tipo", ["Telefone", "E-mail", "WhatsApp", "Telegram", "Outros"])
            with cc2:
                valor_cont = st.text_input("Valor")
            with cc3:
                confirmado_cont = st.checkbox("Confirmado")
            if st.form_submit_button("➕ Adicionar Contato"):
                if valor_cont:
                    criar_contato(p["id"], tipo_cont, valor_cont, confirmado=int(confirmado_cont))
                    st.rerun()

    with sub[2]:
        veiculos = listar_veiculos(p["id"])
        for v in veiculos:
            col_v, col_del = st.columns([5, 1])
            with col_v:
                st.markdown(
                    f"**{v.get('tipo','Automóvel')}** — {v.get('marca','')} {v.get('modelo','')} "
                    f"{v.get('ano','')} · Placa: **{v.get('placa','—')}** · Cor: {v.get('cor','—')}"
                )
            with col_del:
                if st.button("🗑️", key=f"del_vei_{v['id']}"):
                    excluir_veiculo(v["id"])
                    st.rerun()
        with st.form(f"form_vei_{p['id']}"):
            cv1, cv2, cv3 = st.columns(3)
            with cv1:
                placa = st.text_input("Placa")
                marca = st.text_input("Marca")
            with cv2:
                modelo = st.text_input("Modelo")
                ano = st.number_input("Ano", min_value=1900, max_value=2030, value=2020)
            with cv3:
                cor = st.text_input("Cor")
                tipo_v = st.text_input("Tipo", value="Automóvel")
            if st.form_submit_button("➕ Adicionar Veículo"):
                criar_veiculo(p["id"], placa=placa or None, marca=marca or None,
                               modelo=modelo or None, ano=ano, cor=cor or None, tipo=tipo_v)
                st.rerun()

    with sub[3]:
        rels = listar_relacionamentos(caso_id)
        rels_pessoa = [r for r in rels if r["pessoa_a_id"] == p["id"] or r["pessoa_b_id"] == p["id"]]
        for r in rels_pessoa:
            outro = r["nome_b"] if r["pessoa_a_id"] == p["id"] else r["nome_a"]
            col_r, col_del = st.columns([5, 1])
            with col_r:
                st.markdown(f"**{r['tipo_relacao']}** ↔ {outro} [{r.get('forca','')}]")
            with col_del:
                if st.button("🗑️", key=f"del_rel_{p['id']}_{r['id']}"):
                    excluir_relacionamento(r["id"])
                    st.rerun()
        pessoas_caso = listar_pessoas(caso_id)
        outras = [pp for pp in pessoas_caso if pp["id"] != p["id"]]
        if outras:
            with st.form(f"form_rel_{p['id']}"):
                opcoes = {pp["nome_completo"]: pp["id"] for pp in outras}
                alvo = st.selectbox("Relacionar com", list(opcoes.keys()))
                tipo_rel = st.text_input("Tipo de Relação", placeholder="Ex: Sócio, Familiar, Cúmplice...")
                forca_rel = st.selectbox("Força", ["Confirmado", "Suspeito", "Possível"])
                descr_rel = st.text_area("Descrição", height=60)
                if st.form_submit_button("➕ Criar Relacionamento"):
                    if tipo_rel:
                        criar_relacionamento(caso_id, p["id"], opcoes[alvo],
                                              tipo_rel, forca=forca_rel,
                                              descricao=descr_rel or None)
                        st.rerun()

    with sub[4]:
        render_perfil(p["id"], p["nome_completo"])

    st.divider()
    col_ed, col_del = st.columns(2)
    with col_ed:
        if st.button("✏️ Editar Perfil", key=f"ed_p_{p['id']}"):
            st.session_state[f"editar_pessoa"] = p["id"]
            st.rerun()
    with col_del:
        if st.button("🗑️ Excluir Pessoa", key=f"del_p_{p['id']}"):
            excluir_pessoa(p["id"])
            st.success("Pessoa excluída.")
            st.rerun()

    if st.session_state.get("editar_pessoa") == p["id"]:
        st.markdown("#### ✏️ Editar Perfil")
        _form_pessoa(caso_id, p)


def _form_pessoa(caso_id, existente=None):
    d = existente or {}
    with st.form(f"form_pessoa_{d.get('id','novo')}_{caso_id}"):
        st.markdown("**Dados Pessoais**")
        col1, col2, col3 = st.columns(3)
        with col1:
            nome_completo = st.text_input("Nome Completo *", value=d.get("nome_completo", ""))
            nome_social = st.text_input("Nome Social / Apelido", value=d.get("nome_social", ""))
            apelidos = st.text_input("Outros Apelidos", value=d.get("apelidos", ""))
        with col2:
            cpf = st.text_input("CPF", value=d.get("cpf", ""))
            rg = st.text_input("RG", value=d.get("rg", ""))
            data_nasc = st.text_input("Data Nascimento (AAAA-MM-DD)", value=d.get("data_nascimento", ""))
        with col3:
            estado_civil = st.selectbox("Estado Civil",
                                         ["—", "Solteiro(a)", "Casado(a)", "Divorciado(a)", "Viúvo(a)", "União Estável"],
                                         index=0 if not d.get("estado_civil") else
                                         ["—", "Solteiro(a)", "Casado(a)", "Divorciado(a)", "Viúvo(a)", "União Estável"].index(
                                             d.get("estado_civil", "—")) if d.get("estado_civil") in
                                         ["—", "Solteiro(a)", "Casado(a)", "Divorciado(a)", "Viúvo(a)", "União Estável"] else 0)
            naturalidade = st.text_input("Naturalidade", value=d.get("naturalidade", ""))
            nivel_risco = st.selectbox("Nível de Risco", NIVEIS_RISCO,
                                        index=NIVEIS_RISCO.index(d.get("nivel_risco", "Indefinido"))
                                        if d.get("nivel_risco") in NIVEIS_RISCO else 0)

        st.markdown("**Profissional**")
        col4, col5 = st.columns(2)
        with col4:
            profissao = st.text_input("Profissão", value=d.get("profissao", ""))
            empresa = st.text_input("Empresa", value=d.get("empresa", ""))
            cargo = st.text_input("Cargo", value=d.get("cargo", ""))
        with col5:
            email = st.text_input("E-mail", value=d.get("email", ""))
            telefone = st.text_input("Telefone Principal", value=d.get("telefone", ""))

        st.markdown("**Redes Sociais**")
        col6, col7 = st.columns(2)
        with col6:
            instagram = st.text_input("Instagram URL", value=d.get("instagram", ""))
            facebook = st.text_input("Facebook URL", value=d.get("facebook", ""))
            twitter = st.text_input("Twitter/X URL", value=d.get("twitter", ""))
        with col7:
            linkedin = st.text_input("LinkedIn URL", value=d.get("linkedin", ""))
            tiktok = st.text_input("TikTok URL", value=d.get("tiktok", ""))
            outros_perfis = st.text_input("Outros Perfis", value=d.get("outros_perfis", ""))

        st.markdown("**Inteligência**")
        tags_intel = st.text_input("Tags de Inteligência (vírgula)",
                                    value=d.get("tags_inteligencia", ""),
                                    placeholder="golpista, exposto na mídia, rede social ativa")
        notas = st.text_area("Notas Investigativas", value=d.get("notas", ""), height=80)

        st.markdown("**⚖️ LGPD**")
        col_l1, col_l2 = st.columns(2)
        with col_l1:
            sens = st.selectbox("Sensibilidade", ["Normal", "Sensível", "Crítico"],
                                index=["Normal", "Sensível", "Crítico"].index(
                                    d.get("sensibilidade_lgpd", "Normal")))
        with col_l2:
            retencao = st.number_input("Retenção (dias)", min_value=30, max_value=9999,
                                        value=d.get("prazo_retencao_dias", 1825))

        submitted = st.form_submit_button("💾 Salvar Pessoa", use_container_width=True)
        if submitted:
            if not nome_completo:
                st.error("Nome completo é obrigatório.")
                return
            dados = dict(
                nome_completo=nome_completo, nome_social=nome_social or None,
                apelidos=apelidos or None, cpf=cpf or None, rg=rg or None,
                data_nascimento=data_nasc or None,
                estado_civil=None if estado_civil == "—" else estado_civil,
                naturalidade=naturalidade or None, nivel_risco=nivel_risco,
                profissao=profissao or None, empresa=empresa or None, cargo=cargo or None,
                email=email or None, telefone=telefone or None,
                instagram=instagram or None, facebook=facebook or None,
                twitter=twitter or None, linkedin=linkedin or None,
                tiktok=tiktok or None, outros_perfis=outros_perfis or None,
                tags_inteligencia=tags_intel or None, notas=notas or None,
                sensibilidade_lgpd=sens, prazo_retencao_dias=retencao
            )
            if existente:
                atualizar_pessoa(existente["id"], **dados)
                st.session_state.pop("editar_pessoa", None)
                st.success("✅ Pessoa atualizada!")
            else:
                criar_pessoa(caso_id=caso_id, **dados)
                st.success("✅ Pessoa criada!")
            st.rerun()
