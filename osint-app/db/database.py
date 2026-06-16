"""
RecomendeMe Intelligence - Camada de Banco de Dados
Gerencia conexão SQLite e todas as operações CRUD.
Estruturado para futura migração ao PostgreSQL.
"""

import sqlite3
import os
from datetime import datetime, date
from typing import Optional, List, Dict, Any

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "osint.db")
SCHEMA_PATH = os.path.join(os.path.dirname(__file__), "schema.sql")


def get_connection() -> sqlite3.Connection:
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    conn.execute("PRAGMA journal_mode = WAL")
    return conn


def init_db():
    """Inicializa o banco de dados executando o schema SQL."""
    with open(SCHEMA_PATH, "r", encoding="utf-8") as f:
        schema = f.read()
    with get_connection() as conn:
        conn.executescript(schema)


# =============================================
# CASOS
# =============================================

def criar_caso(titulo: str, numero_caso: str = None, descricao: str = None,
               status: str = "Ativo", prioridade: str = "Média",
               tipo_investigacao: str = None, cliente: str = None,
               responsavel: str = None, data_abertura: str = None,
               sensibilidade_lgpd: str = "Normal",
               prazo_retencao_dias: int = 1825, observacoes: str = None,
               tags: str = None) -> int:
    sql = """INSERT INTO casos (titulo, numero_caso, descricao, status, prioridade,
             tipo_investigacao, cliente, responsavel, data_abertura,
             sensibilidade_lgpd, prazo_retencao_dias, observacoes, tags)
             VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)"""
    with get_connection() as conn:
        cur = conn.execute(sql, (titulo, numero_caso, descricao, status, prioridade,
                                  tipo_investigacao, cliente, responsavel,
                                  data_abertura,
                                  sensibilidade_lgpd, prazo_retencao_dias,
                                  observacoes, tags))
        return cur.lastrowid


def listar_casos(status: str = None) -> List[Dict]:
    sql = "SELECT * FROM casos"
    params = []
    if status:
        sql += " WHERE status = ?"
        params.append(status)
    sql += " ORDER BY created_at DESC"
    with get_connection() as conn:
        rows = conn.execute(sql, params).fetchall()
        return [dict(r) for r in rows]


def obter_caso(caso_id: int) -> Optional[Dict]:
    with get_connection() as conn:
        row = conn.execute("SELECT * FROM casos WHERE id = ?", (caso_id,)).fetchone()
        return dict(row) if row else None


def atualizar_caso(caso_id: int, **kwargs) -> bool:
    kwargs["updated_at"] = datetime.now().isoformat()
    campos = ", ".join(f"{k} = ?" for k in kwargs)
    valores = list(kwargs.values()) + [caso_id]
    with get_connection() as conn:
        conn.execute(f"UPDATE casos SET {campos} WHERE id = ?", valores)
    return True


def excluir_caso(caso_id: int) -> bool:
    with get_connection() as conn:
        conn.execute("DELETE FROM casos WHERE id = ?", (caso_id,))
    return True


def stats_casos() -> Dict:
    with get_connection() as conn:
        total = conn.execute("SELECT COUNT(*) FROM casos").fetchone()[0]
        ativos = conn.execute("SELECT COUNT(*) FROM casos WHERE status='Ativo'").fetchone()[0]
        por_status = conn.execute(
            "SELECT status, COUNT(*) as qtd FROM casos GROUP BY status"
        ).fetchall()
        return {
            "total": total,
            "ativos": ativos,
            "por_status": [dict(r) for r in por_status]
        }


# =============================================
# PESSOAS
# =============================================

def criar_pessoa(caso_id: int, nome_completo: str, **kwargs) -> int:
    kwargs["caso_id"] = caso_id
    kwargs["nome_completo"] = nome_completo
    campos = ", ".join(kwargs.keys())
    placeholders = ", ".join("?" * len(kwargs))
    sql = f"INSERT INTO pessoas ({campos}) VALUES ({placeholders})"
    with get_connection() as conn:
        cur = conn.execute(sql, list(kwargs.values()))
        return cur.lastrowid


