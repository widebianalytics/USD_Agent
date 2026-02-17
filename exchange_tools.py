"""
Tools de Câmbio — Funções que o agente pode chamar via Function Calling.

No Azure AI Foundry, "tools" são funções Python que o agente
decide chamar automaticamente com base na pergunta do usuário.
"""

import json
from data_sources.awesome_api import get_current_rate, get_historical


def get_cotacao_atual() -> str:
    """
    Retorna a cotação atual do dólar (USD/BRL).
    Inclui: compra, venda, máxima, mínima e variação do dia.
    """
    try:
        data = get_current_rate()
        return json.dumps(data, ensure_ascii=False)
    except Exception as e:
        return json.dumps({"erro": str(e)})


def get_historico_dolar(dias: int = 30) -> str:
    """
    Retorna o histórico de cotação do dólar dos últimos N dias.
    Máximo: 360 dias. Inclui: data, compra, venda, máxima, mínima.

    Args:
        dias: Número de dias de histórico (padrão: 30, máximo: 360)
    """
    try:
        data = get_historical(days=dias)
        # Calcular tendência
        if len(data) >= 7:
            recent = [d["compra"] for d in data[-7:]]
            older = [d["compra"] for d in data[-14:-7]] if len(data) >= 14 else [d["compra"] for d in data[:7]]
            avg_recent = sum(recent) / len(recent)
            avg_older = sum(older) / len(older)
            trend_pct = ((avg_recent - avg_older) / avg_older) * 100
            trend = "ALTA" if trend_pct > 0 else "BAIXA"
        else:
            trend = "INDEFINIDA"
            trend_pct = 0

        all_bids = [d["compra"] for d in data]
        result = {
            "periodo": f"Últimos {len(data)} dias",
            "tendencia": trend,
            "variacao_tendencia_pct": round(trend_pct, 2),
            "suporte": round(min(all_bids), 4) if all_bids else None,
            "resistencia": round(max(all_bids), 4) if all_bids else None,
            "cotacoes": data[-15:],  # Últimos 15 registros para não ficar enorme
        }
        return json.dumps(result, ensure_ascii=False)
    except Exception as e:
        return json.dumps({"erro": str(e)})


# ── Definição das tools para o Foundry Agent Service ──
# Formato: OpenAI Function Calling schema

EXCHANGE_TOOL_DEFINITIONS = [
    {
        "type": "function",
        "function": {
            "name": "get_cotacao_atual",
            "description": (
                "Retorna a cotação atual do dólar americano (USD) em reais (BRL). "
                "Inclui preço de compra, venda, máxima e mínima do dia, e variação percentual."
            ),
            "parameters": {
                "type": "object",
                "properties": {},
                "required": [],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_historico_dolar",
            "description": (
                "Retorna o histórico de cotação do dólar (USD/BRL) para um período. "
                "Útil para analisar tendências, calcular suporte/resistência, e fazer previsões. "
                "Inclui tendência calculada (ALTA/BAIXA) e variação percentual."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "dias": {
                        "type": "integer",
                        "description": "Número de dias de histórico. Padrão: 30, máximo: 360.",
                        "default": 30,
                    }
                },
                "required": [],
            },
        },
    },
]

# Mapeamento nome → função para executar as tools
EXCHANGE_FUNCTIONS = {
    "get_cotacao_atual": get_cotacao_atual,
    "get_historico_dolar": get_historico_dolar,
}
