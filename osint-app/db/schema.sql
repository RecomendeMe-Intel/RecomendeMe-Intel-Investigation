-- RecomendeMe Intelligence - Case OSINT
-- Schema completo do banco de dados SQLite
-- Preparado para migração futura ao PostgreSQL

PRAGMA foreign_keys = ON;
PRAGMA journal_mode = WAL;

-- =============================================
-- CASOS
-- =============================================
CREATE TABLE IF NOT EXISTS casos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    titulo TEXT NOT NULL,
    numero_caso TEXT UNIQUE,
    descricao TEXT,
    status TEXT NOT NULL DEFAULT 'Ativo' CHECK(status IN ('Ativo', 'Arquivado', 'Concluído', 'Suspenso')),
    prioridade TEXT NOT NULL DEFAULT 'Média' CHECK(prioridade IN ('Alta', 'Média', 'Baixa')),
    tipo_investigacao TEXT,
    cliente TEXT,
    responsavel TEXT,
    data_abertura TEXT NOT NULL DEFAULT (date('now')),
    data_encerramento TEXT,
    sensibilidade_lgpd TEXT NOT NULL DEFAULT 'Normal' CHECK(sensibilidade_lgpd IN ('Normal', 'Sensível', 'Crítico')),
    prazo_retencao_dias INTEGER DEFAULT 1825,
    observacoes TEXT,
    tags TEXT,
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    updated_at TEXT NOT NULL DEFAULT (datetime('now'))
);

-- =============================================
-- PESSOAS
-- =============================================
CREATE TABLE IF NOT EXISTS pessoas (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    caso_id INTEGER NOT NULL REFERENCES casos(id) ON DELETE CASCADE,
    nome_completo TEXT NOT NULL,
    nome_social TEXT,
    apelidos TEXT,
    cpf TEXT,
    rg TEXT,
    data_nascimento TEXT,
    nacionalidade TEXT DEFAULT 'Brasileira',
    naturalidade TEXT,
    estado_civil TEXT,
    profissao TEXT,
    empresa TEXT,
    cargo TEXT,
    email TEXT,
    telefone TEXT,
    foto_path TEXT,
    instagram TEXT,
    facebook TEXT,
    twitter TEXT,
    linkedin TEXT,
    tiktok TEXT,
    outros_perfis TEXT,
    nivel_risco TEXT DEFAULT 'Indefinido' CHECK(nivel_risco IN ('Indefinido', 'Baixo', 'Médio', 'Alto', 'Crítico')),
    tags_inteligencia TEXT,
    notas TEXT,
    sensibilidade_lgpd TEXT NOT NULL DEFAULT 'Normal' CHECK(sensibilidade_lgpd IN ('Normal', 'Sensível', 'Crítico')),
    prazo_retencao_dias INTEGER DEFAULT 1825,
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    updated_at TEXT NOT NULL DEFAULT (datetime('now'))
);

-- =============================================
-- ENDERECOS
-- =============================================
CREATE TABLE IF NOT EXISTS enderecos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    pessoa_id INTEGER NOT NULL REFERENCES pessoas(id) ON DELETE CASCADE,
    tipo TEXT DEFAULT 'Residencial' CHECK(tipo IN ('Residencial', 'Comercial', 'Outro')),
    logradouro TEXT,
    numero TEXT,
    complemento TEXT,
    bairro TEXT,
    cidade TEXT,
    estado TEXT,
    cep TEXT,
    pais TEXT DEFAULT 'Brasil',
    confirmado INTEGER DEFAULT 0,
    observacoes TEXT,
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
);

-- =============================================
-- CONTATOS
-- =============================================
CREATE TABLE IF NOT EXISTS contatos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    pessoa_id INTEGER NOT NULL REFERENCES pessoas(id) ON DELETE CASCADE,
    tipo TEXT NOT NULL CHECK(tipo IN ('Telefone', 'E-mail', 'WhatsApp', 'Telegram', 'Outros')),
    valor TEXT NOT NULL,
    confirmado INTEGER DEFAULT 0,
    observacoes TEXT,
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
);