def listar_pessoas(caso_id: int = None) -> List[Dict]:
    if caso_id:
        sql = "SELECT * FROM pessoas WHERE caso_id = ? ORDER BY nome_completo"
        params = (caso_id,)
    else:
        sql = "SELECT * FROM pessoas ORDER BY nome_completo"
        params = ()
    with get_connection() as conn:
        rows = conn.execute(sql, params).fetchall()
        return [dict(r) for r in rows]


def obter_pessoa(pessoa_id: int) -> Optional[Dict]:
    with get_connection() as conn:
        row = conn.execute("SELECT * FROM pessoas WHERE id = ?", (pessoa_id,)).fetchone()
        return dict(row) if row else None


def atualizar_pessoa(pessoa_id: int, **kwargs) -> bool:
    kwargs["updated_at"] = datetime.now().isoformat()
    campos = ", ".join(f"{k} = ?" for k in kwargs)
    valores = list(kwargs.values()) + [pessoa_id]
    with get_connection() as conn:
        conn.execute(f"UPDATE pessoas SET {campos} WHERE id = ?", valores)
    return True


def excluir_pessoa(pessoa_id: int) -> bool:
    with get_connection() as conn:
        conn.execute("DELETE FROM pessoas WHERE id = ?", (pessoa_id,))
    return True


def anonimizar_pessoa_completo(pessoa_id: int) -> Dict[str, int]:
    """
    Anonimização LGPD completa e atômica:
    - Pessoas: substitui campos identificadores por [ANONIMIZADO]
    - Enderecos: apaga logradouro, numero, complemento, bairro, cep
    - Contatos: substitui valor por [ANONIMIZADO]
    - Veiculos: apaga placa, chassi, renavam
    - Evidencias: apaga descricao e arquivo vinculados à pessoa
    - Fontes OSINT: desvincula pessoa_id e apaga resumo identificador
    Retorna dict com contagem de registros afetados por tabela.
    """
    now = datetime.now().isoformat()
    afetados: Dict[str, int] = {}

    with get_connection() as conn:
        # 1. Tabela pessoas
        conn.execute(
            """UPDATE pessoas SET
               nome_completo=?, nome_social=NULL, apelidos=NULL,
               cpf=NULL, rg=NULL, data_nascimento=NULL,
               email=NULL, telefone=NULL,
               instagram=NULL, facebook=NULL, twitter=NULL,
               linkedin=NULL, tiktok=NULL, outros_perfis=NULL,
               foto_path=NULL, notas=?, sensibilidade_lgpd='Normal',
               updated_at=?
               WHERE id=?""",
            ("[ANONIMIZADO]", "[DADOS ANONIMIZADOS - LGPD]", now, pessoa_id)
        )
        afetados["pessoas"] = conn.execute(
            "SELECT changes()"
        ).fetchone()[0]

        # 2. Enderecos
        cur = conn.execute(
            """UPDATE enderecos SET
               logradouro=NULL, numero=NULL, complemento=NULL,
               bairro=NULL, cep=NULL, observacoes=NULL
               WHERE pessoa_id=?""",
            (pessoa_id,)
        )
        afetados["enderecos"] = cur.rowcount

        # 3. Contatos
        cur = conn.execute(
            "UPDATE contatos SET valor='[ANONIMIZADO]', observacoes=NULL WHERE pessoa_id=?",
            (pessoa_id,)
        )
        afetados["contatos"] = cur.rowcount

        # 4. Veiculos
        cur = conn.execute(
            """UPDATE veiculos SET
               placa=NULL, chassi=NULL, renavam=NULL, observacoes=NULL
               WHERE pessoa_id=?""",
            (pessoa_id,)
        )
        afetados["veiculos"] = cur.rowcount

        # 5. Evidencias / Timeline — apaga descricao e arquivo
        cur = conn.execute(
            """UPDATE evidencias_registros SET
               descricao='[ANONIMIZADO]', arquivo_path=NULL
               WHERE pessoa_id=?""",
            (pessoa_id,)
        )
        afetados["evidencias"] = cur.rowcount

        # 6. Fontes OSINT — desvincula e limpa resumo identificador
        cur = conn.execute(
            """UPDATE fontes_osint SET
               pessoa_id=NULL, descricao_resumo='[ANONIMIZADO]'
               WHERE pessoa_id=?""",
            (pessoa_id,)
        )
        afetados["fontes_osint"] = cur.rowcount

    return afetados


