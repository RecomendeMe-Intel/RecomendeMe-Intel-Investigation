# ⚡ RecomendeMe Intelligence — Case OSINT

> Plataforma profissional de gestão de casos investigativos com inteligência de fontes abertas (OSINT). Desenvolvida para detetives particulares, investigadores corporativos, jornalistas investigativos e analistas de inteligência no Brasil.

![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)
![Python](https://img.shields.io/badge/Python-3.11+-green.svg)
![Streamlit](https://img.shields.io/badge/Streamlit-1.58-red.svg)
![SQLite](https://img.shields.io/badge/Database-SQLite-lightgrey.svg)

---

## 📋 Sobre o Projeto

O **RecomendeMe Intelligence** é uma aplicação web local que centraliza toda a gestão de casos investigativos: pessoas, relacionamentos, fontes OSINT, timeline de evidências, análise comportamental e exportação de relatórios em PDF.

Roda 100% localmente — seus dados nunca saem da sua máquina.

---

## 🧩 Módulos

| Módulo | Descrição |
|--------|-----------|
| ⚡ **Dashboard** | Visão executiva com métricas, casos ativos e alertas LGPD |
| 📁 **Casos** | Criação e gestão de casos investigativos com número, tipo, cliente e status |
| 👤 **Pessoas** | Perfilamento rico: documentos, endereços, veículos, redes sociais, fotos |
| 🌐 **Fontes OSINT** | Cadastro de links, notícias, processos, redes sociais com confiabilidade |
| ⏱️ **Timeline** | Feed cronológico de evidências e registros por caso |
| 🧠 **Inteligência** | Busca global + análise e inteligência histórica por caso |
| 🕸️ **Grafo** | Mapa visual de relacionamentos entre pessoas (rede interativa) |
| 🧠 **Perfil Comportamental** | Avaliação HEXACO + Dark Triad com score de risco composto |
| 📇 **Contatos** | Rede de apoio: jornalistas, policiais, procuradores, fontes, informantes |
| ⚖️ **LGPD** | Controle de sensibilidade, prazos de retenção e conformidade |
| 📄 **Exportar PDF** | Relatório profissional completo com todos os dados do caso |

---

## 🚀 Instalação

### Pré-requisitos
- Python 3.11 ou superior
- pip

### 1. Clone o repositório
```bash
git clone https://github.com/seu-usuario/recomendeme-intelligence.git
cd recomendeme-intelligence/osint-app
```

### 2. Instale as dependências
```bash
pip install -r requirements.txt
```

### 3. (Opcional) Popule com dados de demonstração
```bash
python seed_demo.py
```

### 4. Inicie o app
```bash
streamlit run app.py --server.port 5000
```

Acesse em: **http://localhost:5000**

---

## 📁 Estrutura do Projeto

```
osint-app/
├── app.py                  # Entrada principal + roteamento Streamlit
├── requirements.txt        # Dependências Python
├── seed_demo.py            # Script de dados demo (opcional)
├── LICENSE                 # Licença MIT
│
├── db/
│   ├── database.py         # Camada de dados (CRUD SQLite)
│   └── schema.sql          # Schema do banco de dados
│
├── modules/
│   ├── dashboard.py        # Módulo Dashboard
│   ├── casos.py            # Módulo Casos
│   ├── pessoas.py          # Módulo Pessoas
│   ├── fontes_osint.py     # Módulo Fontes OSINT
│   ├── timeline.py         # Módulo Timeline
│   ├── inteligencia.py     # Módulo Inteligência
│   ├── grafo.py            # Módulo Grafo de Relacionamentos
│   ├── perfil_comportamental.py  # Módulo HEXACO + Dark Triad
│   ├── contatos_caso.py    # Módulo Contatos do Caso
│   └── lgpd.py             # Módulo LGPD
│
├── utils/
│   └── pdf_export.py       # Gerador de relatórios PDF
│
├── assets/                 # Uploads, prints, relatórios (ignorado pelo git)
└── data/                   # Banco SQLite local (ignorado pelo git)
```

---

## 🔒 Privacidade e Segurança

- **100% local**: nenhum dado é enviado para servidores externos
- **SQLite**: banco de dados em arquivo único na sua máquina
- **LGPD**: módulo nativo de controle de sensibilidade e prazos de retenção
- **`data/` e `*.db` estão no `.gitignore`**: seus dados nunca são commitados acidentalmente

---

## 🧠 Perfil Comportamental (HEXACO + Dark Triad)

O módulo de análise comportamental permite avaliar pessoas investigadas com base em evidências OSINT observáveis:

- **HEXACO**: Honesty-Humility, Emotionality, eXtraversion, Agreeableness, Conscientiousness, Openness
- **Dark Triad**: Narcisismo, Maquiavelismo, Psicopatia
- **Score de Risco Composto**: `(10-H)×0.35 + N×0.20 + M×0.25 + P×0.20`
- Gráficos radar, gauge e evidências linkadas por dimensão

---

## 📊 Grafo de Relacionamentos

Visualização interativa da rede de pessoas por caso:
- Coloração por **nível de risco** ou **tipo de papel**
- Espessura das arestas por **força do relacionamento** (Confirmado / Suspeito / Possível)
- Layout automático por força dirigida

---

## 🤝 Contribuindo

Contribuições são bem-vindas!

1. Fork o projeto
2. Crie uma branch: `git checkout -b feature/minha-feature`
3. Commit: `git commit -m 'feat: adiciona minha feature'`
4. Push: `git push origin feature/minha-feature`
5. Abra um Pull Request

---

## ⚠️ Aviso de Uso Responsável

Esta ferramenta é destinada a **uso legal e ético** por profissionais de investigação, segurança e jornalismo. O uso para fins ilegais, perseguição, assédio ou violação de privacidade é proibido e de responsabilidade exclusiva do usuário.

O projeto respeita os princípios da **LGPD (Lei Geral de Proteção de Dados — Lei nº 13.709/2018)**.

---

## 📄 Licença

Distribuído sob a licença **MIT**. Veja [LICENSE](LICENSE) para mais detalhes.

---

<div align="center">
  <strong>⚡ RecomendeMe Intelligence</strong><br>
  Feito no Brasil 🇧🇷 para investigadores brasileiros
</div>
