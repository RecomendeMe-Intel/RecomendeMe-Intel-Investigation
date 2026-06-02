"""
RecomendeMe Intelligence - Exportação de Relatórios PDF
Gera relatório completo de caso com fpdf2 — links OSINT clicáveis.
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


class OSINTReport(FPDF):
    def __init__(self):
        super().__init__()
        self.set_auto_page_break(auto=True, margin=15)
        self.add_page()

    def header(self):
        self.set_fill_color(10, 10, 20)
        self.rect(0, 0, 210, 20, "F")
        self.set_font("Helvetica", "B", 11)
        self.set_text_color(0, 191, 255)
        self.cell(0, 8, "RECOMENDEME INTELLIGENCE - CASE OSINT",
                  align="C", new_x="LMARGIN", new_y="NEXT")
        self.set_font("Helvetica", "", 7)
        self.set_text_color(100, 116, 139)
        self.cell(0, 5,
                  f"Relatorio gerado em {datetime.now().strftime('%d/%m/%Y %H:%M')} | CONFIDENCIAL",
                  align="C", new_x="LMARGIN", new_y="NEXT")
        self.ln(4)

    def footer(self):
        self.set_y(-12)
        self.set_font("Helvetica", "", 7)
        self.set_text_color(100, 116, 139)
        self.cell(0, 5,
                  f"Pagina {self.page_no()} | RecomendeMe Intelligence | USO RESTRITO",
                  align="C")

    def section_title(self, title: str):
        self.set_fill_color(17, 24, 39)
        self.set_text_color(0, 191, 255)
        self.set_font("Helvetica", "B", 11)
        self.cell(0, 8, f"  {self.s(title)}", fill=True, new_x="LMARGIN", new_y="NEXT")
        self.ln(2)
        self.set_text_color(226, 232, 240)

    def sub_title(self, title: str):
        self.set_font("Helvetica", "B", 9)
        self.set_text_color(0, 191, 255)
        self.cell(0, 6, self.s(title), new_x="LMARGIN", new_y="NEXT")
        self.set_text_color(226, 232, 240)
        self.set_font("Helvetica", "", 9)

    def kv(self, label: str, value, width_label: int = 50):
        self.set_font("Helvetica", "B", 8)
        self.set_text_color(148, 163, 184)
        self.cell(width_label, 5, f"{self.s(label)}:", new_x="RIGHT")
        self.set_font("Helvetica", "", 8)
        self.set_text_color(226, 232, 240)
        self.cell(0, 5, self.s(str(value or "—")), new_x="LMARGIN", new_y="NEXT")

    def kv_link(self, label: str, url: str, display: str = None, width_label: int = 50):
        """KV row with a clickable hyperlink."""
        display = display or url
        self.set_font("Helvetica", "B", 8)
        self.set_text_color(148, 163, 184)
        self.cell(width_label, 5, f"{self.s(label)}:", new_x="RIGHT")
        self.set_font("Helvetica", "U", 8)
        self.set_text_color(0, 191, 255)
        safe_display = self.s(display[:80] + "..." if len(display) > 80 else display)
        self.cell(0, 5, safe_display, link=url, new_x="LMARGIN", new_y="NEXT")
        self.set_text_color(226, 232, 240)
        self.set_font("Helvetica", "", 8)

    def separator(self):
        self.set_draw_color(30, 41, 59)
        self.line(self.get_x(), self.get_y(), 200, self.get_y())
        self.ln(2)

    def s(self, text: str) -> str:
        """Safe latin-1 encode for fpdf2."""
        if not text:
            return ""
        return str(text).encode("latin-1", errors="replace").decode("latin-1")


def gerar_pdf_caso(caso_id: int) -> str:
    """Gera o PDF do caso e retorna o caminho do arquivo."""
    os.makedirs(REPORTS_DIR, exist_ok=True)

    caso = obter_caso(caso_id)
    if not caso:
        raise ValueError(f"Caso {caso_id} nao encontrado.")

    pdf = OSINTReport()
    pdf.set_fill_color(10, 10, 20)
    pdf.rect(0, 0, 210, 297, "F")
    pdf.set_text_color(226, 232, 240)

    # ---- CAPA ----
    pdf.set_font("Helvetica", "B", 20)
    pdf.set_text_color(0, 191, 255)
    pdf.ln(30)
    pdf.cell(0, 12, pdf.s(caso["titulo"]), align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 11)
    pdf.set_text_color(148, 163, 184)
    pdf.cell(0, 7, f"No do Caso: {caso.get('numero_caso','—')}", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 7,
              f"Status: {caso.get('status','—')} | Prioridade: {caso.get('prioridade','—')}",
              align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 7, f"Responsavel: {caso.get('responsavel','—')}", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(10)
    pdf.set_font("Helvetica", "B", 9)
    pdf.set_text_color(239, 68, 68)
    pdf.cell(0, 7, "DOCUMENTO CONFIDENCIAL - USO EXCLUSIVO DO INVESTIGADOR RESPONSAVEL",
              align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.add_page()

    # ---- SUMÁRIO DO CASO ----
    pdf.section_title("1. SUMARIO DO CASO")
    pdf.set_font("Helvetica", "", 9)
    pdf.set_text_color(226, 232, 240)
    pdf.kv("Titulo", caso.get("titulo"))
    pdf.kv("Numero", caso.get("numero_caso"))
    pdf.kv("Status", caso.get("status"))
    pdf.kv("Prioridade", caso.get("prioridade"))
    pdf.kv("Tipo", caso.get("tipo_investigacao"))
    pdf.kv("Cliente", caso.get("cliente"))
    pdf.kv("Responsavel", caso.get("responsavel"))
    pdf.kv("Abertura", caso.get("data_abertura"))
    pdf.kv("LGPD", caso.get("sensibilidade_lgpd"))
    pdf.kv("Retencao", f"{caso.get('prazo_retencao_dias', 1825)} dias")
    if caso.get("descricao"):
        pdf.ln(2)
        pdf.set_font("Helvetica", "B", 8)
        pdf.set_text_color(148, 163, 184)
        pdf.cell(0, 5, "Descricao:", new_x="LMARGIN", new_y="NEXT")
        pdf.set_font("Helvetica", "", 8)
        pdf.set_text_color(226, 232, 240)
        pdf.multi_cell(0, 5, pdf.s(caso.get("descricao", "")))
    pdf.ln(4)

    # ---- PESSOAS ----
    pessoas = listar_pessoas(caso_id)
    pdf.section_title(f"2. PESSOAS INVESTIGADAS ({len(pessoas)})")
    for i, p in enumerate(pessoas, 1):
        pdf.sub_title(f"{i}. {pdf.s(p['nome_completo'])}")
        pdf.kv("CPF", p.get("cpf"))
        pdf.kv("RG", p.get("rg"))
        pdf.kv("Nascimento", p.get("data_nascimento"))
        pdf.kv("Profissao", p.get("profissao"))
        pdf.kv("Empresa", p.get("empresa"))
        pdf.kv("Nivel de Risco", p.get("nivel_risco"))
        if p.get("instagram"):
            pdf.kv_link("Instagram", p["instagram"])
        if p.get("facebook"):
            pdf.kv_link("Facebook", p["facebook"])
        if p.get("twitter"):
            pdf.kv_link("Twitter/X", p["twitter"])
        if p.get("linkedin"):
            pdf.kv_link("LinkedIn", p["linkedin"])
        if p.get("tiktok"):
            pdf.kv_link("TikTok", p["tiktok"])
        if p.get("tags_inteligencia"):
            pdf.kv("Tags Intel.", p["tags_inteligencia"])

        for e in listar_enderecos(p["id"]):
            pdf.kv(
                f"Endereco ({e.get('tipo','')})",
                f"{e.get('logradouro','')} {e.get('numero','')} {e.get('complemento','')} - "
                f"{e.get('bairro','')}, {e.get('cidade','')}/{e.get('estado','')} CEP:{e.get('cep','')}"
            )
        for c in listar_contatos(p["id"]):
            pdf.kv(f"Contato ({c.get('tipo','')})", c.get("valor", ""))
        for v in listar_veiculos(p["id"]):
            pdf.kv(
                "Veiculo",
                f"{v.get('marca','')} {v.get('modelo','')} {v.get('ano','')} "
                f"Placa:{v.get('placa','—')} Cor:{v.get('cor','—')}"
            )
        if p.get("notas"):
            pdf.kv("Notas", p["notas"])
        pdf.separator()

    # ---- RELACIONAMENTOS ----
    rels = listar_relacionamentos(caso_id)
    pdf.section_title(f"3. RELACIONAMENTOS ({len(rels)})")
    if rels:
        for r in rels:
            pdf.set_font("Helvetica", "", 8)
            pdf.set_text_color(226, 232, 240)
            txt = (f"{pdf.s(r.get('nome_a','?'))} <-[{pdf.s(r.get('tipo_relacao',''))}]-> "
                   f"{pdf.s(r.get('nome_b','?'))}  [{r.get('forca','')}]")
            pdf.cell(0, 5, txt, new_x="LMARGIN", new_y="NEXT")
            if r.get("descricao"):
                pdf.set_font("Helvetica", "I", 7)
                pdf.set_text_color(148, 163, 184)
                pdf.cell(0, 4, f"  {pdf.s(r['descricao'])}", new_x="LMARGIN", new_y="NEXT")
    else:
        pdf.set_font("Helvetica", "I", 8)
        pdf.set_text_color(148, 163, 184)
        pdf.cell(0, 5, "Nenhum relacionamento registrado.", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(4)

    # ---- TIMELINE DE EVIDÊNCIAS ----
    evidencias = listar_evidencias(caso_id)
    pdf.section_title(f"4. TIMELINE DE EVIDENCIAS ({len(evidencias)})")
    for e in evidencias:
        pdf.set_font("Helvetica", "B", 8)
        pdf.set_text_color(0, 191, 255)
        pdf.cell(
            0, 5,
            f"[{pdf.s(e.get('tipo',''))}] {pdf.s(e.get('titulo',''))} — {e.get('data_ocorrencia','')[:16]}",
            new_x="LMARGIN", new_y="NEXT"
        )
        if e.get("descricao"):
            pdf.set_font("Helvetica", "", 7)
            pdf.set_text_color(226, 232, 240)
            pdf.multi_cell(0, 4, pdf.s(e["descricao"]))
        if e.get("arquivo_path"):
            pdf.set_font("Helvetica", "I", 7)
            pdf.set_text_color(148, 163, 184)
            pdf.cell(0, 4, f"Anexo: {os.path.basename(e['arquivo_path'])}",
                      new_x="LMARGIN", new_y="NEXT")
        pdf.ln(1)
    if not evidencias:
        pdf.set_font("Helvetica", "I", 8)
        pdf.set_text_color(148, 163, 184)
        pdf.cell(0, 5, "Nenhuma evidencia registrada.", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(4)

    # ---- FONTES OSINT (com links clicáveis) ----
    fontes = listar_fontes_osint(caso_id=caso_id)
    pdf.section_title(f"5. FONTES OSINT ({len(fontes)})")
    for f in fontes:
        pdf.set_font("Helvetica", "B", 8)
        pdf.set_text_color(0, 191, 255)
        pdf.cell(
            0, 5,
            f"[{pdf.s(f.get('tipo_fonte',''))}] {pdf.s(f.get('titulo',''))}",
            new_x="LMARGIN", new_y="NEXT"
        )
        pdf.set_font("Helvetica", "", 7)
        pdf.set_text_color(226, 232, 240)

        # Link clicável
        url = f.get("url", "")
        if url:
            pdf.kv_link("URL", url, url[:80])

        pdf.set_font("Helvetica", "", 7)
        pdf.set_text_color(226, 232, 240)
        pdf.cell(
            0, 4,
            f"Confiabilidade: {f.get('confiabilidade','—')} | "
            f"Captura: {f.get('data_captura','—')} | "
            f"Verificado: {'Sim' if f.get('verificado') else 'Nao'} | "
            f"Relevante: {'Sim' if f.get('relevante') else 'Nao'}",
            new_x="LMARGIN", new_y="NEXT"
        )
        if f.get("descricao_resumo"):
            pdf.set_font("Helvetica", "I", 7)
            pdf.set_text_color(148, 163, 184)
            pdf.multi_cell(0, 4, pdf.s(f["descricao_resumo"]))
        if f.get("tags"):
            pdf.set_font("Helvetica", "", 7)
            pdf.set_text_color(100, 116, 139)
            pdf.cell(0, 4, f"Tags: {pdf.s(f['tags'])}", new_x="LMARGIN", new_y="NEXT")
        if f.get("nome_pessoa"):
            pdf.set_font("Helvetica", "", 7)
            pdf.set_text_color(100, 116, 139)
            pdf.cell(0, 4, f"Pessoa: {pdf.s(f['nome_pessoa'])}", new_x="LMARGIN", new_y="NEXT")
        pdf.ln(1)
    if not fontes:
        pdf.set_font("Helvetica", "I", 8)
        pdf.set_text_color(148, 163, 184)
        pdf.cell(0, 5, "Nenhuma fonte OSINT registrada.", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(4)

    # ---- INTELIGÊNCIA HISTÓRICA ----
    intel = listar_inteligencia(caso_id=caso_id)
    pdf.section_title(f"6. REGISTROS DE INTELIGENCIA ({len(intel)})")
    for item in intel:
        pdf.set_font("Helvetica", "B", 8)
        pdf.set_text_color(0, 191, 255)
        pdf.cell(
            0, 5,
            f"[{pdf.s(item.get('tipo',''))}] {pdf.s(item.get('titulo',''))} [{item.get('nivel_confianca','')}]",
            new_x="LMARGIN", new_y="NEXT"
        )
        pdf.set_font("Helvetica", "", 7)
        pdf.set_text_color(226, 232, 240)
        if item.get("descricao"):
            pdf.multi_cell(0, 4, pdf.s(item["descricao"]))
        if item.get("tags"):
            pdf.set_font("Helvetica", "", 7)
            pdf.set_text_color(100, 116, 139)
            pdf.cell(0, 4, f"Tags: {pdf.s(item['tags'])}", new_x="LMARGIN", new_y="NEXT")
        pdf.ln(1)
    if not intel:
        pdf.set_font("Helvetica", "I", 8)
        pdf.set_text_color(148, 163, 184)
        pdf.cell(0, 5, "Nenhum registro de inteligencia.", new_x="LMARGIN", new_y="NEXT")

    # Salvar
    fname = f"caso_{caso_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
    fpath = os.path.join(REPORTS_DIR, fname)
    pdf.output(fpath)
    return fpath