def pessoas_multiplos_casos() -> List[Dict]:
    sql = """
        SELECT nome_completo, cpf, COUNT(DISTINCT caso_id) as qtd_casos,
               GROUP_CONCAT(DISTINCT caso_id) as casos_ids
        FROM pessoas
        GROUP BY LOWER(nome_completo)
        HAVING qtd_casos > 1
        ORDER BY qtd_casos DESC
    """
    with get_connection() as conn:
        rows = conn.execute(sql).fetchall()
        return [dict(r) for r in rows]


# =============================================
# ENDEREÇOS
# =============================================

def criar_endereco(pessoa_id: int, **kwargs) -> int:
    kwargs["pessoa_id"] = pessoa_id
    campos = ", ".join(kwargs.keys())
    placeholders = ", ".join("?" * len(kwargs))
    with get_connection() as conn:
        cur = conn.execute(
            f"INSERT INTO enderecos ({campos}) VALUES ({placeholders})",
            list(kwargs.values())
        )
        return cur.lastrowid


def listar_enderecos(pessoa_id: int) -> List[Dict]:
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT * FROM enderecos WHERE pessoa_id = ? ORDER BY id", (pessoa_id,)
        ).fetchall()
        return [dict(r) for r in rows]


def excluir_endereco(endereco_id: int) -> bool:
    with get_connection() as conn:
        conn.execute("DELETE FROM enderecos WHERE id = ?", (endereco_id,))
    return True


# =============================================
# CONTATOS
# =============================================

def criar_contato(pessoa_id: int, tipo: str, valor: str, **kwargs) -> int:
    kwargs.update({"pessoa_id": pessoa_id, "tipo": tipo, "valor": valor})
    campos = ", ".join(kwargs.keys())
    placeholders = ", ".join("?" * len(kwargs))
    with get_connection() as conn:
        cur = conn.execute(
            f"INSERT INTO contatos ({campos}) VALUES ({placeholders})",
            list(kwargs.values())
        )
        return cur.lastrowid


def listar_contatos(pessoa_id: int) -> List[Dict]:
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT * FROM contatos WHERE pessoa_id = ? ORDER BY tipo", (pessoa_id,)
        ).fetchall()
        return [dict(r) for r in rows]


def excluir_contato(contato_id: int) -> bool:
    with get_connection() as conn:
        conn.execute("DELETE FROM contatos WHERE id = ?", (contato_id,))
    return True


# =============================================
# VEÍCULOS
# =============================================

def criar_veiculo(pessoa_id: int, **kwargs) -> int:
    kwargs["pessoa_id"] = pessoa_id
    campos = ", ".join(kwargs.keys())
    placeholders = ", ".join("?" * len(kwargs))
    with get_connection() as conn:
        cur = conn.execute(
            f"INSERT INTO veiculos ({campos}) VALUES ({placeholders})",
            list(kwargs.values())
        )
        return cur.lastrowid


def listar_veiculos(pessoa_id: int) -> List[Dict]:
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT * FROM veiculos WHERE pessoa_id = ? ORDER BY id", (pessoa_id,)
        ).fetchall()
        return [dict(r) for r in rows]


