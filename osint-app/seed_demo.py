"""
RecomendeMe Intelligence — Seed de Dados Demo
Popula o banco com um caso fictício para demonstração.
Execute com: python seed_demo.py

ATENÇÃO: Este script é opcional e serve apenas para demonstração.
Os dados são completamente fictícios.
"""

import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

from db.database import (
    init_db, get_connection,
    criar_caso, criar_pessoa,
    criar_fonte_osint,
    criar_relacionamento,
)


def seed():
    print("Inicializando banco de dados...")
    init_db()

    # Verificar se já existe dados
    with get_connection() as conn:
        total = conn.execute("SELECT COUNT(*) FROM casos").fetchone()[0]
        if total > 0:
            print(f"Banco já possui {total} caso(s). Pulando seed.")
            return

    print("Criando caso demo...")
    caso_id = criar_caso(
        titulo="Caso Demo — Fraude Corporativa",
        numero_caso="DEMO-001",
        descricao=(
            "Caso fictício de demonstração. Investigação sobre suposta fraude "
            "em licitação municipal envolvendo empresa fantasma e servidores públicos. "
            "Todos os dados são fictícios e criados apenas para fins de demonstração "
            "do sistema RecomendeMe Intelligence."
        ),
        status="Ativo",
        prioridade="Alta",
        tipo_investigacao="Investigação Criminal",
        cliente="Ministério Público Estadual (Demo)",
        responsavel="Analista Demo",
        data_abertura="2026-01-15",
        sensibilidade_lgpd="Sensível",
        prazo_retencao_dias=1825,
    )

    print(f"Caso criado: ID={caso_id}")

    # Pessoas fictícias
    print("Criando pessoas...")

    p1 = criar_pessoa(
        caso_id=caso_id,
        nome_completo="João Fictício da Silva",
        profissao="Servidor Público",
        empresa="Prefeitura Municipal de Cidade Demo",
        cargo="Diretor de Licitações",
        nivel_risco="Alto",
        tags_inteligencia="servidor,licitação,investigado",
        notas="Suspeito principal. Assinou contratos com empresa investigada.",
    )

    p2 = criar_pessoa(
        caso_id=caso_id,
        nome_completo="Maria Fictícia Oliveira",
        profissao="Empresária",
        empresa="Omega Soluções LTDA (Empresa Fantasma)",
        cargo="Sócia-Diretora",
        nivel_risco="Crítico",
        tags_inteligencia="empresa fantasma,laranja,investigada",
        notas="Proprietária de empresa sem funcionários nem sede física.",
    )

    p3 = criar_pessoa(
        caso_id=caso_id,
        nome_completo="Carlos Demo Pereira",
        profissao="Advogado",
        empresa="Pereira & Associados",
        nivel_risco="Médio",
        tags_inteligencia="advogado,intermediário",
        notas="Atua como intermediário. Representou as duas partes em momentos distintos.",
    )

    p4 = criar_pessoa(
        caso_id=caso_id,
        nome_completo="Ana Exemplo Costa",
        profissao="Contadora",
        empresa="Omega Soluções LTDA",
        nivel_risco="Médio",
        tags_inteligencia="contadora,financeiro",
        notas="Assinou balanços contábeis da empresa investigada.",
    )

    print(f"Pessoas criadas: {p1}, {p2}, {p3}, {p4}")

    # Relacionamentos
    print("Criando relacionamentos...")
    criar_relacionamento(
        caso_id=caso_id,
        pessoa_a_id=p1,
        pessoa_b_id=p2,
        tipo_relacao="Contratante",
        descricao="João assinou contratos no valor de R$2,4 milhões com a empresa de Maria.",
        forca="Confirmado",
    )
    criar_relacionamento(
        caso_id=caso_id,
        pessoa_a_id=p3,
        pessoa_b_id=p1,
        tipo_relacao="Advogado",
        descricao="Carlos representou João em processo anterior.",
        forca="Confirmado",
    )
    criar_relacionamento(
        caso_id=caso_id,
        pessoa_a_id=p3,
        pessoa_b_id=p2,
        tipo_relacao="Advogado",
        descricao="Carlos também representa Maria na abertura da empresa.",
        forca="Confirmado",
    )
    criar_relacionamento(
        caso_id=caso_id,
        pessoa_a_id=p4,
        pessoa_b_id=p2,
        tipo_relacao="Funcionária",
        descricao="Assinou documentos contábeis.",
        forca="Confirmado",
    )

    # Fontes OSINT
    print("Criando fontes OSINT...")
    criar_fonte_osint(
        caso_id=caso_id,
        pessoa_id=p2,
        tipo_fonte="Diário Oficial",
        titulo="Publicação de Contrato — Diário Oficial Municipal",
        url="https://exemplo.gov.br/diario-oficial/contrato-demo-001",
        data_publicacao="2026-01-20",
        descricao_resumo="Contrato de R$2,4 milhões publicado no D.O. municipal.",
        confiabilidade="Alta",
        tags="diário oficial,contrato,licitação",
        verificado=1,
        relevante=1,
    )
    criar_fonte_osint(
        caso_id=caso_id,
        pessoa_id=p2,
        tipo_fonte="Receita Federal",
        titulo="CNPJ Omega Soluções LTDA — Sem atividade",
        url="https://www.receitafederal.example/cnpj/00000000000100",
        descricao_resumo="CNPJ ativo, porém sem funcionários registrados e sede em endereço residencial.",
        confiabilidade="Alta",
        tags="cnpj,empresa fantasma,receita federal",
        verificado=1,
        relevante=1,
    )
    criar_fonte_osint(
        caso_id=caso_id,
        pessoa_id=p1,
        tipo_fonte="Processo Judicial",
        titulo="Processo 0001234-56.2025 — Improbidade Administrativa",
        descricao_resumo="Processo de improbidade anterior envolvendo João Fictício, arquivado por falta de provas.",
        confiabilidade="Média",
        tags="processo,improbidade,antecedente",
    )

    print("\n✅ Seed concluído com sucesso!")
    print(f"   Caso criado:         #{caso_id} — Caso Demo — Fraude Corporativa")
    print(f"   Pessoas cadastradas: 4")
    print(f"   Relacionamentos:     4")
    print(f"   Fontes OSINT:        3")
    print("\nAbra o app e explore o caso demo. Para usar com dados reais,")
    print("delete o banco em data/osint.db e reinicie o app.")


if __name__ == "__main__":
    seed()
