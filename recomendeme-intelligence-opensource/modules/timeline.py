"""
RecomendeMe Intelligence - Timeline de Evidências
Feed cronológico de notas, uploads, fontes OSINT e registros por caso.
"""

import streamlit as st
import os
from datetime import datetime
from db.database import (
    listar_casos, listar_pessoas,
    criar_evidencia, listar_evidencias, excluir_evidencia,
    listar_fontes_osint
)

UPLOADS_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "assets", "uploads")

TIPO_ICON = {
    "Nota": "📝", "Upload": "📎", "OSINT": "🌐",
    "Relatório": "📄", "Foto": "📷", "Vídeo": "🎬",
    "Áudio": "🎙️", "Documento": "🗂️", "Outros": "📌"
}

REL_COLOR = {
    "Baixa": "#64748B", "Normal": "#3B82F6",
    "Alta": "#F59E0B", "Crítica": "#EF4444"
}


def render():
    st.markdown(
        '<h1 style="color:#00BFFF;letter-spacing:2px;">⏱️ TIMELINE DE EVIDÊNCIAS</h1>',
        unsafe_allow_html=True
    )
    st.divider()

    casos = listar_casos()
    if not casos:
        st.warning("Crie um caso antes de usar a timeline.")
        return

    caso_opcoes = {f"[{c.get('numero_caso','#'+str(c['id']))}] {c['titulo']}": c["id"] for c in casos}
    caso_sel = st.selectbox("📁 Selecionar Caso", list(caso_opcoes.keys()))
    caso_id = caso_opcoes[caso_sel]

    pessoas = listar_pessoas(caso_id)
    pessoa_opcoes = {"— Todas / Nenhuma —": None}
    pessoa_opcoes.update({p["nome_completo"]: p["id"] for p in pessoas})

    col_f1, col_f2 = st.columns(2)
    with col_f1:
        filtro_tipo = st.selectbox("Filtrar por Tipo", ["Todos"] + list(TIPO_ICON.keys()))
    with col_f2:
        filtro_rel = st.selectbox("Relevância mínima", ["Todas", "Normal", "Alta", "Crítica"])

    aba = st.tabs(["📋 Timeline", "➕ Novo Registro"])

    with aba[0]:
        evidencias = listar_evidencias(caso_id)
        fontes_osint = listar_fontes_osint(caso_id=caso_id)

        timeline = []
        for e in evidencias:
            timeline.append({
                "origem": "evidencia",
                "id": e["id"],
                "data": e.get("data_ocorrencia", e.get("created_at", "")),
                "tipo": e.get("tipo", "Nota"),
                "titulo": e.get("titulo", ""),
                "descricao": e.get("descricao", ""),
                "relevancia": e.get("relevancia", "Normal"),
                "verificado": e.get("verificado", 0),
                "tags": e.get("tags", ""),
                "arquivo_path": e.get("arquivo_path", ""),
                "nome_pessoa": e.get("nome_pessoa", "")
            })
        for f in fontes_osint:
            timeline.append({
                "origem": "osint",
                "id": f["id"],
                "data": f.get("data_captura", f.get("created_at", "")),
                "tipo": "OSINT",
                "titulo": f.get("titulo", ""),
                "descricao": f.get("descricao_resumo", ""),
                "relevancia": "Alta" if f.get("relevante") else "Normal",
                "verificado": f.get("verificado", 0),
                "tags": f.get("tags", ""),
                "arquivo_path": "",
                "nome_pessoa": f.get("nome_pessoa", ""),
                "url": f.get("url", ""),
                "tipo_fonte": f.get("tipo_fonte", "")
            })

        # Ordenar por data
        timeline.sort(key=lambda x: x["data"] or "", reverse=True)

        # Filtros
        if filtro_tipo != "Todos":
            timeline = [t for t in timeline if t["tipo"] == filtro_tipo]
        if filtro_rel != "Todas":
            niveis = {"Normal": ["Normal", "Alta", "Crítica"],
                      "Alta": ["Alta", "Crítica"],
                      "Crítica": ["Crítica"]}
            timeline = [t for t in timeline if t["relevancia"] in niveis.get(filtro_rel, [])]

        if not timeline:
            st.info("Nenhum registro encontrado para este caso.")
        else:
            st.markdown(f"**{len(timeline)} registro(s) na timeline**")
            for item in timeline:
                _card_timeline(item)

    with aba[1]:
        _form_evidencia(caso_id, pessoa_opcoes)


