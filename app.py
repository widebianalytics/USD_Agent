"""
Interface Streamlit — Chat conversacional com o agente Dólar AI.
Rodar com: streamlit run app.py
"""

import json
import streamlit as st
import plotly.graph_objects as go

from foundry_agent import DolarAIAgent
from data_sources.awesome_api import get_current_rate, get_historical


# ───── Configuração da Página ─────

st.set_page_config(
    page_title="💹 Dólar AI — Azure AI Foundry",
    page_icon="💹",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ───── Session State ─────

if "agent" not in st.session_state:
    with st.spinner("🔄 Conectando ao Azure AI Foundry..."):
        try:
            st.session_state.agent = DolarAIAgent()
            st.session_state.agent_ready = True
        except Exception as e:
            st.session_state.agent = None
            st.session_state.agent_ready = False
            st.session_state.agent_error = str(e)

if "messages" not in st.session_state:
    st.session_state.messages = []


# ───── Sidebar ─────

with st.sidebar:
    st.title("💹 Dólar AI")
    st.caption("Azure AI Foundry Agent Service")

    st.divider()

    st.subheader("🔧 Tools do Agente")
    st.markdown("""
    O agente decide automaticamente quais tools usar:
    - 💱 `get_cotacao_atual` — Preço agora
    - 📈 `get_historico_dolar` — Tendência
    - 📰 `buscar_noticias_cambio` — Notícias por tema
    - 🗞️ `buscar_todas_noticias` — Panorama completo
    - 🥇 `consultar_preco_ouro` — Ouro
    - 🛢️ `consultar_preco_petroleo` — Petróleo
    - 🏦 `consultar_taxa_juros_fed` — Juros Fed
    - 📊 `consultar_panorama_macro` — Tudo junto
    """)

    st.divider()

    st.subheader("💡 Pergunte")
    examples = [
        "Qual a cotação do dólar agora?",
        "O dólar vai subir ou cair até o fim do mês?",
        "Como as tarifas do Trump afetam o real?",
        "Qual o cenário para o dólar em 30 dias?",
        "O petróleo está ajudando ou prejudicando o real?",
        "Qual a tendência dos últimos 90 dias?",
    ]
    for q in examples:
        if st.button(q, key=f"ex_{q}", use_container_width=True):
            st.session_state.pending_question = q

    st.divider()

    col1, col2 = st.columns(2)
    with col1:
        if st.button("🔄 Nova Conversa", use_container_width=True):
            st.session_state.messages = []
            if st.session_state.agent:
                st.session_state.agent.new_conversation()
            st.rerun()
    with col2:
        if st.button("📈 Ver Gráfico", use_container_width=True):
            st.session_state.show_chart = True

    st.divider()
    st.caption("⚠️ Previsões são especulativas. Não é recomendação de investimento.")
    st.caption("Powered by Azure AI Foundry + GPT-4.1")


# ───── Gráfico ─────

if st.session_state.get("show_chart"):
    with st.expander("📈 Cotação USD/BRL — Últimos 30 dias", expanded=True):
        try:
            history = get_historical(30)
            if history:
                fig = go.Figure()
                fig.add_trace(go.Scatter(
                    x=[h["data"] for h in history],
                    y=[h["compra"] for h in history],
                    mode="lines+markers",
                    name="Compra (bid)",
                    line=dict(color="#2196F3", width=2),
                ))

                current = get_current_rate()
                fig.add_hline(
                    y=current["compra"],
                    line_dash="dash",
                    line_color="red",
                    annotation_text=f"Atual: R$ {current['compra']:.4f}",
                )

                fig.update_layout(
                    xaxis_title="Data",
                    yaxis_title="R$ (BRL)",
                    template="plotly_dark",
                    height=350,
                    margin=dict(t=20),
                )
                st.plotly_chart(fig, use_container_width=True)

                c1, c2, c3, c4 = st.columns(4)
                c1.metric("Compra", f"R$ {current['compra']:.4f}")
                c2.metric("Venda", f"R$ {current['venda']:.4f}")
                c3.metric("Variação", f"{current['variacao_pct']:+.2f}%")
                c4.metric("Máxima", f"R$ {current['maxima_dia']:.4f}")
        except Exception as e:
            st.warning(f"Erro ao carregar gráfico: {e}")

    st.session_state.show_chart = False


# ───── Chat ─────

st.title("💹 Análise USD/BRL com AI")

if not st.session_state.get("agent_ready"):
    st.error(
        f"❌ Não foi possível conectar ao Azure AI Foundry.\n\n"
        f"Verifique:\n"
        f"1. `az login` executado\n"
        f"2. `PROJECT_ENDPOINT` no .env\n"
        f"3. Modelo deployado no Foundry\n\n"
        f"Erro: {st.session_state.get('agent_error', 'Desconhecido')}"
    )
    st.stop()

st.caption("Pergunte sobre cotação, tendências e previsões do dólar")

# Exibir histórico
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# Input
pending = st.session_state.pop("pending_question", None)
user_input = pending or st.chat_input("Pergunte sobre o dólar...")

if user_input:
    # Mostrar pergunta
    st.session_state.messages.append({"role": "user", "content": user_input})
    with st.chat_message("user"):
        st.markdown(user_input)

    # Processar com o agente
    with st.chat_message("assistant"):
        with st.spinner("🤖 Analisando com Azure AI Foundry..."):
            try:
                response = st.session_state.agent.ask(user_input)
                st.markdown(response)
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": response,
                })
            except Exception as e:
                error_msg = f"❌ Erro: {str(e)}"
                st.error(error_msg)
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": error_msg,
                })
