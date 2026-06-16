"""
RecomendeMe Intelligence - Contatos do Caso
Rede de apoio investigativo: jornalistas, detetives, policiais, fontes, procuradores, etc.
"""

import streamlit as st
from datetime import date
from db.database import (
    listar_casos,
    criar_contato_caso, listar_contatos_caso,
    atualizar_contato_caso, excluir_contato_caso,
)

CATEGORIAS = [
    "Jornalista", "Investigador", "Detetive", "Policial",
    "Procurador", "Promotor", "Advogado", "Perito",
    "Fonte Anônima", "Informante", "Colaborador", "Outros"
]

CAT_ICON = {
    "Jornalista":     "📰",
    "Investigador":   "🔍",
    "Detetive":       "🕵️",
    "Policial":       "👮",
    "Procurador":     "⚖️",
    "Promotor":       "🏛️",
    "Advogado":       "📜",
    "Perito":         "🧪",
    "Fonte Anônima":  "🎭",
    "Informante":     "🤫",
    "Colaborador":    "🤝",
    "Outros":         "👤",
}

CONF_COLOR = {
    "Alto":         "#22C55E",
    "Médio":        "#F59E0B",
    "Baixo":        "#EF4444",
    "Desconhecido": "#64748B",
}

DISP_COLOR = {
    "Disponível":             "#22C55E",
    "Contatar com Cautela":   "#F59E0B",
    "Indisponível":           "#EF4444",
}


def _badge(texto: str, cor: str) -> str:
    return (
        f'<span style="background:{cor}22;color:{cor};border:1px solid {cor}55;'
        f'border-radius:4px;padding:2px 8px;font-size:11px;font-weight:600">'
        f'{texto}</span>'
    )


def _card_contato(c: dict, caso_id: int):
    cat   = c.get("categoria", "Outros")
    icon  = CAT_ICON.get(cat, "👤")
    conf  = c.get("nivel_confianca", "Médio")
    disp  = c.get("disponibilidade", "Disponível")
    nome  = c.get("nome", "—")
    org   = c.get("organizacao") or ""
    cargo = c.get("cargo") or ""

    header_right = (
        _badge(conf, CONF_COLOR.get(conf, "#64748B")) + " &nbsp; " +
        _badge(disp, DISP_COLOR.get(disp, "#64748B"))
    )

    with st.container():
        st.markdown(f"""
        <div style="background:#111827;border:1px solid #1E293B;border-radius:8px;
                    padding:14px 18px;margin-bottom:10px;">
            <div style="display:flex;justify-content:space-between;align-items:flex-start;flex-wrap:wrap;gap:6px">
                <div>
                    <span style="font-size:20px">{icon}</span>
                    <span style="color:#E2E8F0;font-weight:700;font-size:15px;margin-left:8px">{nome}</span>
                    <span style="color:#64748B;font-size:11px;margin-left:6px">[{cat}]</span>
                </div>
                <div>{header_right}</div>
            </div>
            {"<div style='color:#94A3B8;font-size:12px;margin-top:4px'>" + cargo + (" &nbsp;·&nbsp; " if cargo and org else "") + f"<span style='color:#00BFFF'>{org}</span></div>" if cargo or org else ""}
        </div>
        """, unsafe_allow_html=True)

        # Detalhes
        with st.expander("Ver detalhes / Editar / Excluir"):
            cols = st.columns(2)
            with cols[0]:
                st.markdown("**Canais de Contato**")
                fone = c.get("telefone") or ""
                mail = c.get("email") or ""
                wapp = c.get("whatsapp") or ""
                tele = c.get("telegram") or ""
                pref = c.get("forma_contato_pref") or ""
                ult  = c.get("ultima_ativacao") or ""
                if fone: st.markdown(f"📞 `{fone}`")
                if mail: st.markdown(f"✉️ `{mail}`")
                if wapp: st.markdown(f"💬 WhatsApp: `{wapp}`")
                if tele: st.markdown(f"✈️ Telegram: `{tele}`")
                if pref: st.markdown(f"🔵 Preferência: **{pref}**")
                if ult:  st.markdown(f"🕐 Última ativação: `{ult}`")
                if not any([fone, mail, wapp, tele]):
                    st.caption("Nenhum contato cadastrado.")

            with cols[1]:
                tags = c.get("tags") or ""
                notas = c.get("notas") or ""
                if tags:
                    st.markdown("**Tags**")
                    for t in [x.strip() for x in tags.split(",") if x.strip()]:
                        st.markdown(
                            f'<span style="background:#00BFFF22;color:#00BFFF;'
                            f'border:1px solid #00BFFF44;border-radius:3px;'
                            f'padding:1px 7px;font-size:11px;margin-right:4px">{t}</span>',
                            unsafe_allow_html=True
                        )
                if notas:
                    st.markdown("**Notas**")
                    st.markdown(
                        f'<div style="background:#0D1117;border-left:3px solid #00BFFF;'
                        f'padding:8px 12px;border-radius:0 4px 4px 0;color:#94A3B8;'
                        f'font-size:12px;white-space:pre-wrap">{notas}</div>',
                        unsafe_allow_html=True
                    )

            st.divider()
            _form_editar(c)

            if st.button("🗑️ Excluir contato", key=f"del_cc_{c['id']}", type="secondary"):
                excluir_contato_caso(c["id"])
                st.success("Contato excluído.")
                st.rerun()


