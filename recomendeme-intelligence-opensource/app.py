"""
RecomendeMe Intelligence - Case OSINT
Sistema profissional de Case Management + Inteligência OSINT para investigadores.

Módulos:
  - Dashboard: Visão executiva
  - Casos: Gestão de casos investigativos
  - Pessoas: Perfilamento rico
  - OSINT: Fontes e links de inteligência aberta
  - Timeline: Feed cronológico de evidências
  - Inteligência: Busca global e análise histórica
  - Grafo: Rede de relacionamentos
  - LGPD: Controle de sensibilidade e retenção
  - Exportar PDF: Relatório completo em PDF

Preparado para futura integração com IA (resumo automático de fontes OSINT).
"""

import streamlit as st
from db.database import init_db

# ---- Inicialização ----
st.set_page_config(
    page_title="RecomendeMe Intelligence",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Inicializar banco
init_db()

# ---- CSS Global ----
st.markdown("""
<style>
    .stApp { background-color: #0a0a0f; }
    section[data-testid="stSidebar"] {
        background-color: #060610;
        border-right: 1px solid #1E293B;
    }
    .stButton > button {
        border: 1px solid #1E293B;
        border-radius: 4px;
        color: #94A3B8;
        background: transparent;
        transition: all 0.2s;
    }
    .stButton > button:hover {
        border-color: #00BFFF;
        color: #00BFFF;
        background: #00BFFF11;
    }
    .streamlit-expanderHeader {
        background-color: #111827 !important;
        border: 1px solid #1E293B !important;
    }
    hr { border-color: #1E293B !important; }
    [data-testid="stMetricValue"] {
        color: #00BFFF !important;
        font-weight: bold;
    }
    ::-webkit-scrollbar { width: 6px; }
    ::-webkit-scrollbar-track { background: #0a0a0f; }
    ::-webkit-scrollbar-thumb { background: #1E293B; border-radius: 3px; }
    ::-webkit-scrollbar-thumb:hover { background: #00BFFF55; }
</style>
""", unsafe_allow_html=True)

# ---- Estado de sessão ----
if "pagina_atual" not in st.session_state:
    st.session_state["pagina_atual"] = "dashboard"

# ---- Sidebar ----
MENU = {
    "⚡  Dashboard": "dashboard",
    "📁  Casos": "casos",
    "👤  Pessoas": "pessoas",
    "🌐  Fontes OSINT": "fontes_osint",
    "⏱️  Timeline": "timeline",
    "🧠  Inteligência": "inteligencia",
    "🕸️  Grafo": "grafo",
    "📇  Contatos": "contatos_caso",
    "⚖️  LGPD": "lgpd",
    "📄  Exportar PDF": "exportar",
}

with st.sidebar:
    st.markdown("""
    <div style="text-align:center;padding:12px 0 8px 0">
        <div style="font-size:32px">⚡</div>
        <div style="color:#00BFFF;font-weight:bold;font-size:14px;letter-spacing:3px">RECOMENDEME</div>
        <div style="color:#334155;font-size:9px;letter-spacing:4px;margin-top:2px">INTELLIGENCE</div>
    </div>
    """, unsafe_allow_html=True)
    st.divider()

    pagina_atual = st.session_state["pagina_atual"]
    for label, key in MENU.items():
        btn_type = "primary" if pagina_atual == key else "secondary"
        if st.button(label, key=f"nav_{key}", use_container_width=True, type=btn_type):
            st.session_state["pagina_atual"] = key
            st.rerun()

    st.divider()
    st.markdown(
        '<div style="color:#1E293B;font-size:9px;text-align:center">'
        'v1.0 · RecomendeMe Intelligence<br>'
        'CONFIDENCIAL · USO RESTRITO'
        '</div>',
        unsafe_allow_html=True
    )

# ---- Roteamento ----
pagina = st.session_state["pagina_atual"]

if pagina == "dashboard":
    from modules.dashboard import render
    render()

elif pagina == "casos":
    from modules.casos import render
    render()

elif pagina == "pessoas":
    from modules.pessoas import render
    render()

elif pagina == "fontes_osint":
    from modules.fontes_osint import render
    render()

elif pagina == "timeline":
    from modules.timeline import render
    render()

elif pagina == "inteligencia":
    from modules.inteligencia import render
    render()

elif pagina == "grafo":
    from modules.grafo import render
    render()

elif pagina == "contatos_caso":
    from modules.contatos_caso import render
    render()

elif pagina == "lgpd":
    from modules.lgpd import render
    render()

elif pagina == "exportar":
    import os
    from db.database import listar_casos, listar_pessoas, listar_evidencias, listar_fontes_osint
    from utils.pdf_export import gerar_pdf_caso

    st.markdown(
        '<h1 style="color:#00BFFF;letter-spacing:2px;">📄 EXPORTAR RELATÓRIO PDF</h1>',
        unsafe_allow_html=True
    )
    st.divider()

    casos = listar_casos()
    if not casos:
        st.warning("Nenhum caso disponível para exportação. Crie um caso primeiro.")
    else:
        caso_opcoes = {
            f"[{c.get('numero_caso','#'+str(c['id']))}] {c['titulo']}": c["id"]
            for c in casos
        }
        caso_sel = st.selectbox("📁 Selecionar Caso", list(caso_opcoes.keys()))
        caso_id = caso_opcoes[caso_sel]
        caso_info = next(c for c in casos if c["id"] == caso_id)

        st.markdown("#### Prévia do Conteúdo")
        col1, col2, col3 = st.columns(3)
        col1.metric("👤 Pessoas", len(listar_pessoas(caso_id)))
        col2.metric("📝 Evidências", len(listar_evidencias(caso_id)))
        col3.metric("🌐 Fontes OSINT", len(listar_fontes_osint(caso_id=caso_id)))

        st.info(
            "O PDF inclui: capa profissional, sumário do caso, perfis completos das pessoas "
            "(endereços, contatos, veículos), mapa de relacionamentos, timeline de evidências, "
            "todas as fontes OSINT com links e registros de inteligência histórica."
        )

        if st.button("📄 Gerar Relatório PDF", type="primary", use_container_width=True):
            with st.spinner("Gerando relatório PDF..."):
                try:
                    caminho = gerar_pdf_caso(caso_id)
                    with open(caminho, "rb") as f:
                        pdf_bytes = f.read()
                    nome = f"OSINT_{caso_info['titulo'][:30].replace(' ','_')}.pdf"
                    st.success("✅ Relatório gerado com sucesso!")
                    st.download_button(
                        label="⬇️ Baixar PDF",
                        data=pdf_bytes,
                        file_name=nome,
                        mime="application/pdf",
                        use_container_width=True
                    )
                except Exception as e:
                    st.error(f"Erro ao gerar PDF: {e}")
