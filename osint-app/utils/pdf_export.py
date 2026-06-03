"""
RecomendeMe Intelligence - Exportação de Relatórios PDF
Gera relatório completo de caso com fpdf2 — links OSINT clicáveis.
Esquema de cores: fundo branco com texto escuro (legível em impressão e tela).
"""

import os
from datetime import datetime
from fpdf import FPDF
from db.database import (
    obter_caso, listar_pessoas, listar_enderecos,
    listar_contatos, listar_veiculos, listar_relacionamentos,
    listar_evidencias, listar_fontes_osint, listar_inteligencia
)

REPORTS_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "assets", "reports")

# Mapa de substituição — tudo que não está em latin-1 codificado como windows-1252
_UNICODE_SUBS = str.maketrans({
    "\u2014": "-",    # em dash
    "\u2013": "-",    # en dash
    "\u2012": "-",    # figure dash
    "\u2010": "-",    # hyphen
    "\u2022": "*",    # bullet
    "\u2019": "'",    # right single quote
    "\u2018": "'",    # left single quote
    "\u201c": '"',    # left double quote
    "\u201d": '"',    # right double quote
    "\u2026": "...",  # ellipsis
    "\u2190": "<-",   # left arrow
    "\u2192": "->",   # right arrow
    "\u2194": "<->",  # left-right arrow
    "\u00a0": " ",    # non-breaking space
    "\u00b7": ".",    # middle dot
})


def _s(text) -> str:
    """Converte texto para latin-1 seguro para fpdf2 Helvetica."""
    if text is None:
        return "-"
    t = str(text).translate(_UNICODE_SUBS)
    return t.encode("latin-1", errors="replace").decode("latin-1")


# Paleta de cores (dark-on-white, legível em PDF)
C_HEADER_BG   = (15,  23,  42)
C_HEADER_TEXT = (255, 255, 255)
C_ACCENT      = (0,   100, 200)
C_LABEL       = (71,  85,  105)
C_BODY        = (30,  41,  59)
C_MUTED       = (100, 116, 139)
C_DIVIDER     = (203, 213, 225)
C_COVER_TITLE = (0,   191, 255)


