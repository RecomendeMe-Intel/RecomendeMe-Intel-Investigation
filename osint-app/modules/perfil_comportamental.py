"""
RecomendeMe Intelligence - Perfil Comportamental (HEXACO + Dark Triad)
Avaliação baseada em evidências OSINT observáveis por dimensão.
"""

import json
import pandas as _pd  # noqa: F401 — força inicialização completa antes do plotly (pandas 3.x + plotly 6.x)
import streamlit as st
import plotly.graph_objects as go
from db.database import obter_perfil_comportamental, salvar_perfil_comportamental

# ─────────────────────────────────────────────
# ESTRUTURA DOS INDICADORES
# ─────────────────────────────────────────────

HEXACO = {
    "H": {
        "nome": "Honesty-Humility",
        "desc": "Honestidade e Humildade",
        "icone": "⚖️",
        "cor": "#EF4444",
        "risco_inverso": True,
        "indicadores": [
            "Patrimônio ou estilo de vida incompatível com renda declarada",
            "Declarações públicas contraditadas por documentos rastreados",
            "Histórico de quebra de acordos ou contratos com parceiros",
            "Autopromoção com afirmações grandiosas não verificáveis",
            "Uso documentado de laranjas, testas-de-ferro ou intermediários ocultos",
            "Processos por fraude, estelionato ou desonestidade documentados",
        ],
    },
    "E": {
        "nome": "Emotionality",
        "desc": "Emocionalidade",
        "icone": "💭",
        "cor": "#8B5CF6",
        "risco_inverso": False,
        "indicadores": [
            "Reações emocionais intensas documentadas publicamente",
            "Comportamento ansioso ou instável sob pressão pública",
            "Dependência emocional de figuras protetoras ou líderes",
            "Decisões impulsivas documentadas em momentos de tensão",
            "Volatilidade emocional em depoimentos, gravações ou testemunhos",
        ],
    },
    "X": {
        "nome": "eXtraversion",
        "desc": "Extroversão",
        "icone": "🌐",
        "cor": "#22C55E",
        "risco_inverso": False,
        "indicadores": [
            "Exposição pública sistemática e autogerenciada (eventos, mídia, redes)",
            "Posições de liderança em múltiplas organizações simultaneamente",
            "Rede social ampla e diversificada nas fontes OSINT",
            "Frequência documentada em ambientes de alto poder ou elite",
            "Comunicação pública prolífica: entrevistas, posts, manifestações",
        ],
    },
    "A": {
        "nome": "Agreeableness",
        "desc": "Amabilidade",
        "icone": "🤝",
        "cor": "#F59E0B",
        "risco_inverso": True,
        "indicadores": [
            "Histórico de conflitos e rupturas com ex-sócios ou parceiros",
            "Comportamento vingativo após discordâncias (processos, retaliações)",
            "Litigiosidade elevada: múltiplos processos como autor",
            "Relatos de dureza ou frieza sistemática com subordinados",
            "Recusa recorrente de negociação mesmo quando desvantajoso",
        ],
    },
    "C": {
        "nome": "Conscientiousness",
        "desc": "Conscienciosidade",
        "icone": "📋",
        "cor": "#00BFFF",
        "risco_inverso": False,
        "indicadores": [
            "Gestão financeira e empresarial organizada e documentada",
            "Cumprimento histórico de obrigações legais e fiscais",
            "Estrutura hierárquica clara nas organizações que controla",
            "Planejamento de longo prazo evidente em ações documentadas",
            "Inconsistências recorrentes em compromissos assumidos (fator invertido)",
        ],
    },
    "O": {
        "nome": "Openness",
        "desc": "Abertura à Experiência",
        "icone": "🔭",
        "cor": "#EC4899",
        "risco_inverso": False,
        "indicadores": [
            "Diversidade de interesses, projetos e associações documentadas",
            "Adaptação bem-sucedida a novos contextos, países ou mercados",
            "Associação com figuras criativas, intelectuais ou inovadoras",
            "Sofisticação evidente nos métodos e estratégias utilizadas",
        ],
    },
}