def excluir_veiculo(veiculo_id: int) -> bool:
    with get_connection() as conn:
        conn.execute("DELETE FROM veiculos WHERE id = ?", (veiculo_id,))
    return True


# =============================================
# RELACIONAMENTOS
# =============================================

def criar_relacionamento(caso_id: int, pessoa_a_id: int, pessoa_b_id: int,
                          tipo_relacao: str, **kwargs) -> int:
    kwargs.update({
        "caso_id": caso_id,
        "pessoa_a_id": pessoa_a_id,
        "pessoa_b_id": pessoa_b_id,
        "tipo_relacao": tipo_relacao
    })
    campos = ", ".join(kwargs.keys())
    placeholders = ", ".join("?" * len(kwargs))
    with get_connection() as conn:
        cur = conn.execute(
            f"INSERT INTO relacionamentos ({campos}) VALUES ({placeholders})",
            list(kwargs.values())
        )
        return cur.lastrowid


def listar_relacionamentos(caso_id: int) -> List[Dict]:
    sql = """
        SELECT r.*, pa.nome_completo as nome_a, pb.nome_completo as nome_b
        FROM relacionamentos r
        JOIN pessoas pa ON r.pessoa_a_id = pa.id
        JOIN pessoas pb ON r.pessoa_b_id = pb.id
        WHERE r.caso_id = ?
        ORDER BY r.id
    """
    with get_connection() as conn:
        rows = conn.execute(sql, (caso_id,)).fetchall()
        return [dict(r) for r in rows]


def excluir_relacionamento(rel_id: int) -> bool:
    with get_connection() as conn:
        conn.execute("DELETE FROM relacionamentos WHERE id = ?", (rel_id,))
    return True


# =============================================
# EVIDÊNCIAS / TIMELINE
# =============================================

def criar_evidencia(caso_id: int, titulo: str, tipo: str = "Nota", **kwargs) -> int:
    kwargs.update({"caso_id": caso_id, "titulo": titulo, "tipo": tipo})
    campos = ", ".join(kwargs.keys())
    placeholders = ", ".join("?" * len(kwargs))
    with get_connection() as conn:
        cur = conn.execute(
            f"INSERT INTO evidencias_registros ({campos}) VALUES ({placeholders})",
            list(kwargs.values())
        )
        return cur.lastrowid


def listar_evidencias(caso_id: int) -> List[Dict]:
    sql = """
        SELECT e.*, p.nome_completo as nome_pessoa
        FROM evidencias_registros e
        LEFT JOIN pessoas p ON e.pessoa_id = p.id
        WHERE e.caso_id = ?
        ORDER BY e.data_ocorrencia DESC
    """
    with get_connection() as conn:
        rows = conn.execute(sql, (caso_id,)).fetchall()
        return [dict(r) for r in rows]


def excluir_evidencia(ev_id: int) -> bool:
    with get_connection() as conn:
        conn.execute("DELETE FROM evidencias_registros WHERE id = ?", (ev_id,))
    return True


# =============================================
# FONTES OSINT
# =============================================

def criar_fonte_osint(caso_id: int, tipo_fonte: str, titulo: str, **kwargs) -> int:
    kwargs.update({"caso_id": caso_id, "tipo_fonte": tipo_fonte, "titulo": titulo})
    campos = ", ".join(kwargs.keys())
    placeholders = ", ".join("?" * len(kwargs))
    with get_connection() as conn:
        cur = conn.execute(
            f"INSERT INTO fontes_osint ({campos}) VALUES ({placeholders})",
            list(kwargs.values())
        )
        return cur.lastrowid


