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

# Paleta de cores (dark-on-white, legível em PDF)
C_HEADER_BG   = (15,  23,  42)   # navy escuro — fundo de cabeçalho/banners
C_HEADER_TEXT = (255, 255, 255)  # branco — texto sobre navy
C_ACCENT      = (0,   100, 200)  # azul profissional — subtítulos, links
C_LABEL       = (71,  85,  105)  # cinza-ardósia — rótulos de campo
C_BODY        = (30,  41,  59)   # quase preto — texto principal
C_MUTED       = (100, 116, 139)  # cinza médio — metadados, notas
C_DIVIDER     = (203, 213, 225)  # cinza claro — linhas separadoras
C_COVER_TITLE = (0,   191, 255)  # azul neon — título da capa (sobre fundo escuro)
C_DANGER      = (185, 28,  28)   # vermelho escuro — avisos de confidencialidade


class OSINTReport(FPDF):
    def __init__(self):
        super().__init__()
        self.set_auto_page_break(auto=True, margin=18)
        self.add_page()

    def header(self):
        # Barra superior navy
        self.set_fill_color(*C_HEADER_BG)
        self.rect(0, 0, 210, 18, "F")
        self.set_font("Helvetica", "B", 10)
        self.set_text_color(*C_COVER_TITLE)
        self.set_y(2)
        self.cell(0, 7, "RECOMENDEME INTELLIGENCE  —  CASE OSINT",
                  align="C", new_x="LMARGIN", new_y="NEXT")
        self.set_font("Helvetica", "", 6.5)
        self.set_text_color(*C_HEADER_TEXT)
        self.cell(0, 4,
                  f"Gerado em {datetime.now().strftime('%d/%m/%Y %H:%M')}  |  CONFIDENCIAL  |  USO RESTRITO",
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
                  f"Pagina {self.page_no()}  |  RecomendeMe Intelligence  |  USO EXCLUSIVO DO INVESTIGADOR RESPONSAVEL",
                  align="C")

    def section_title(self, title: str):
        self.ln(2)
        self.set_fill_color(*C_HEADER_BG)
        self.set_text_color(*C_HEADER_TEXT)
        self.set_font("Helvetica", "B", 10)
        self.cell(0, 8, f"  {self.s(title)}", fill=True, new_x="LMARGIN", new_y="NEXT")
        self.ln(3)
        self.set_text_color(*C_BODY)

    def sub_title(self, title: str):
        self.set_font("Helvetica", "B", 9)
        self.set_text_color(*C_ACCENT)
        self.cell(0, 6, self.s(title), new_x="LMARGIN", new_y="NEXT")
        self.set_text_color(*C_BODY)
        self.set_font("Helvetica", "", 8.5)

    def kv(self, label: str, value, width_label: int = 52):
        self.set_font("Helvetica", "B", 8)
        self.set_text_color(*C_LABEL)
        self.cell(width_label, 5, f"{self.s(label)}:", new_x="RIGHT")
        self.set_font("Helvetica", "", 8)
        self.set_text_color(*C_BODY)
        self.cell(0, 5, self.s(str(value or "—")), new_x="LMARGIN", new_y="NEXT")

    def kv_link(self, label: str, url: str, display: str = None, width_label: int = 52):
        display = display or url
        self.set_font("Helvetica", "B", 8)
        self.set_text_color(*C_LABEL)
        self.cell(width_label, 5, f"{self.s(label)}:", new_x="RIGHT")
        self.set_font("Helvetica", "U", 8)
        self.set_text_color(*C_ACCENT)
        safe_display = self.s(display[:90] + "..." if len(display) > 90 else display)
        self.cell(0, 5, safe_display, link=url, new_x="LMARGIN", new_y="NEXT")
        self.set_text_color(*C_BODY)
        self.set_font("Helvetica", "", 8)

    def separator(self):
        self.set_draw_color(*C_DIVIDER)
        self.line(10, self.get_y(), 200, self.get_y())
        self.ln(3)

    def note(self, text: str):
        self.set_font("Helvetica", "I", 7.5)
        self.set_text_color(*C_MUTED)
        self.cell(0, 4, self.s(text), new_x="LMARGIN", new_y="NEXT")
        self.set_text_color(*C_BODY)

    def s(self, text: str) -> str:
        if not text:
            return ""
        return (
            str(text)
            .replace("\u2014", "-")   # em dash
            .replace("\u2013", "-")   # en dash
            .replace("\u2022", "*")   # bullet
            .replace("\u2019", "'")   # right single quote
            .replace("\u2018", "'")   # left single quote
            .replace("\u201c", '"')   # left double quote
            .replace("\u201d", '"')   # right double quote
            .replace("\u2026", "...") # ellipsis
            .encode("latin-1", errors="replace")
            .decode("latin-1")
        )