DARK_TRIAD = {
    "N": {
        "nome": "Narcisismo",
        "icone": "👑",
        "cor": "#F97316",
        "indicadores": [
            "Necessidade documentada de reconhecimento e validação pública constante",
            "Reação desproporcional a críticas (processos, ataques, silenciamento)",
            "Grandiosidade: claims de ser 'o maior', 'único', 'insubstituível'",
            "Exploração documentada de admiradores ou seguidores para benefício próprio",
            "Coleção estratégica de associações com figuras de alto status",
        ],
    },
    "M": {
        "nome": "Maquiavelismo",
        "icone": "♟️",
        "cor": "#DC2626",
        "indicadores": [
            "Rede compartimentada: grupos e intermediários não se comunicam entre si",
            "Padrão de ascensão via aproximação estratégica a detentores de poder",
            "Abandono documentado de aliados quando perdem utilidade ou posição",
            "Uso de informação privilegiada ou sigilosa como moeda de negociação",
            "Dissociação clara entre discurso público ético e ações documentadas",
        ],
    },
    "P": {
        "nome": "Psicopatia",
        "icone": "⚡",
        "cor": "#7F1D1D",
        "indicadores": [
            "Ausência de remorso em declarações públicas após danos a terceiros",
            "Impulsividade documentada em decisões de alto impacto financeiro ou social",
            "Padrão serial de vitimização: múltiplas vítimas com perfil similar",
            "Histórico de incumprimento de acordos mesmo sob pressão legal intensa",
            "Comportamento de risco continuado sem ajuste após consequências documentadas",
        ],
    },
}


# ─────────────────────────────────────────────
# CÁLCULO DE SCORES
# ─────────────────────────────────────────────

def calcular_scores(perfil: dict) -> dict:
    def score(flags_key, dim_key):
        flags = perfil.get(flags_key, [])
        total = len(HEXACO[dim_key]["indicadores"]) if dim_key in HEXACO else len(DARK_TRIAD[dim_key]["indicadores"])
        return round(len(flags) / total * 10, 1) if total > 0 else 0.0

    H = score("flags_h", "H")
    E = score("flags_e", "E")
    X = score("flags_x", "X")
    A = score("flags_a", "A")
    C = score("flags_c", "C")
    O = score("flags_o", "O")
    N = score("flags_narcisismo", "N")
    M = score("flags_maquiavelismo", "M")
    P = score("flags_psicopatia", "P")

    # Risco composto: H invertido é o maior preditor
    risco = round(
        (10 - H) * 0.35 +
        N * 0.20 +
        M * 0.25 +
        P * 0.20,
        1
    )

    return {
        "H": H, "E": E, "X": X, "A": A, "C": C, "O": O,
        "N": N, "M": M, "P": P,
        "risco_composto": min(risco, 10.0),
    }


# ─────────────────────────────────────────────
# GRÁFICOS
# ─────────────────────────────────────────────

def _radar_hexaco(scores: dict):
    dims = ["H", "E", "X", "A", "C", "O"]
    labels = [f"{HEXACO[d]['icone']} {HEXACO[d]['desc']}" for d in dims]
    values = [scores[d] for d in dims] + [scores[dims[0]]]
    labels_plot = labels + [labels[0]]

    fig = go.Figure(go.Scatterpolar(
        r=values, theta=labels_plot,
        fill="toself",
        fillcolor="rgba(0,191,255,0.15)",
        line=dict(color="#00BFFF", width=2),
        name="HEXACO"
    ))
    fig.update_layout(
        polar=dict(
            bgcolor="#0D1117",
            radialaxis=dict(visible=True, range=[0, 10], tickfont=dict(color="#64748B", size=8)),
            angularaxis=dict(tickfont=dict(color="#E2E8F0", size=9))
        ),
        paper_bgcolor="rgba(0,0,0,0)",
        showlegend=False,
        margin=dict(t=20, b=20, l=40, r=40),
        height=320,
    )
    return fig


def _radar_dark_triad(scores: dict):
    dims = ["N", "M", "P"]
    labels = [f"{DARK_TRIAD[d]['icone']} {DARK_TRIAD[d]['nome']}" for d in dims]
    values = [scores[d] for d in dims] + [scores[dims[0]]]
    labels_plot = labels + [labels[0]]

    fig = go.Figure(go.Scatterpolar(
        r=values, theta=labels_plot,
        fill="toself",
        fillcolor="rgba(239,68,68,0.20)",
        line=dict(color="#EF4444", width=2),
        name="Dark Triad"
    ))
    fig.update_layout(
        polar=dict(
            bgcolor="#0D1117",
            radialaxis=dict(visible=True, range=[0, 10], tickfont=dict(color="#64748B", size=8)),
            angularaxis=dict(tickfont=dict(color="#E2E8F0", size=10))
        ),
        paper_bgcolor="rgba(0,0,0,0)",
        showlegend=False,
        margin=dict(t=20, b=20, l=40, r=40),
        height=280,
    )
    return fig