def listar_fontes_osint(caso_id: int = None, pessoa_id: int = None,
                         busca: str = None) -> List[Dict]:
    sql = """
        SELECT f.*, c.titulo as titulo_caso, p.nome_completo as nome_pessoa
        FROM fontes_osint f
        LEFT JOIN casos c ON f.caso_id = c.id
        LEFT JOIN pessoas p ON f.pessoa_id = p.id
        WHERE 1=1
    """
    params = []
    if caso_id:
        sql += " AND f.caso_id = ?"
        params.append(caso_id)
    if pessoa_id:
        sql += " AND f.pessoa_id = ?"
        params.append(pessoa_id)
    if busca:
        sql += " AND (f.titulo LIKE ? OR f.url LIKE ? OR f.descricao_resumo LIKE ? OR f.tags LIKE ?)"
        b = f"%{busca}%"
        params.extend([b, b, b, b])
    sql += " ORDER BY f.created_at DESC"
    with get_connection() as conn:
        rows = conn.execute(sql, params).fetchall()
        return [dict(r) for r in rows]


def obter_fonte_osint(fonte_id: int) -> Optional[Dict]:
    with get_connection() as conn:
        row = conn.execute(
            "SELECT * FROM fontes_osint WHERE id = ?", (fonte_id,)
        ).fetchone()
        return dict(row) if row else None


def atualizar_fonte_osint(fonte_id: int, **kwargs) -> bool:
    kwargs["updated_at"] = datetime.now().isoformat()
    campos = ", ".join(f"{k} = ?" for k in kwargs)
    valores = list(kwargs.values()) + [fonte_id]
    with get_connection() as conn:
        conn.execute(f"UPDATE fontes_osint SET {campos} WHERE id = ?", valores)
    return True


def excluir_fonte_osint(fonte_id: int) -> bool:
    with get_connection() as conn:
        conn.execute("DELETE FROM fontes_osint WHERE id = ?", (fonte_id,))
    return True


def fontes_osint_recentes(limite: int = 10) -> List[Dict]:
    sql = """
        SELECT f.*, c.titulo as titulo_caso
        FROM fontes_osint f
        LEFT JOIN casos c ON f.caso_id = c.id
        ORDER BY f.created_at DESC LIMIT ?
    """
    with get_connection() as conn:
        rows = conn.execute(sql, (limite,)).fetchall()
        return [dict(r) for r in rows]


# =============================================
# INTELIGÊNCIA HISTÓRICA
# =============================================

def criar_inteligencia(tipo: str, titulo: str, descricao: str, **kwargs) -> int:
    kwargs.update({"tipo": tipo, "titulo": titulo, "descricao": descricao})
    campos = ", ".join(kwargs.keys())
    placeholders = ", ".join("?" * len(kwargs))
    with get_connection() as conn:
        cur = conn.execute(
            f"INSERT INTO inteligencia_historica ({campos}) VALUES ({placeholders})",
            list(kwargs.values())
        )
        return cur.lastrowid


def listar_inteligencia(caso_id: int = None, busca: str = None) -> List[Dict]:
    sql = """
        SELECT i.*, c.titulo as titulo_caso, p.nome_completo as nome_pessoa
        FROM inteligencia_historica i
        LEFT JOIN casos c ON i.caso_id = c.id
        LEFT JOIN pessoas p ON i.pessoa_id = p.id
        WHERE 1=1
    """
    params = []
    if caso_id:
        sql += " AND i.caso_id = ?"
        params.append(caso_id)
    if busca:
        sql += " AND (i.titulo LIKE ? OR i.descricao LIKE ? OR i.tags LIKE ?)"
        b = f"%{busca}%"
        params.extend([b, b, b])
    sql += " ORDER BY i.created_at DESC"
    with get_connection() as conn:
        rows = conn.execute(sql, params).fetchall()
        return [dict(r) for r in rows]


def excluir_inteligencia(intel_id: int) -> bool:
    with get_connection() as conn:
        conn.execute("DELETE FROM inteligencia_historica WHERE id = ?", (intel_id,))
    return True


# =============================================
# BUSCA FULL-TEXT GLOBAL
# =============================================