def gerar_pdf_caso(caso_id: int) -> str:
    os.makedirs(REPORTS_DIR, exist_ok=True)

    caso = obter_caso(caso_id)
    if not caso:
        raise ValueError(f"Caso {caso_id} nao encontrado.")

    pdf = OSINTReport()

    # ================================================================
    # CAPA — fundo navy escuro, texto branco/azul neon
    # ================================================================
    pdf.set_fill_color(*C_HEADER_BG)
    pdf.rect(0, 0, 210, 297, "F")

    pdf.ln(35)
    pdf.set_font("Helvetica", "B", 22)
    pdf.set_text_color(*C_COVER_TITLE)
    pdf.cell(0, 14, pdf.s(caso["titulo"]), align="C", new_x="LMARGIN", new_y="NEXT")

    pdf.set_font("Helvetica", "", 12)
    pdf.set_text_color(180, 200, 220)
    pdf.cell(0, 8, f"Caso No: {caso.get('numero_caso','—')}", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 8,
              f"Status: {caso.get('status','—')}   |   Prioridade: {caso.get('prioridade','—')}",
              align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 8, f"Responsavel: {caso.get('responsavel','—')}", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 8, f"Data de Abertura: {caso.get('data_abertura','—')}", align="C", new_x="LMARGIN", new_y="NEXT")

    pdf.ln(15)
    # Linha divisória
    pdf.set_draw_color(0, 191, 255)
    pdf.set_line_width(0.5)
    pdf.line(30, pdf.get_y(), 180, pdf.get_y())
    pdf.ln(8)

    pdf.set_font("Helvetica", "B", 9)
    pdf.set_text_color(220, 60, 60)
    pdf.cell(0, 7, "DOCUMENTO CONFIDENCIAL — USO EXCLUSIVO DO INVESTIGADOR RESPONSAVEL",
              align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.set_line_width(0.2)

    pdf.add_page()  # Conteúdo começa aqui — fundo branco padrão

    # ================================================================
    # 1. SUMÁRIO DO CASO
    # ================================================================
    pdf.section_title("1. SUMARIO DO CASO")
    pdf.kv("Titulo", caso.get("titulo"))
    pdf.kv("Numero do Caso", caso.get("numero_caso"))
    pdf.kv("Status", caso.get("status"))
    pdf.kv("Prioridade", caso.get("prioridade"))
    pdf.kv("Tipo de Investigacao", caso.get("tipo_investigacao"))
    pdf.kv("Cliente", caso.get("cliente"))
    pdf.kv("Responsavel", caso.get("responsavel"))
    pdf.kv("Data de Abertura", caso.get("data_abertura"))
    pdf.kv("Sensibilidade LGPD", caso.get("sensibilidade_lgpd"))
    pdf.kv("Prazo de Retencao", f"{caso.get('prazo_retencao_dias', 1825)} dias")
    if caso.get("tags"):
        pdf.kv("Tags", caso["tags"])
    if caso.get("descricao"):
        pdf.ln(2)
        pdf.set_font("Helvetica", "B", 8)
        pdf.set_text_color(*C_LABEL)
        pdf.cell(0, 5, "Descricao:", new_x="LMARGIN", new_y="NEXT")
        pdf.set_font("Helvetica", "", 8)
        pdf.set_text_color(*C_BODY)
        pdf.multi_cell(0, 5, pdf.s(caso["descricao"]))
    pdf.ln(4)

    # ================================================================
    # 2. PESSOAS INVESTIGADAS
    # ================================================================
    pessoas = listar_pessoas(caso_id)
    pdf.section_title(f"2. PESSOAS INVESTIGADAS ({len(pessoas)})")

    for i, p in enumerate(pessoas, 1):
        pdf.sub_title(f"{i}. {pdf.s(p['nome_completo'])}")

        # Dados pessoais
        if p.get("cpf"):       pdf.kv("CPF", p["cpf"])
        if p.get("rg"):        pdf.kv("RG", p["rg"])
        if p.get("data_nascimento"): pdf.kv("Nascimento", p["data_nascimento"])
        if p.get("profissao"): pdf.kv("Profissao", p["profissao"])
        if p.get("empresa"):   pdf.kv("Empresa", p["empresa"])
        pdf.kv("Nivel de Risco", p.get("nivel_risco", "—"))

        # Redes sociais (clicáveis)
        for rede, campo in [
            ("Instagram", "instagram"), ("Facebook", "facebook"),
            ("Twitter/X", "twitter"),   ("LinkedIn", "linkedin"),
            ("TikTok", "tiktok"),
        ]:
            if p.get(campo):
                pdf.kv_link(rede, p[campo])

        # Endereços
        for e in listar_enderecos(p["id"]):
            partes = " ".join(filter(None, [
                e.get("logradouro"), e.get("numero"), e.get("complemento"),
            ]))
            local = ", ".join(filter(None, [
                e.get("bairro"),
                f"{e.get('cidade','')}/{e.get('estado','')}",
                f"CEP {e.get('cep','')}" if e.get("cep") else None,
            ]))
            pdf.kv(f"Endereco ({e.get('tipo','')})", f"{partes} — {local}")

        # Contatos e veículos
        for c in listar_contatos(p["id"]):
            pdf.kv(f"Contato ({c.get('tipo','')})", c.get("valor", ""))
        for v in listar_veiculos(p["id"]):
            pdf.kv(
                "Veiculo",
                f"{v.get('marca','')} {v.get('modelo','')} {v.get('ano','')}  "
                f"Placa: {v.get('placa','—')}  Cor: {v.get('cor','—')}"
            )

        # Tags e notas
        if p.get("tags_inteligencia"):
            pdf.kv("Tags Intel.", p["tags_inteligencia"])
        if p.get("notas"):
            pdf.kv("Notas", p["notas"])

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
        pdf.set_font("Helvetica", "B", 8.5)
        pdf.set_text_color(*C_BODY)
        pdf.cell(
            0, 5,
            f"{pdf.s(r.get('nome_a','?'))}  ←[{pdf.s(r.get('tipo_relacao',''))}]→  "
            f"{pdf.s(r.get('nome_b','?'))}   [{r.get('forca','')}]",
            new_x="LMARGIN", new_y="NEXT"
        )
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
        pdf.cell(
            0, 5,
            f"[{pdf.s(e.get('tipo',''))}]  {pdf.s(e.get('titulo',''))}   {data_str}",
            new_x="LMARGIN", new_y="NEXT"
        )
        if e.get("descricao"):
            pdf.set_font("Helvetica", "", 8)
            pdf.set_text_color(*C_BODY)
            pdf.multi_cell(0, 4.5, pdf.s(e["descricao"]))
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
        # Título da fonte
        pdf.set_font("Helvetica", "B", 8.5)
        pdf.set_text_color(*C_BODY)
        pdf.cell(
            0, 5,
            f"[{pdf.s(f.get('tipo_fonte',''))}]  {pdf.s(f.get('titulo',''))}",
            new_x="LMARGIN", new_y="NEXT"
        )

        # URL clicável
        url = f.get("url", "")
        if url:
            pdf.kv_link("URL", url, url[:90])

        # Metadados
        pdf.set_font("Helvetica", "", 7.5)
        pdf.set_text_color(*C_LABEL)
        meta = (
            f"Confiabilidade: {f.get('confiabilidade','—')}   "
            f"Captura: {f.get('data_captura','—')}   "
            f"Verificado: {'Sim' if f.get('verificado') else 'Nao'}   "
            f"Relevante: {'Sim' if f.get('relevante') else 'Nao'}"
        )
        pdf.cell(0, 4, meta, new_x="LMARGIN", new_y="NEXT")

        if f.get("descricao_resumo"):
            pdf.set_font("Helvetica", "I", 7.5)
            pdf.set_text_color(*C_MUTED)
            pdf.multi_cell(0, 4, pdf.s(f["descricao_resumo"]))

        if f.get("tags"):
            pdf.note(f"Tags: {f['tags']}")
        if f.get("nome_pessoa"):
            pdf.note(f"Vinculado a: {f['nome_pessoa']}")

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
        pdf.set_font("Helvetica", "B", 8.5)
        pdf.set_text_color(*C_BODY)
        conf = item.get("nivel_confianca", "")
        pdf.cell(
            0, 5,
            f"[{pdf.s(item.get('tipo',''))}]  {pdf.s(item.get('titulo',''))}   Confianca: {conf}",
            new_x="LMARGIN", new_y="NEXT"
        )
        if item.get("analista"):
            pdf.note(f"Analista: {item['analista']}")
        if item.get("descricao"):
            pdf.set_font("Helvetica", "", 8)
            pdf.set_text_color(*C_BODY)
            pdf.multi_cell(0, 4.5, pdf.s(item["descricao"]))
        if item.get("tags"):
            pdf.note(f"Tags: {item['tags']}")
        pdf.ln(2)

    if not intel:
        pdf.note("Nenhum registro de inteligencia.")

    # Salvar
    fname = f"caso_{caso_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
    fpath = os.path.join(REPORTS_DIR, fname)
    pdf.output(fpath)
    return fpath