-- =============================================
-- VEICULOS
-- =============================================
CREATE TABLE IF NOT EXISTS veiculos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    pessoa_id INTEGER NOT NULL REFERENCES pessoas(id) ON DELETE CASCADE,
    placa TEXT,
    marca TEXT,
    modelo TEXT,
    ano INTEGER,
    cor TEXT,
    chassi TEXT,
    renavam TEXT,
    tipo TEXT DEFAULT 'Automóvel',
    observacoes TEXT,
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
);

-- =============================================
-- RELACIONAMENTOS (pessoa → pessoa)
-- =============================================
CREATE TABLE IF NOT EXISTS relacionamentos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    caso_id INTEGER NOT NULL REFERENCES casos(id) ON DELETE CASCADE,
    pessoa_a_id INTEGER NOT NULL REFERENCES pessoas(id) ON DELETE CASCADE,
    pessoa_b_id INTEGER NOT NULL REFERENCES pessoas(id) ON DELETE CASCADE,
    tipo_relacao TEXT NOT NULL,
    descricao TEXT,
    forca TEXT DEFAULT 'Confirmado' CHECK(forca IN ('Confirmado', 'Suspeito', 'Possível')),
    bidirecional INTEGER DEFAULT 1,
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    CHECK(pessoa_a_id != pessoa_b_id)
);

-- =============================================
-- EVIDENCIAS / REGISTROS (Timeline)
-- =============================================
CREATE TABLE IF NOT EXISTS evidencias_registros (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    caso_id INTEGER NOT NULL REFERENCES casos(id) ON DELETE CASCADE,
    pessoa_id INTEGER REFERENCES pessoas(id) ON DELETE SET NULL,
    tipo TEXT NOT NULL DEFAULT 'Nota' CHECK(tipo IN ('Nota', 'Upload', 'OSINT', 'Relatório', 'Áudio', 'Foto', 'Vídeo', 'Documento', 'Outros')),
    titulo TEXT NOT NULL,
    descricao TEXT,
    arquivo_path TEXT,
    data_ocorrencia TEXT NOT NULL DEFAULT (datetime('now')),
    relevancia TEXT DEFAULT 'Normal' CHECK(relevancia IN ('Baixa', 'Normal', 'Alta', 'Crítica')),
    verificado INTEGER DEFAULT 0,
    tags TEXT,
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
);

-- =============================================
-- FONTES OSINT (Principal - Nova tabela)
-- =============================================
CREATE TABLE IF NOT EXISTS fontes_osint (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    caso_id INTEGER NOT NULL REFERENCES casos(id) ON DELETE CASCADE,
    pessoa_id INTEGER REFERENCES pessoas(id) ON DELETE SET NULL,
    tipo_fonte TEXT NOT NULL CHECK(tipo_fonte IN (
        'Notícia', 'Instagram', 'Facebook', 'Twitter/X', 'TikTok',
        'YouTube', 'Diário Oficial', 'Receita Federal',
        'Processo Judicial', 'LinkedIn', 'Outros'
    )),
    titulo TEXT NOT NULL,
    url TEXT,
    data_publicacao TEXT,
    data_captura TEXT NOT NULL DEFAULT (date('now')),
    descricao_resumo TEXT,
    confiabilidade TEXT NOT NULL DEFAULT 'Média' CHECK(confiabilidade IN ('Alta', 'Média', 'Baixa')),
    tags TEXT,
    print_screen TEXT,
    verificado INTEGER DEFAULT 0,
    relevante INTEGER DEFAULT 0,
    -- Preparado para futura integração com IA
    resumo_ia TEXT,
    sentimento_ia TEXT,
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    updated_at TEXT NOT NULL DEFAULT (datetime('now'))
);

-- =============================================
-- INTELIGÊNCIA HISTÓRICA
-- =============================================
CREATE TABLE IF NOT EXISTS inteligencia_historica (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    caso_id INTEGER REFERENCES casos(id) ON DELETE SET NULL,
    pessoa_id INTEGER REFERENCES pessoas(id) ON DELETE SET NULL,
    tipo TEXT NOT NULL CHECK(tipo IN ('Análise', 'Conexão', 'Padrão', 'Alerta', 'Conclusão', 'Outros')),
    titulo TEXT NOT NULL,
    descricao TEXT NOT NULL,
    tags TEXT,
    nivel_confianca TEXT DEFAULT 'Médio' CHECK(nivel_confianca IN ('Baixo', 'Médio', 'Alto')),
    analista TEXT,
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    updated_at TEXT NOT NULL DEFAULT (datetime('now'))
);