def busca_global(termo: str) -> Dict[str, List[Dict]]:
    """Busca em todas as tabelas principais."""
    t = f"%{termo}%"
    resultados = {}
    with get_connection() as conn:
        resultados["casos"] = [dict(r) for r in conn.execute(
            "SELECT id, titulo, status, numero_caso FROM casos WHERE titulo LIKE ? OR descricao LIKE ? OR tags LIKE ?",
            (t, t, t)
        ).fetchall()]
        resultados["pessoas"] = [dict(r) for r in conn.execute(
            """SELECT p.id, p.nome_completo, p.cpf, c.titulo as caso
               FROM pessoas p LEFT JOIN casos c ON p.caso_id=c.id
               WHERE p.nome_completo LIKE ? OR p.cpf LIKE ? OR p.apelidos LIKE ?
                  OR p.profissao LIKE ? OR p.empresa LIKE ? OR p.tags_inteligencia LIKE ?
                  OR p.email LIKE ? OR p.telefone LIKE ?""",
            (t, t, t, t, t, t, t, t)
        ).fetchall()]
        resultados["enderecos"] = [dict(r) for r in conn.execute(
            """SELECT e.id, e.logradouro, e.bairro, e.cidade, e.estado, e.cep,
                      p.nome_completo as pessoa, c.titulo as caso
               FROM enderecos e
               LEFT JOIN pessoas p ON e.pessoa_id=p.id
               LEFT JOIN casos c ON p.caso_id=c.id
               WHERE e.logradouro LIKE ? OR e.bairro LIKE ? OR e.cidade LIKE ?
                  OR e.cep LIKE ? OR e.observacoes LIKE ?""",
            (t, t, t, t, t)
        ).fetchall()]
        resultados["contatos"] = [dict(r) for r in conn.execute(
            """SELECT ct.id, ct.tipo, ct.valor,
                      p.nome_completo as pessoa, c.titulo as caso
               FROM contatos ct
               LEFT JOIN pessoas p ON ct.pessoa_id=p.id
               LEFT JOIN casos c ON p.caso_id=c.id
               WHERE ct.valor LIKE ? OR ct.observacoes LIKE ?""",
            (t, t)
        ).fetchall()]
        resultados["veiculos"] = [dict(r) for r in conn.execute(
            """SELECT v.id, v.placa, v.marca, v.modelo, v.cor, v.ano,
                      p.nome_completo as pessoa, c.titulo as caso
               FROM veiculos v
               LEFT JOIN pessoas p ON v.pessoa_id=p.id
               LEFT JOIN casos c ON p.caso_id=c.id
               WHERE v.placa LIKE ? OR v.marca LIKE ? OR v.modelo LIKE ?
                  OR v.cor LIKE ? OR v.chassi LIKE ? OR v.observacoes LIKE ?""",
            (t, t, t, t, t, t)
        ).fetchall()]
        resultados["relacionamentos"] = [dict(r) for r in conn.execute(
            """SELECT r.id, r.tipo_relacao, r.forca, r.descricao,
                      pa.nome_completo as pessoa_a, pb.nome_completo as pessoa_b,
                      c.titulo as caso
               FROM relacionamentos r
               LEFT JOIN pessoas pa ON r.pessoa_a_id=pa.id
               LEFT JOIN pessoas pb ON r.pessoa_b_id=pb.id
               LEFT JOIN casos c ON r.caso_id=c.id
               WHERE r.tipo_relacao LIKE ? OR r.descricao LIKE ?""",
            (t, t)
        ).fetchall()]
        resultados["fontes_osint"] = [dict(r) for r in conn.execute(
            """SELECT f.id, f.titulo, f.url, f.tipo_fonte, c.titulo as caso
               FROM fontes_osint f LEFT JOIN casos c ON f.caso_id=c.id
               WHERE f.titulo LIKE ? OR f.url LIKE ? OR f.descricao_resumo LIKE ? OR f.tags LIKE ?""",
            (t, t, t, t)
        ).fetchall()]
        resultados["evidencias"] = [dict(r) for r in conn.execute(
            """SELECT e.id, e.titulo, e.tipo, c.titulo as caso
               FROM evidencias_registros e LEFT JOIN casos c ON e.caso_id=c.id
               WHERE e.titulo LIKE ? OR e.descricao LIKE ? OR e.tags LIKE ?""",
            (t, t, t)
        ).fetchall()]
        resultados["inteligencia"] = [dict(r) for r in conn.execute(
            "SELECT id, titulo, tipo, tags FROM inteligencia_historica WHERE titulo LIKE ? OR descricao LIKE ? OR tags LIKE ?",
            (t, t, t)
        ).fetchall()]
    return resultados