def _gauge_risco(risco: float):
    cor = "#22C55E" if risco < 3 else ("#F59E0B" if risco < 6 else "#EF4444")
    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=risco,
        number={"font": {"color": cor, "size": 32}},
        gauge={
            "axis": {"range": [0, 10], "tickfont": {"color": "#64748B"}},
            "bar": {"color": cor, "thickness": 0.3},
            "bgcolor": "#111827",
            "bordercolor": "#1E293B",
            "steps": [
                {"range": [0, 3], "color": "#052e16"},
                {"range": [3, 6], "color": "#431407"},
                {"range": [6, 10], "color": "#450a0a"},
            ],
            "threshold": {"line": {"color": cor, "width": 3}, "thickness": 0.8, "value": risco},
        },
    ))
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        margin=dict(t=10, b=10, l=20, r=20),
        height=180,
        font={"color": "#E2E8F0"},
    )
    return fig


# ─────────────────────────────────────────────
# UI PRINCIPAL
# ─────────────────────────────────────────────

def render_perfil(pessoa_id: int, pessoa_nome: str):
    perfil_raw = obter_perfil_comportamental(pessoa_id) or {}

    # Converter JSON strings para listas/dicts
    def load_flags(key):
        v = perfil_raw.get(key, "[]")
        try:
            return set(json.loads(v))
        except Exception:
            return set()

    def load_ev():
        v = perfil_raw.get("evidencias", "{}")
        try:
            return json.loads(v)
        except Exception:
            return {}

    # Estado de sessão para guardar flags durante edição
    sk = f"pcf_{pessoa_id}"
    if sk not in st.session_state:
        st.session_state[sk] = {
            "flags_h": load_flags("flags_h"),
            "flags_e": load_flags("flags_e"),
            "flags_x": load_flags("flags_x"),
            "flags_a": load_flags("flags_a"),
            "flags_c": load_flags("flags_c"),
            "flags_o": load_flags("flags_o"),
            "flags_narcisismo": load_flags("flags_narcisismo"),
            "flags_maquiavelismo": load_flags("flags_maquiavelismo"),
            "flags_psicopatia": load_flags("flags_psicopatia"),
            "evidencias": load_ev(),
            "analista": perfil_raw.get("analista", ""),
            "notas": perfil_raw.get("notas", ""),
            "_loaded": True,
        }

    state = st.session_state[sk]

    # ── Scores e dashboards ──────────────────
    scores = calcular_scores({k: list(v) for k, v in state.items() if k.startswith("flags_")})
    risco = scores["risco_composto"]

    label_risco = "CRÍTICO" if risco >= 7 else ("ALTO" if risco >= 5 else ("MÉDIO" if risco >= 3 else "BAIXO"))
    cor_risco = {"CRÍTICO": "#EF4444", "ALTO": "#F97316", "MÉDIO": "#F59E0B", "BAIXO": "#22C55E"}[label_risco]

    st.markdown(
        f"<div style='background:#111827;border:1px solid #1E293B;border-radius:8px;"
        f"padding:16px;margin-bottom:16px'>"
        f"<div style='font-size:11px;color:#64748B;text-transform:uppercase;letter-spacing:2px'>Risco Comportamental Composto</div>"
        f"<div style='font-size:36px;font-weight:bold;color:{cor_risco}'>{risco:.1f}/10 — {label_risco}</div>"
        f"<div style='font-size:11px;color:#475569;margin-top:4px'>"
        f"H:{scores['H']:.0f} · E:{scores['E']:.0f} · X:{scores['X']:.0f} · "
        f"A:{scores['A']:.0f} · C:{scores['C']:.0f} · O:{scores['O']:.0f} · "
        f"Narc:{scores['N']:.0f} · Maq:{scores['M']:.0f} · Psico:{scores['P']:.0f}"
        f"</div></div>",
        unsafe_allow_html=True
    )

    if risco >= 4:
        st.warning(
            f"⚠️ **Score H (Honesty-Humility) = {scores['H']:.0f}/10** — "
            f"Perfil compatível com Dark Triad. Avalie as dimensões abaixo com cuidado."
        )

    col_hex, col_dt, col_gauge = st.columns([2, 2, 1])
    with col_hex:
        st.markdown("##### HEXACO")
        st.plotly_chart(_radar_hexaco(scores), use_container_width=True, key=f"radar_hex_{pessoa_id}")
    with col_dt:
        st.markdown("##### Dark Triad")
        st.plotly_chart(_radar_dark_triad(scores), use_container_width=True, key=f"radar_dt_{pessoa_id}")
    with col_gauge:
        st.markdown("##### Risco")
        st.plotly_chart(_gauge_risco(risco), use_container_width=True, key=f"gauge_{pessoa_id}")

    st.divider()

    # ── Checklists por dimensão ──────────────
    aba_hex, aba_dt, aba_notas = st.tabs(
        ["📐 Avaliação HEXACO", "🔺 Dark Triad", "📝 Notas do Analista"]
    )

    with aba_hex:
        st.markdown(
            "_Marque apenas indicadores **observados e sustentados por evidência OSINT**. "
            "Cada item marcado requer citação da fonte._"
        )
        for dim_key, dim in HEXACO.items():
            flags_key = f"flags_{dim_key.lower()}"
            with st.expander(
                f"{dim['icone']} **{dim['desc']}** ({dim['nome']})  —  "
                f"Score: **{scores[dim_key]:.0f}/10**",
                expanded=(dim_key == "H")
            ):
                st.markdown(
                    f"<div style='font-size:11px;color:{dim['cor']};margin-bottom:8px'>"
                    f"{'⚠️ Score baixo = RISCO ELEVADO' if dim['risco_inverso'] else 'Score reflete intensidade do traço'}"
                    f"</div>",
                    unsafe_allow_html=True
                )
                for i, indicador in enumerate(dim["indicadores"]):
                    col_chk, col_ev = st.columns([2, 3])
                    with col_chk:
                        checked = st.checkbox(
                            indicador,
                            value=(i in state[flags_key]),
                            key=f"chk_{pessoa_id}_{dim_key}_{i}"
                        )
                        if checked:
                            state[flags_key].add(i)
                        else:
                            state[flags_key].discard(i)
                    with col_ev:
                        ev_key = f"{dim_key}_{i}"
                        ev = st.text_input(
                            "Evidência (fonte OSINT, doc, depoimento)",
                            value=state["evidencias"].get(ev_key, ""),
                            key=f"ev_{pessoa_id}_{dim_key}_{i}",
                            placeholder="Ex: Fonte #14 — declaração patrimonial vs. bens"
                        )
                        state["evidencias"][ev_key] = ev

    with aba_dt:
        h_score = scores["H"]
        if h_score > 5:
            st.info(
                f"Score H = {h_score:.0f}/10 — Honesty-Humility adequado. "
                "Dark Triad é ativado quando H < 5. Avalie assim mesmo se houver suspeita específica."
            )
        else:
            st.error(
                f"🔴 Score H = {h_score:.0f}/10 — Perfil de risco. "
                "Avalie as três dimensões do Dark Triad abaixo."
            )

        for dt_key, dt in DARK_TRIAD.items():
            flags_key = f"flags_{dt['nome'].lower()}"
            if flags_key == "flags_narcisismo":
                fk = "flags_narcisismo"
            elif flags_key == "flags_maquiavelismo":
                fk = "flags_maquiavelismo"
            else:
                fk = "flags_psicopatia"

            with st.expander(
                f"{dt['icone']} **{dt['nome']}**  —  Score: **{scores[dt_key]:.0f}/10**",
                expanded=(h_score <= 5)
            ):
                for i, indicador in enumerate(dt["indicadores"]):
                    col_chk, col_ev = st.columns([2, 3])
                    with col_chk:
                        checked = st.checkbox(
                            indicador,
                            value=(i in state[fk]),
                            key=f"chk_{pessoa_id}_{dt_key}_{i}"
                        )
                        if checked:
                            state[fk].add(i)
                        else:
                            state[fk].discard(i)
                    with col_ev:
                        ev_key = f"DT_{dt_key}_{i}"
                        ev = st.text_input(
                            "Evidência",
                            value=state["evidencias"].get(ev_key, ""),
                            key=f"ev_{pessoa_id}_{dt_key}_{i}",
                            placeholder="Cite a fonte ou documento"
                        )
                        state["evidencias"][ev_key] = ev

    with aba_notas:
        state["analista"] = st.text_input(
            "Analista responsável", value=state.get("analista", ""),
            key=f"analista_{pessoa_id}"
        )
        state["notas"] = st.text_area(
            "Notas gerais do perfil comportamental",
            value=state.get("notas", ""),
            height=150,
            key=f"notas_{pessoa_id}",
            placeholder="Observações, contexto adicional, hipóteses..."
        )

    # ── Salvar ───────────────────────────────
    st.divider()
    if st.button("💾 Salvar Perfil Comportamental", key=f"save_pcf_{pessoa_id}", type="primary"):
        salvar_perfil_comportamental(
            pessoa_id=pessoa_id,
            flags_h=list(state["flags_h"]),
            flags_e=list(state["flags_e"]),
            flags_x=list(state["flags_x"]),
            flags_a=list(state["flags_a"]),
            flags_c=list(state["flags_c"]),
            flags_o=list(state["flags_o"]),
            flags_narcisismo=list(state["flags_narcisismo"]),
            flags_maquiavelismo=list(state["flags_maquiavelismo"]),
            flags_psicopatia=list(state["flags_psicopatia"]),
            evidencias=state["evidencias"],
            analista=state.get("analista", ""),
            notas=state.get("notas", ""),
        )
        st.success("✅ Perfil comportamental salvo com sucesso!")
        # Limpa cache para recarregar na próxima abertura
        del st.session_state[sk]
        st.rerun()