-- =============================================
-- ÍNDICES para performance
-- =============================================
CREATE INDEX IF NOT EXISTS idx_pessoas_caso ON pessoas(caso_id);
CREATE INDEX IF NOT EXISTS idx_enderecos_pessoa ON enderecos(pessoa_id);
CREATE INDEX IF NOT EXISTS idx_contatos_pessoa ON contatos(pessoa_id);
CREATE INDEX IF NOT EXISTS idx_veiculos_pessoa ON veiculos(pessoa_id);
CREATE INDEX IF NOT EXISTS idx_relacionamentos_caso ON relacionamentos(caso_id);
CREATE INDEX IF NOT EXISTS idx_evidencias_caso ON evidencias_registros(caso_id);
CREATE INDEX IF NOT EXISTS idx_fontes_caso ON fontes_osint(caso_id);
CREATE INDEX IF NOT EXISTS idx_fontes_pessoa ON fontes_osint(pessoa_id);
CREATE INDEX IF NOT EXISTS idx_inteligencia_caso ON inteligencia_historica(caso_id);

-- =============================================
-- PERFIL COMPORTAMENTAL (HEXACO + Dark Triad)
-- =============================================
CREATE TABLE IF NOT EXISTS perfil_comportamental (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    pessoa_id INTEGER NOT NULL UNIQUE,
    flags_h TEXT NOT NULL DEFAULT '[]',
    flags_e TEXT NOT NULL DEFAULT '[]',
    flags_x TEXT NOT NULL DEFAULT '[]',
    flags_a TEXT NOT NULL DEFAULT '[]',
    flags_c TEXT NOT NULL DEFAULT '[]',
    flags_o TEXT NOT NULL DEFAULT '[]',
    flags_narcisismo TEXT NOT NULL DEFAULT '[]',
    flags_maquiavelismo TEXT NOT NULL DEFAULT '[]',
    flags_psicopatia TEXT NOT NULL DEFAULT '[]',
    evidencias TEXT NOT NULL DEFAULT '{}',
    analista TEXT,
    notas TEXT,
    updated_at TEXT NOT NULL DEFAULT (datetime('now')),
    FOREIGN KEY (pessoa_id) REFERENCES pessoas(id) ON DELETE CASCADE
);

-- =============================================
-- CONTATOS DO CASO (Rede de Apoio Investigativo)
-- =============================================
CREATE TABLE IF NOT EXISTS contatos_caso (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    caso_id INTEGER NOT NULL REFERENCES casos(id) ON DELETE CASCADE,
    categoria TEXT NOT NULL DEFAULT 'Outros' CHECK(categoria IN (
        'Jornalista', 'Investigador', 'Detetive', 'Policial',
        'Procurador', 'Promotor', 'Advogado', 'Perito',
        'Fonte Anônima', 'Informante', 'Colaborador', 'Outros'
    )),
    nome TEXT NOT NULL,
    organizacao TEXT,
    cargo TEXT,
    telefone TEXT,
    email TEXT,
    whatsapp TEXT,
    telegram TEXT,
    nivel_confianca TEXT NOT NULL DEFAULT 'Médio' CHECK(nivel_confianca IN ('Alto', 'Médio', 'Baixo', 'Desconhecido')),
    disponibilidade TEXT NOT NULL DEFAULT 'Disponível' CHECK(disponibilidade IN ('Disponível', 'Contatar com Cautela', 'Indisponível')),
    forma_contato_pref TEXT,
    ultima_ativacao TEXT,
    notas TEXT,
    tags TEXT,
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    updated_at TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE INDEX IF NOT EXISTS idx_contatos_caso_caso ON contatos_caso(caso_id);
CREATE INDEX IF NOT EXISTS idx_contatos_caso_cat ON contatos_caso(categoria);

-- =============================================
-- FULL-TEXT SEARCH (FTS5)
-- =============================================
CREATE VIRTUAL TABLE IF NOT EXISTS fts_global USING fts5(
    tabela,
    registro_id UNINDEXED,
    caso_id UNINDEXED,
    texto,
    content='',
    tokenize='unicode61'
);
