# ⚡ RecomendeMe Intelligence — Case OSINT
> Plataforma profissional de gestão de casos investigativos com inteligência de fontes abertas (OSINT).  
> Desenvolvida para detetives particulares, investigadores corporativos e analistas de inteligência no Brasil


![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)
![Python](https://img.shields.io/badge/Python-3.11+-green.svg)
![Streamlit](https://img.shields.io/badge/Streamlit-1.x-red.svg)
![SQLite](https://img.shields.io/badge/Database-SQLite-lightgrey.svg)

---
### 🔍 O que é
O **RecomendeMe Intelligence** é uma aplicação web que roda 100% localmente na sua máquina. Ela centraliza toda a gestão de casos investigativos: pessoas investigadas, relacionamentos, fontes OSINT, timeline de evidências, análise comportamental e exportação de relatórios em PDF.
Seus dados **nunca saem da sua máquina** — sem nuvem, sem servidor externo.
---

![RecomendeMe Inteligence](https://i.ibb.co/Zz83Hyp1/Chat-GPT-Image-16-de-jun-de-2026-19-12-32.png)

## 🧩 Módulos
| Módulo | Descrição |
|--------|-----------|
| ⚡ **Dashboard** | Visão executiva com métricas, casos ativos e alertas LGPD |
| 📁 **Casos** | Criação e gestão de casos com número, tipo, cliente e status |
| 👤 **Pessoas** | Perfilamento: documentos, endereços, veículos, redes sociais |
| 🌐 **Fontes OSINT** | Cadastro de links, notícias, processos e redes sociais com nível de confiabilidade |
| ⏱️ **Timeline** | Feed cronológico de evidências e registros por caso |
| 🧠 **Inteligência** | Busca global e análise histórica por caso |
| 🕸️ **Grafo** | Mapa visual interativo de relacionamentos entre pessoas |
| 🧠 **Perfil Comportamental** | Avaliação HEXACO + Dark Triad com score de risco composto |
| 📇 **Contatos do Caso** | Rede de apoio: jornalistas, policiais, procuradores, informantes |
| ⚖️ **LGPD** | Controle de sensibilidade, prazos de retenção e anonimização |
| 📄 **Exportar PDF** | Relatório profissional completo do caso |
---
## 🚀 Como rodar
### Pré-requisitos
- Python 3.11 ou superior
- pip
### Passo a passo
```bash
# 1. Clone o repositório
git clone https://github.com/RecomendeMe-Intel/RecomendeMe-Intel-Investigation.git
cd RecomendeMe-Intel-Investigation/osint-app

# 2. Instale as dependências
pip install -r requirements.txt

# 3. (Opcional) Carregue um caso de demonstração
python seed_demo.py

# 4. Inicie o app
streamlit run app.py --server.port 5000
python seed_demo.py

# 4. Inicie o app
streamlit run app.py --server.port 5000
streamlit run app.py --server.port 5000

Acesse em: http://localhost:5000

### 🔒 Privacidade e LGPD

Roda 100% local — nenhum dado enviado para fora
Banco de dados SQLite em arquivo único na sua máquina
Módulo LGPD nativo: sensibilidade de dados, prazos de retenção e anonimização automática

### 🧠 Perfil Comportamental
Avalia pessoas investigadas com base em evidências OSINT observáveis:

HEXACO: Honesty-Humility, Emotionality, eXtraversion, Agreeableness, Conscientiousness, Openness
Dark Triad: Narcisismo, Maquiavelismo, Psicopatia
Score de Risco Composto: (10-H)×0.35 + N×0.20 + M×0.25 + P×0.20

### 🤝 Contribuindo
Fork o projeto
Crie uma branch: git checkout -b feature/minha-feature
Commit: git commit -m 'feat: adiciona minha feature'
Push: git push origin feature/minha-feature
Abra um Pull Request

⚠️ Uso Responsável
Esta ferramenta é destinada a uso legal e ético por profissionais de investigação e segurança.
O uso para fins ilegais, perseguição ou violação de privacidade é proibido e de responsabilidade exclusiva do usuário.

Desenvolvido em conformidade com a LGPD — Lei nº 13.709/2018.