def _card_timeline(item):
    icon = TIPO_ICON.get(item["tipo"], "📌")
    rel_cor = REL_COLOR.get(item["relevancia"], "#3B82F6")
    data_str = item["data"][:16] if item["data"] else "—"

    with st.container():
        col_icon, col_main, col_meta = st.columns([1, 6, 2])
        with col_icon:
            st.markdown(f"<div style='font-size:28px;text-align:center;margin-top:8px'>{icon}</div>",
                         unsafe_allow_html=True)
            st.markdown(
                f"<div style='width:4px;height:60px;background:{rel_cor};margin:auto;border-radius:2px'></div>",
                unsafe_allow_html=True
            )
        with col_main:
            titulo = item["titulo"]
            url = item.get("url", "")
            if url:
                st.markdown(f"**[{titulo}]({url})**")
            else:
                st.markdown(f"**{titulo}**")
            if item.get("descricao"):
                st.markdown(f"_{item['descricao']}_")
            if item.get("tags"):
                for tag in item["tags"].split(","):
                    st.markdown(f"`{tag.strip()}`", unsafe_allow_html=False)
            if item.get("arquivo_path") and os.path.exists(item["arquivo_path"]):
                ext = os.path.splitext(item["arquivo_path"])[1].lower()
                if ext in [".png", ".jpg", ".jpeg", ".webp"]:
                    st.image(item["arquivo_path"], width=300)
                else:
                    with open(item["arquivo_path"], "rb") as f:
                        st.download_button("📥 Baixar anexo", f.read(),
                                            file_name=os.path.basename(item["arquivo_path"]),
                                            key=f"dl_tl_{item['id']}_{item['origem']}")
        with col_meta:
            st.caption(f"🕐 {data_str}")
            st.caption(f"👤 {item.get('nome_pessoa','—')}")
            st.markdown(
                f"<span style='color:{rel_cor};font-size:12px;font-weight:bold'>{item['relevancia']}</span>",
                unsafe_allow_html=True
            )
            if item.get("verificado"):
                st.markdown("✅ Verificado")
            if item["origem"] == "evidencia":
                if st.button("🗑️", key=f"del_tl_{item['id']}"):
                    excluir_evidencia(item["id"])
                    st.rerun()
    st.divider()


def _form_evidencia(caso_id, pessoa_opcoes):
    with st.form("form_timeline"):
        col1, col2 = st.columns(2)
        with col1:
            titulo = st.text_input("Título *")
            tipo = st.selectbox("Tipo de Registro", list(TIPO_ICON.keys()))
            relevancia = st.selectbox("Relevância", ["Baixa", "Normal", "Alta", "Crítica"], index=1)
        with col2:
            pessoa_sel = st.selectbox("Pessoa Relacionada", list(pessoa_opcoes.keys()))
            data_occ = st.text_input("Data/Hora da Ocorrência (AAAA-MM-DD HH:MM)",
                                      value=datetime.now().strftime("%Y-%m-%d %H:%M"))
            verificado = st.checkbox("Verificado")

        descricao = st.text_area("Descrição / Observações", height=100)
        tags = st.text_input("Tags (vírgula)")
        arquivo = st.file_uploader("Anexo / Arquivo", type=["pdf", "png", "jpg", "jpeg", "mp4", "mp3", "docx", "xlsx"])

        submitted = st.form_submit_button("💾 Salvar Registro", use_container_width=True)
        if submitted:
            if not titulo:
                st.error("Título obrigatório.")
                return
            arquivo_path = None
            if arquivo:
                os.makedirs(UPLOADS_DIR, exist_ok=True)
                arquivo_path = os.path.join(UPLOADS_DIR, f"{caso_id}_{arquivo.name}")
                with open(arquivo_path, "wb") as af:
                    af.write(arquivo.read())

            criar_evidencia(
                caso_id=caso_id,
                titulo=titulo,
                tipo=tipo,
                descricao=descricao or None,
                pessoa_id=pessoa_opcoes[pessoa_sel],
                data_ocorrencia=data_occ,
                relevancia=relevancia,
                verificado=int(verificado),
                tags=tags or None,
                arquivo_path=arquivo_path
            )
            st.success("✅ Registro adicionado à timeline!")
            st.rerun()