# =============================================
# PERFIL COMPORTAMENTAL (HEXACO + Dark Triad)
# =============================================

def obter_perfil_comportamental(pessoa_id: int) -> Optional[Dict]:
    with get_connection() as conn:
        row = conn.execute(
            "SELECT * FROM perfil_comportamental WHERE pessoa_id = ?", (pessoa_id,)
        ).fetchone()
        return dict(row) if row else None


def salvar_perfil_comportamental(
    pessoa_id: int,
    flags_h: list, flags_e: list, flags_x: list,
    flags_a: list, flags_c: list, flags_o: list,
    flags_narcisismo: list, flags_maquiavelismo: list, flags_psicopatia: list,
    evidencias: dict, analista: str = None, notas: str = None
):
    import json
    sql_insert = """
        INSERT INTO perfil_comportamental
            (pessoa_id, flags_h, flags_e, flags_x, flags_a, flags_c, flags_o,
             flags_narcisismo, flags_maquiavelismo, flags_psicopatia,
             evidencias, analista, notas, updated_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, datetime('now'))
        ON CONFLICT(pessoa_id) DO UPDATE SET
            flags_h=excluded.flags_h, flags_e=excluded.flags_e,
            flags_x=excluded.flags_x, flags_a=excluded.flags_a,
            flags_c=excluded.flags_c, flags_o=excluded.flags_o,
            flags_narcisismo=excluded.flags_narcisismo,
            flags_maquiavelismo=excluded.flags_maquiavelismo,
            flags_psicopatia=excluded.flags_psicopatia,
            evidencias=excluded.evidencias,
            analista=excluded.analista, notas=excluded.notas,
            updated_at=datetime('now')
    """
    with get_connection() as conn:
        conn.execute(sql_insert, (
            pessoa_id,
            json.dumps(flags_h), json.dumps(flags_e),
            json.dumps(flags_x), json.dumps(flags_a),
            json.dumps(flags_c), json.dumps(flags_o),
            json.dumps(flags_narcisismo), json.dumps(flags_maquiavelismo),
            json.dumps(flags_psicopatia),
            json.dumps(evidencias),
            analista or None, notas or None
        ))


# =============================================
# LGPD
# =============================================

def registros_lgpd_sensiveis() -> Dict[str, List[Dict]]:
    with get_connection() as conn:
        casos = [dict(r) for r in conn.execute(
            """SELECT id, titulo, sensibilidade_lgpd, prazo_retencao_dias,
                      date(created_at, '+' || prazo_retencao_dias || ' days') as expira_em
               FROM casos WHERE sensibilidade_lgpd IN ('Sensível','Crítico')
               ORDER BY sensibilidade_lgpd DESC"""
        ).fetchall()]
        pessoas = [dict(r) for r in conn.execute(
            """SELECT p.id, p.nome_completo, p.sensibilidade_lgpd, p.prazo_retencao_dias,
                      c.titulo as caso,
                      date(p.created_at, '+' || p.prazo_retencao_dias || ' days') as expira_em
               FROM pessoas p LEFT JOIN casos c ON p.caso_id=c.id
               WHERE p.sensibilidade_lgpd IN ('Sensível','Crítico')
               ORDER BY p.sensibilidade_lgpd DESC"""
        ).fetchall()]
    return {"casos": casos, "pessoas": pessoas}