def _form_editar(c: dict):
    with st.form(key=f"edit_cc_{c['id']}"):
        st.markdown("**✏️ Editar Contato**")
        c1, c2, c3 = st.columns(3)
        nome      = c1.text_input("Nome",         value=c.get("nome") or "")
        cat       = c2.selectbox("Categoria",     CATEGORIAS,
                                  index=CATEGORIAS.index(c["categoria"]) if c.get("categoria") in CATEGORIAS else 0)
        org       = c3.text_input("Organização",  value=c.get("organizacao") or "")

        c4, c5, c6 = st.columns(3)
        cargo     = c4.text_input("Cargo",        value=c.get("cargo") or "")
        conf      = c5.selectbox("Confiança",     ["Alto", "Médio", "Baixo", "Desconhecido"],
                                  index=["Alto","Médio","Baixo","Desconhecido"].index(c.get("nivel_confianca","Médio")))
        disp      = c6.selectbox("Disponibilidade", ["Disponível","Contatar com Cautela","Indisponível"],
                                  index=["Disponível","Contatar com Cautela","Indisponível"].index(c.get("disponibilidade","Disponível")))

        c7, c8, c9, c10 = st.columns(4)
        fone  = c7.text_input("Telefone",   value=c.get("telefone") or "")
        mail  = c8.text_input("E-mail",     value=c.get("email") or "")
        wapp  = c9.text_input("WhatsApp",   value=c.get("whatsapp") or "")
        tele  = c10.text_input("Telegram",  value=c.get("telegram") or "")

        c11, c12, c13 = st.columns(3)
        pref  = c11.text_input("Canal preferido",    value=c.get("forma_contato_pref") or "")
        ult   = c12.text_input("Última ativação (data)", value=c.get("ultima_ativacao") or "")
        tags  = c13.text_input("Tags (vírgula)",     value=c.get("tags") or "")

        notas = st.text_area("Notas / Observações", value=c.get("notas") or "", height=80)

        if st.form_submit_button("💾 Salvar alterações", type="primary", use_container_width=True):
            if nome.strip():
                atualizar_contato_caso(
                    c["id"],
                    nome=nome.strip(), categoria=cat, organizacao=org.strip(),
                    cargo=cargo.strip(), nivel_confianca=conf, disponibilidade=disp,
                    telefone=fone.strip(), email=mail.strip(),
                    whatsapp=wapp.strip(), telegram=tele.strip(),
                    forma_contato_pref=pref.strip(),
                    ultima_ativacao=ult.strip() or None,
                    notas=notas.strip(), tags=tags.strip()
                )
                st.success("Contato atualizado.")
                st.rerun()
            else:
                st.error("Nome é obrigatório.")