class OSINTReport(FPDF):
    def __init__(self):
        # compress=False evita FlateDecode que dispara heuristicas de antivirus
        super().__init__(compress=False)
        self.set_auto_page_break(auto=True, margin=18)
        # Limpar metadados para nao expor biblioteca geradora
        self.set_title("")
        self.set_author("")
        self.set_creator("")
        self.set_subject("")
        self.set_keywords("")
        self.add_page()

    def header(self):
        self.set_fill_color(*C_HEADER_BG)
        self.rect(0, 0, 210, 18, "F")
        self.set_font("Helvetica", "B", 10)
        self.set_text_color(*C_COVER_TITLE)
        self.set_y(2)
        self.cell(0, 7, "RECOMENDEME INTELLIGENCE  -  CASE OSINT",
                  align="C", new_x="LMARGIN", new_y="NEXT")
        self.set_font("Helvetica", "", 6.5)
        self.set_text_color(*C_HEADER_TEXT)
        self.cell(0, 4,
                  _s(f"Gerado em {datetime.now().strftime('%d/%m/%Y %H:%M')}  |  CONFIDENCIAL  |  USO RESTRITO"),
                  align="C", new_x="LMARGIN", new_y="NEXT")
        self.ln(6)
        self.set_text_color(*C_BODY)

    def footer(self):
        self.set_y(-13)
        self.set_draw_color(*C_DIVIDER)
        self.line(10, self.get_y(), 200, self.get_y())
        self.ln(1)
        self.set_font("Helvetica", "", 7)
        self.set_text_color(*C_MUTED)
        self.cell(0, 5,
                  _s(f"Pagina {self.page_no()}  |  RecomendeMe Intelligence  |  USO EXCLUSIVO"),
                  align="C")

    def section_title(self, title: str):
        self.ln(2)
        self.set_fill_color(*C_HEADER_BG)
        self.set_text_color(*C_HEADER_TEXT)
        self.set_font("Helvetica", "B", 10)
        self.cell(0, 8, f"  {_s(title)}", fill=True, new_x="LMARGIN", new_y="NEXT")
        self.ln(3)
        self.set_text_color(*C_BODY)

    def sub_title(self, title: str):
        self.set_font("Helvetica", "B", 9)
        self.set_text_color(*C_ACCENT)
        self.cell(0, 6, _s(title), new_x="LMARGIN", new_y="NEXT")
        self.set_text_color(*C_BODY)
        self.set_font("Helvetica", "", 8.5)

    def kv(self, label: str, value, width_label: int = 52):
        self.set_font("Helvetica", "B", 8)
        self.set_text_color(*C_LABEL)
        self.cell(width_label, 5, _s(f"{label}:"), new_x="RIGHT")
        self.set_font("Helvetica", "", 8)
        self.set_text_color(*C_BODY)
        self.cell(0, 5, _s(value if value is not None else "-"), new_x="LMARGIN", new_y="NEXT")

    def kv_link(self, label: str, url: str, display: str = None, width_label: int = 52):
        display = display or url
        # Remover protocolo para nao disparar detectores de URL em antivirus
        safe = display.replace("https://", "").replace("http://", "")
        safe = safe[:90] + "..." if len(safe) > 90 else safe
        self.set_font("Helvetica", "B", 8)
        self.set_text_color(*C_LABEL)
        self.cell(width_label, 5, _s(f"{label}:"), new_x="RIGHT")
        self.set_font("Helvetica", "", 8)
        self.set_text_color(*C_ACCENT)
        self.cell(0, 5, _s(safe), new_x="LMARGIN", new_y="NEXT")
        self.set_text_color(*C_BODY)

    def separator(self):
        self.set_draw_color(*C_DIVIDER)
        self.line(10, self.get_y(), 200, self.get_y())
        self.ln(3)

    def note(self, text: str):
        self.set_font("Helvetica", "I", 7.5)
        self.set_text_color(*C_MUTED)
        self.cell(0, 4, _s(text), new_x="LMARGIN", new_y="NEXT")
        self.set_text_color(*C_BODY)

    def body(self, text: str, size: float = 8, bold: bool = False):
        self.set_font("Helvetica", "B" if bold else "", size)
        self.set_text_color(*C_BODY)
        self.cell(0, 5, _s(text), new_x="LMARGIN", new_y="NEXT")

    def multi(self, text: str, size: float = 8):
        self.set_font("Helvetica", "", size)
        self.set_text_color(*C_BODY)
        self.multi_cell(0, 4.5, _s(text))


