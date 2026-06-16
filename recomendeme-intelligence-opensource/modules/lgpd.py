"""
RecomendeMe Intelligence - Painel LGPD
Controle de sensibilidade, prazo de retenção, anonimização individual e em lote.
"""

import streamlit as st
import pandas as pd
from datetime import date
from typing import Dict
from db.database import (
    registros_lgpd_sensiveis, registros_prazo_vencido,
    atualizar_pessoa, atualizar_caso, excluir_pessoa,
    anonimizar_pessoa_completo,
)


def _anonimizar_pessoa(pessoa_id: int) -> Dict[str, int]:
    """Anonimização completa em todas as tabelas relacionadas."""
    return anonimizar_pessoa_completo(pessoa_id)


def _resumo_anonimizacao(afetados: Dict[str, int]) -> str:
    partes = [f"{v} {k}" for k, v in afetados.items() if v > 0]
    return ", ".join(partes) if partes else "nenhum registro adicional"


def render():
    st.markdown(
        '<h1 style="color:#00BFFF;letter-spacing:2px;">⚖️ CONTROLE LGPD</h1>',
        unsafe_allow_html=True
    )
    st.markdown(
        '<p style="color:#64748B">Lei Geral de Proteção de Dados — Gestão de Sensibilidade e Retenção</p>',
        unsafe_allow_html=True
    )
    st.divider()

    aba = st.tabs([
        "🔴 Registros Sensíveis",
        "⏰ Prazos Vencidos",
        "ℹ️ Sobre LGPD"
    ])

    # ---- SENSÍVEIS ----
    with aba[0]:
        sensiveis = registros_lgpd_sensiveis()

        st.markdown("#### Casos Sensíveis / Críticos")
        casos_s = sensiveis.get("casos", [])
        if casos_s:
            df_cs = pd.DataFrame(casos_s)[["id", "titulo", "sensibilidade_lgpd", "prazo_retencao_dias", "expira_em"]]
            df_cs.columns = ["ID", "Título", "Sensibilidade", "Retenção (dias)", "Expira Em"]
            st.dataframe(df_cs, use_container_width=True, hide_index=True)
        else:
            st.info("Nenhum caso marcado como Sensível ou Crítico.")

        st.markdown("#### Pessoas Sensíveis / Críticas")
        pessoas_s = sensiveis.get("pessoas", [])
        if pessoas_s:
            df_ps = pd.DataFrame(pessoas_s)[
                ["id", "nome_completo", "caso", "sensibilidade_lgpd", "prazo_retencao_dias", "expira_em"]
            ]
            df_ps.columns = ["ID", "Nome Completo", "Caso", "Sensibilidade", "Retenção (dias)", "Expira Em"]
            st.dataframe(df_ps, use_container_width=True, hide_index=True)
            st.markdown(f"**{len(pessoas_s)} pessoa(s)** com dados sensíveis sob custódia.")
        else:
            st.info("Nenhuma pessoa marcada como Sensível ou Crítica.")

    # ---- PRAZOS VENCIDOS ----
    with aba[1]:
        st.warning("⚠️ Os registros abaixo ultrapassaram o prazo de retenção e devem ser revisados.")
        vencidos = registros_prazo_vencido()

        casos_v = vencidos.get("casos", [])
        if casos_v:
            st.markdown("#### Casos com Prazo Vencido")
            for c in casos_v:
                with st.expander(f"📁 {c['titulo']} — Expirado em: {c.get('expira_em','—')}"):
                    st.markdown(f"**Sensibilidade:** {c.get('sensibilidade_lgpd','—')}")
                    st.markdown(f"**Prazo:** {c.get('prazo_retencao_dias','—')} dias")
                    if st.button(f"🔄 Renovar Retenção (+365 dias)", key=f"renov_caso_{c['id']}"):
                        novo = (c.get("prazo_retencao_dias", 1825) or 1825) + 365
                        atualizar_caso(c["id"], prazo_retencao_dias=novo)
                        st.success("Prazo renovado.")
                        st.rerun()
        else:
            st.success("✅ Nenhum caso com prazo vencido.")

        pessoas_v = vencidos.get("pessoas", [])
        if pessoas_v:
            st.markdown("#### Pessoas com Prazo Vencido")

            # ---- AÇÃO EM LOTE ----
            st.markdown("##### Ação em Lote")
            col_bulk1, col_bulk2 = st.columns(2)
            with col_bulk1:
                if st.button(
                    f"🔒 Anonimizar TODAS as {len(pessoas_v)} pessoas vencidas",
                    type="primary", use_container_width=True
                ):
                    total_por_tabela: Dict[str, int] = {}
                    for p in pessoas_v:
                        af = _anonimizar_pessoa(p["id"])
                        for k, v in af.items():
                            total_por_tabela[k] = total_por_tabela.get(k, 0) + v
                    st.success(
                        f"✅ {len(pessoas_v)} pessoa(s) anonimizadas. "
                        f"Registros apagados: {_resumo_anonimizacao(total_por_tabela)}"
                    )
                    st.rerun()
            with col_bulk2:
                if st.button(
                    f"🔄 Renovar prazo de TODAS (+365 dias)",
                    use_container_width=True
                ):
                    for p in pessoas_v:
                        atual = p.get("prazo_retencao_dias", 1825) or 1825
                        atualizar_pessoa(p["id"], prazo_retencao_dias=atual + 365)
                    st.success(f"✅ Prazo renovado para {len(pessoas_v)} pessoa(s).")
                    st.rerun()

            st.divider()

            # ---- AÇÕES INDIVIDUAIS ----
            for p in pessoas_v:
                with st.expander(
                    f"👤 {p['nome_completo']} — Caso: {p.get('caso','—')} — "
                    f"Expirado: {p.get('expira_em','—')}"
                ):
                    col_a, col_b, col_c = st.columns(3)
                    with col_a:
                        if st.button("🔄 Renovar (+365 dias)", key=f"renov_p_{p['id']}"):
                            atual = p.get("prazo_retencao_dias", 1825) or 1825
                            atualizar_pessoa(p["id"], prazo_retencao_dias=atual + 365)
                            st.success("Prazo renovado.")
                            st.rerun()
                    with col_b:
                        if st.button("🔒 Anonimizar", key=f"anon_p_{p['id']}"):
                            af = _anonimizar_pessoa(p["id"])
                            st.success(
                                f"✅ Anonimizado. "
                                f"Tabelas afetadas: {_resumo_anonimizacao(af)}"
                            )
                            st.rerun()
                    with col_c:
                        if st.button("🗑️ Excluir Registro", key=f"del_lgpd_p_{p['id']}"):
                            excluir_pessoa(p["id"])
                            st.success("Registro excluído.")
                            st.rerun()
        else:
            st.success("✅ Nenhuma pessoa com prazo vencido.")

    # ---- SOBRE LGPD ----
    with aba[2]:
        st.markdown("""
        ### Lei Geral de Proteção de Dados (LGPD) — Lei nº 13.709/2018

        #### Princípios Aplicáveis a Investigações
        - **Finalidade:** Dados coletados devem ter propósito legítimo, específico e informado.
        - **Necessidade:** Coletar apenas o mínimo necessário para a investigação.
        - **Segurança:** Medidas técnicas e administrativas para proteger dados.
        - **Responsabilização:** O investigador responde pelo uso adequado dos dados.

        #### Classificações de Sensibilidade neste Sistema
        | Nível | Descrição | Retenção Recomendada |
        |-------|-----------|---------------------|
        | **Normal** | Dados públicos ou de baixo risco | Até 5 anos |
        | **Sensível** | Dados pessoais identificáveis | Até 2 anos |
        | **Crítico** | Dados especialmente sensíveis | Até 1 ano |

        #### Bases Legais para Investigação Privada
        - Legítimo interesse do titular ou terceiros (art. 7º, IX)
        - Exercício regular de direitos (art. 7º, VI)
        - Proteção do crédito (art. 7º, X)

        #### Ações ao Vencimento do Prazo
        1. **Anonimizar:** Remove dados identificadores, mantém contexto estatístico.
        2. **Excluir:** Remove o registro completamente do sistema.
        3. **Renovar:** Justifique e renove com nova base legal documentada.

        > ⚠️ Este sistema é uma ferramenta de apoio. Consulte sempre um advogado especializado em LGPD.
        """)