# =============================================
# CONTATOS DO CASO
# =============================================

def criar_contato_caso(caso_id: int, categoria: str, nome: str,
                       organizacao: str = None, cargo: str = None,
                       telefone: str = None, email: str = None,
                       whatsapp: str = None, telegram: str = None,
                       nivel_confianca: str = "Médio",
                       disponibilidade: str = "Disponível",
                       forma_contato_pref: str = None,
                       ultima_ativacao: str = None,
                       notas: str = None, tags: str = None) -> int:
    sql = """INSERT INTO contatos_caso
             (caso_id, categoria, nome, organizacao, cargo, telefone, email,
              whatsapp, telegram, nivel_confianca, disponibilidade,
              forma_contato_pref, ultima_ativacao, notas, tags)
             VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)"""
    with get_connection() as conn:
        cur = conn.execute(sql, (caso_id, categoria, nome, organizacao, cargo,
                                  telefone, email, whatsapp, telegram,
                                  nivel_confianca, disponibilidade,
                                  forma_contato_pref, ultima_ativacao,
                                  notas, tags))
        return cur.lastrowid


def listar_contatos_caso(caso_id: int = None, categoria: str = None,
                          nivel_confianca: str = None,
                          disponibilidade: str = None,
                          busca: str = None) -> List[Dict]:
    sql = "SELECT * FROM contatos_caso WHERE 1=1"
    params: list = []
    if caso_id:
        sql += " AND caso_id=?"; params.append(caso_id)
    if categoria and categoria != "Todas":
        sql += " AND categoria=?"; params.append(categoria)
    if nivel_confianca and nivel_confianca != "Todos":
        sql += " AND nivel_confianca=?"; params.append(nivel_confianca)
    if disponibilidade and disponibilidade != "Todas":
        sql += " AND disponibilidade=?"; params.append(disponibilidade)
    if busca:
        sql += " AND (nome LIKE ? OR organizacao LIKE ? OR notas LIKE ? OR tags LIKE ?)"
        b = f"%{busca}%"
        params += [b, b, b, b]
    sql += " ORDER BY categoria, nome"
    with get_connection() as conn:
        return [dict(r) for r in conn.execute(sql, params).fetchall()]


def atualizar_contato_caso(contato_id: int, **kwargs) -> None:
    now = datetime.now().isoformat()
    kwargs["updated_at"] = now
    sets = ", ".join(f"{k}=?" for k in kwargs)
    vals = list(kwargs.values()) + [contato_id]
    with get_connection() as conn:
        conn.execute(f"UPDATE contatos_caso SET {sets} WHERE id=?", vals)


def excluir_contato_caso(contato_id: int) -> None:
    with get_connection() as conn:
        conn.execute("DELETE FROM contatos_caso WHERE id=?", (contato_id,))


def registros_prazo_vencido() -> Dict[str, List[Dict]]:
    hoje = date.today().isoformat()
    with get_connection() as conn:
        casos = [dict(r) for r in conn.execute(
            """SELECT id, titulo, sensibilidade_lgpd, prazo_retencao_dias,
                      date(created_at, '+' || prazo_retencao_dias || ' days') as expira_em
               FROM casos
               WHERE date(created_at, '+' || prazo_retencao_dias || ' days') < ?""",
            (hoje,)
        ).fetchall()]
        pessoas = [dict(r) for r in conn.execute(
            """SELECT p.id, p.nome_completo, p.prazo_retencao_dias,
                      c.titulo as caso,
                      date(p.created_at, '+' || p.prazo_retencao_dias || ' days') as expira_em
               FROM pessoas p LEFT JOIN casos c ON p.caso_id=c.id
               WHERE date(p.created_at, '+' || p.prazo_retencao_dias || ' days') < ?""",
            (hoje,)
        ).fetchall()]
    return {"casos": casos, "pessoas": pessoas}