def render():
    st.markdown(
        '<h1 style="color:#00BFFF;letter-spacing:2px;">📇 CONTATOS DO CASO</h1>',
        unsafe_allow_html=True
    )
    st.divider()

    casos = listar_casos()
    if not casos:
        st.warning("Crie um caso antes de adicionar contatos.")
        return

    caso_opcoes = {
        f"[{c.get('numero_caso','#'+str(c['id']))}] {c['titulo']}": c["id"]
        for c in casos
    }

    # ── Filtros ──
    col_cs, col_busca = st.columns([2, 2])
    with col_cs:
        caso_sel = st.selectbox("📁 Caso", list(caso_opcoes.keys()), key="cc_caso")
    with col_busca:
        busca = st.text_input("🔎 Buscar por nome, organização ou tag", key="cc_busca")

    caso_id = caso_opcoes[caso_sel]

    col_cat, col_conf, col_disp = st.columns(3)
    with col_cat:
        filtro_cat  = st.selectbox("Categoria",       ["Todas"] + CATEGORIAS, key="cc_cat")
    with col_conf:
        filtro_conf = st.selectbox("Nível de Confiança", ["Todos", "Alto", "Médio", "Baixo", "Desconhecido"], key="cc_conf")
    with col_disp:
        filtro_disp = st.selectbox("Disponibilidade", ["Todas", "Disponível", "Contatar com Cautela", "Indisponível"], key="cc_disp")

    # ── Abas ──
    aba = st.tabs(["📋 Contatos Cadastrados", "➕ Novo Contato"])

    # ─────────────────────────────────────────
    with aba[0]:
        contatos = listar_contatos_caso(
            caso_id=caso_id,
            categoria=filtro_cat if filtro_cat != "Todas" else None,
            nivel_confianca=filtro_conf if filtro_conf != "Todos" else None,
            disponibilidade=filtro_disp if filtro_disp != "Todas" else None,
            busca=busca.strip() if busca.strip() else None,
        )

        if not contatos:
            st.info("Nenhum contato encontrado. Use a aba **➕ Novo Contato** para adicionar.")
        else:
            # métricas rápidas
            m1, m2, m3, m4 = st.columns(4)
            m1.metric("Total", len(contatos))
            m2.metric("Alta Confiança",  sum(1 for x in contatos if x.get("nivel_confianca") == "Alto"))
            m3.metric("Disponíveis",     sum(1 for x in contatos if x.get("disponibilidade") == "Disponível"))
            m4.metric("Categorias",      len({x.get("categoria") for x in contatos}))
            st.divider()

            # agrupa por categoria
            grupos: dict = {}
            for c in contatos:
                grupos.setdefault(c.get("categoria", "Outros"), []).append(c)

            for cat, itens in sorted(grupos.items()):
                st.markdown(
                    f'<div style="color:#00BFFF;font-weight:700;font-size:13px;'
                    f'letter-spacing:1px;margin:12px 0 6px 0">'
                    f'{CAT_ICON.get(cat,"👤")} {cat.upper()} ({len(itens)})</div>',
                    unsafe_allow_html=True
                )
                for c in itens:
                    _card_contato(c, caso_id)

    # ─────────────────────────────────────────
    with aba[1]:
        with st.form("form_novo_contato", clear_on_submit=True):
            st.markdown("#### Novo Contato")

            c1, c2, c3 = st.columns(3)
            nome  = c1.text_input("Nome *")
            cat   = c2.selectbox("Categoria *", CATEGORIAS)
            org   = c3.text_input("Organização / Veículo / Delegacia")

            c4, c5, c6 = st.columns(3)
            cargo = c4.text_input("Cargo / Função")
            conf  = c5.selectbox("Nível de Confiança", ["Médio", "Alto", "Baixo", "Desconhecido"])
            disp  = c6.selectbox("Disponibilidade",    ["Disponível", "Contatar com Cautela", "Indisponível"])

            st.markdown("**Canais de Contato**")
            c7, c8, c9, c10 = st.columns(4)
            fone  = c7.text_input("Telefone")
            mail  = c8.text_input("E-mail")
            wapp  = c9.text_input("WhatsApp")
            tele  = c10.text_input("Telegram")

            c11, c12, c13 = st.columns(3)
            pref  = c11.text_input("Canal preferido (ex: WhatsApp)")
            ult   = c12.text_input("Última ativação (AAAA-MM-DD)")
            tags  = c13.text_input("Tags (vírgula) — ex: federal,sp,confiável")

            notas = st.text_area("Notas / Observações", height=80,
                                  placeholder="Contexto de como esse contato foi obtido, cuidados especiais, etc.")

            submitted = st.form_submit_button("💾 Salvar Contato", type="primary", use_container_width=True)
            if submitted:
                if not nome.strip():
                    st.error("Nome é obrigatório.")
                else:
                    criar_contato_caso(
                        caso_id=caso_id, categoria=cat,
                        nome=nome.strip(), organizacao=org.strip() or None,
                        cargo=cargo.strip() or None,
                        telefone=fone.strip() or None, email=mail.strip() or None,
                        whatsapp=wapp.strip() or None, telegram=tele.strip() or None,
                        nivel_confianca=conf, disponibilidade=disp,
                        forma_contato_pref=pref.strip() or None,
                        ultima_ativacao=ult.strip() or None,
                        notas=notas.strip() or None,
                        tags=tags.strip() or None
                    )
                    st.success(f"✅ Contato **{nome.strip()}** adicionado com sucesso!")
                    st.rerun()
