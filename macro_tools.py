"""
Tools Macroeconômicas — Dados de commodities e indicadores
que influenciam o câmbio USD/BRL.
"""

import json
from data_sources.alpha_vantage import (
    get_gold_price,
    get_oil_price,
    get_fed_rate,
    get_macro_summary,
)


def consultar_preco_ouro() -> str:
    """Retorna o preço do ouro (últimos 6 meses, mensal)."""
    try:
        data = get_gold_price()
        return json.dumps({
            "commodity": "Ouro (Gold)",
            "unidade": "USD/onça troy",
            "impacto_cambio": (
                "Ouro em alta indica busca por segurança — pode sinalizar "
                "instabilidade global. Efeito no dólar/real depende do contexto."
            ),
            "dados": data,
        }, ensure_ascii=False)
    except Exception as e:
        return json.dumps({"erro": str(e)})


def consultar_preco_petroleo() -> str:
    """Retorna o preço do petróleo WTI (últimos 6 meses, mensal)."""
    try:
        data = get_oil_price()
        return json.dumps({
            "commodity": "Petróleo WTI",
            "unidade": "USD/barril",
            "impacto_cambio": (
                "Petróleo em alta tende a FORTALECER o real (Brasil é exportador via pré-sal). "
                "Petróleo em baixa tende a ENFRAQUECER o real."
            ),
            "dados": data,
        }, ensure_ascii=False)
    except Exception as e:
        return json.dumps({"erro": str(e)})


def consultar_taxa_juros_fed() -> str:
    """Retorna a taxa de juros do Federal Reserve (Fed Funds Rate)."""
    try:
        data = get_fed_rate()
        return json.dumps({
            "indicador": "Federal Funds Rate",
            "unidade": "% ao ano",
            "impacto_cambio": (
                "Juros altos nos EUA FORTALECEM o dólar (atrai capital). "
                "Cortes de juros ENFRAQUECEM o dólar e ajudam o real."
            ),
            "dados": data,
        }, ensure_ascii=False)
    except Exception as e:
        return json.dumps({"erro": str(e)})


def consultar_panorama_macro() -> str:
    """
    Retorna panorama completo: ouro, petróleo WTI e taxa do Fed.
    Use quando o usuário quer uma visão geral dos fatores macro.
    """
    try:
        data = get_macro_summary()
        return json.dumps(data, ensure_ascii=False)
    except Exception as e:
        return json.dumps({"erro": str(e)})


# ── Definição das tools para o Foundry Agent Service ──

MACRO_TOOL_DEFINITIONS = [
    {
        "type": "function",
        "function": {
            "name": "consultar_preco_ouro",
            "description": "Consulta o preço atual e histórico do ouro (Gold) em USD.",
            "parameters": {"type": "object", "properties": {}, "required": []},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "consultar_preco_petroleo",
            "description": (
                "Consulta o preço atual e histórico do petróleo WTI em USD/barril. "
                "Petróleo impacta diretamente o câmbio pois Brasil é exportador."
            ),
            "parameters": {"type": "object", "properties": {}, "required": []},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "consultar_taxa_juros_fed",
            "description": (
                "Consulta a taxa de juros do Federal Reserve (Fed Funds Rate). "
                "Impacta diretamente o fluxo de capital e o valor do dólar."
            ),
            "parameters": {"type": "object", "properties": {}, "required": []},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "consultar_panorama_macro",
            "description": (
                "Retorna um panorama COMPLETO dos indicadores macroeconômicos: "
                "ouro, petróleo WTI e taxa de juros do Fed. Use para análises abrangentes."
            ),
            "parameters": {"type": "object", "properties": {}, "required": []},
        },
    },
]

MACRO_FUNCTIONS = {
    "consultar_preco_ouro": consultar_preco_ouro,
    "consultar_preco_petroleo": consultar_preco_petroleo,
    "consultar_taxa_juros_fed": consultar_taxa_juros_fed,
    "consultar_panorama_macro": consultar_panorama_macro,
}