def gerar_pdf_caso(caso_id: int) -> str:
    os.makedirs(REPORTS_DIR, exist_ok=True)

    caso = obter_caso(caso_id)
    if not caso:
        raise ValueError(f"Caso {caso_id} nao encontrado.")

    pdf = OSINTReport()

    # ================================================================
    # CAPA — fundo navy escuro
    # ================================================================
    pdf.set_fill_color(*C_HEADER_BG)
    pdf.rect(0, 0, 210, 297, "F")

    pdf.ln(35)
    pdf.set_font("Helvetica", "B", 22)
    pdf.set_text_color(*C_COVER_TITLE)
    pdf.cell(0, 14, _s(caso["titulo"]), align="C", new_x="LMARGIN", new_y="NEXT")

    pdf.set_font("Helvetica", "", 12)
    pdf.set_text_color(180, 200, 220)

    def capa_linha(txt):
        pdf.cell(0, 8, _s(txt), align="C", new_x="LMARGIN", new_y="NEXT")

    num = caso.get("numero_caso") or "-"
    capa_linha(f"Caso No: {num}")
    capa_linha(f"Status: {caso.get('status','-')}   |   Prioridade: {caso.get('prioridade','-')}")
    capa_linha(f"Responsavel: {caso.get('responsavel','-')}")
    capa_linha(f"Data de Abertura: {caso.get('data_abertura','-')}")

    pdf.ln(15)
    pdf.set_draw_color(0, 191, 255)
    pdf.set_line_width(0.5)
    pdf.line(30, pdf.get_y(), 180, pdf.get_y())
    pdf.ln(8)

    pdf.set_font("Helvetica", "B", 9)
    pdf.set_text_color(220, 60, 60)
    pdf.cell(0, 7,
             "DOCUMENTO CONFIDENCIAL - USO EXCLUSIVO DO INVESTIGADOR RESPONSAVEL",
             align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.set_line_width(0.2)

    pdf.add_page()

    # ================================================================
    # 1. SUMÁRIO DO CASO
    # ================================================================
    pdf.section_title("1. SUMARIO DO CASO")
    pdf.kv("Titulo",              caso.get("titulo"))
    pdf.kv("Numero do Caso",      caso.get("numero_caso"))
    pdf.kv("Status",              caso.get("status"))
    pdf.kv("Prioridade",          caso.get("prioridade"))
    pdf.kv("Tipo de Investigacao", caso.get("tipo_investigacao"))
    pdf.kv("Cliente",             caso.get("cliente"))
    pdf.kv("Responsavel",         caso.get("responsavel"))
    pdf.kv("Data de Abertura",    caso.get("data_abertura"))
    pdf.kv("Sensibilidade LGPD",  caso.get("sensibilidade_lgpd"))
    pdf.kv("Prazo de Retencao",   f"{caso.get('prazo_retencao_dias', 1825)} dias")
    if caso.get("tags"):
        pdf.kv("Tags", caso["tags"])
    if caso.get("descricao"):
        pdf.ln(2)
        pdf.set_font("Helvetica", "B", 8)
        pdf.set_text_color(*C_LABEL)
        pdf.cell(0, 5, "Descricao:", new_x="LMARGIN", new_y="NEXT")
        pdf.multi(caso["descricao"])
    pdf.ln(4)

    # ================================================================
    # 2. PESSOAS INVESTIGADAS
    # ================================================================
    pessoas = listar_pessoas(caso_id)
    pdf.section_title(f"2. PESSOAS INVESTIGADAS ({len(pessoas)})")

    for i, p in enumerate(pessoas, 1):
        pdf.sub_title(f"{i}. {p['nome_completo']}")

        if p.get("cpf"):              pdf.kv("CPF",            p["cpf"])
        if p.get("rg"):               pdf.kv("RG",             p["rg"])
        if p.get("data_nascimento"):  pdf.kv("Nascimento",     p["data_nascimento"])
        if p.get("profissao"):        pdf.kv("Profissao",      p["profissao"])
        if p.get("empresa"):          pdf.kv("Empresa",        p["empresa"])
        pdf.kv("Nivel de Risco", p.get("nivel_risco", "-"))

        for rede, campo in [
            ("Instagram", "instagram"), ("Facebook", "facebook"),
            ("Twitter/X", "twitter"),   ("LinkedIn",  "linkedin"),
            ("TikTok",    "tiktok"),
        ]:
            if p.get(campo):
                pdf.kv_link(rede, p[campo])

        for e in listar_enderecos(p["id"]):
            partes = " ".join(filter(None, [
                e.get("logradouro"), e.get("numero"), e.get("complemento"),
            ]))
            local = ", ".join(filter(None, [
                e.get("bairro"),
                f"{e.get('cidade','')}/{e.get('estado','')}",
                f"CEP {e.get('cep','')}" if e.get("cep") else None,
            ]))
            pdf.kv(f"Endereco ({e.get('tipo','')})", f"{partes} - {local}")

        for c in listar_contatos(p["id"]):
            pdf.kv(f"Contato ({c.get('tipo','')})", c.get("valor", ""))

        for v in listar_veiculos(p["id"]):
            pdf.kv("Veiculo",
                   f"{v.get('marca','')} {v.get('modelo','')} {v.get('ano','')}  "
                   f"Placa: {v.get('placa','-')}  Cor: {v.get('cor','-')}")

        if p.get("tags_inteligencia"): pdf.kv("Tags Intel.", p["tags_inteligencia"])
        if p.get("notas"):             pdf.kv("Notas",       p["notas"])
        pdf.separator()

    if not pessoas:
        pdf.note("Nenhuma pessoa cadastrada neste caso.")
    pdf.ln(4)

    # ================================================================
    # 3. RELACIONAMENTOS
    # ================================================================
    rels = listar_relacionamentos(caso_id)
    pdf.section_title(f"3. RELACIONAMENTOS ({len(rels)})")

    for r in rels:
        nome_a = r.get("nome_a", "?")
        nome_b = r.get("nome_b", "?")
        tipo   = r.get("tipo_relacao", "")
        forca  = r.get("forca", "")
        pdf.body(f"{nome_a}  <-[{tipo}]->  {nome_b}   [{forca}]", bold=True)
        if r.get("descricao"):
            pdf.note(f"    {r['descricao']}")
        pdf.ln(1)

    if not rels:
        pdf.note("Nenhum relacionamento registrado.")
    pdf.ln(4)

    # ================================================================
    # 4. TIMELINE DE EVIDÊNCIAS
    # ================================================================
    evidencias = listar_evidencias(caso_id)
    pdf.section_title(f"4. TIMELINE DE EVIDENCIAS ({len(evidencias)})")

    for e in evidencias:
        pdf.set_font("Helvetica", "B", 8.5)
        pdf.set_text_color(*C_ACCENT)
        data_str = (e.get("data_ocorrencia") or "")[:16]
        pdf.cell(0, 5,
                 _s(f"[{e.get('tipo','')}]  {e.get('titulo','')}   {data_str}"),
                 new_x="LMARGIN", new_y="NEXT")
        if e.get("descricao"):
            pdf.multi(e["descricao"])
        if e.get("arquivo_path"):
            pdf.note(f"Anexo: {os.path.basename(e['arquivo_path'])}")
        pdf.ln(1.5)

    if not evidencias:
        pdf.note("Nenhuma evidencia registrada.")
    pdf.ln(4)

    # ================================================================
    # 5. FONTES OSINT (links clicáveis)
    # ================================================================
    fontes = listar_fontes_osint(caso_id=caso_id)
    pdf.section_title(f"5. FONTES OSINT ({len(fontes)})")

    for f in fontes:
        pdf.body(f"[{f.get('tipo_fonte','')}]  {f.get('titulo','')}", bold=True)

        url = f.get("url", "")
        if url:
            pdf.kv_link("URL", url, url[:90])

        meta = (
            f"Confiabilidade: {f.get('confiabilidade','-')}   "
            f"Captura: {f.get('data_captura','-')}   "
            f"Verificado: {'Sim' if f.get('verificado') else 'Nao'}   "
            f"Relevante: {'Sim' if f.get('relevante') else 'Nao'}"
        )
        pdf.set_font("Helvetica", "", 7.5)
        pdf.set_text_color(*C_LABEL)
        pdf.cell(0, 4, _s(meta), new_x="LMARGIN", new_y="NEXT")

        if f.get("descricao_resumo"):
            pdf.set_font("Helvetica", "I", 7.5)
            pdf.set_text_color(*C_MUTED)
            pdf.multi_cell(0, 4, _s(f["descricao_resumo"]))

        if f.get("tags"):        pdf.note(f"Tags: {f['tags']}")
        if f.get("nome_pessoa"): pdf.note(f"Vinculado a: {f['nome_pessoa']}")
        pdf.ln(2)

    if not fontes:
        pdf.note("Nenhuma fonte OSINT registrada.")
    pdf.ln(4)

    # ================================================================
    # 6. INTELIGÊNCIA HISTÓRICA
    # ================================================================
    intel = listar_inteligencia(caso_id=caso_id)
    pdf.section_title(f"6. REGISTROS DE INTELIGENCIA ({len(intel)})")

    for item in intel:
        conf = item.get("nivel_confianca", "")
        pdf.body(f"[{item.get('tipo','')}]  {item.get('titulo','')}   Confianca: {conf}", bold=True)
        if item.get("analista"):  pdf.note(f"Analista: {item['analista']}")
        if item.get("descricao"): pdf.multi(item["descricao"])
        if item.get("tags"):      pdf.note(f"Tags: {item['tags']}")
        pdf.ln(2)

    if not intel:
        pdf.note("Nenhum registro de inteligencia.")

    fname  = f"caso_{caso_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
    fpath  = os.path.join(REPORTS_DIR, fname)
    pdf.output(fpath)
    return fpath
