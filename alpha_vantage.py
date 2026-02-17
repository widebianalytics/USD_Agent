"""
Alpha Vantage — Commodities e indicadores macroeconômicos.
Docs: https://www.alphavantage.co/documentation/
"""

import httpx
from config import Config


BASE_URL = "https://www.alphavantage.co/query"


def _query(params: dict) -> dict:
    params["apikey"] = Config.ALPHA_VANTAGE_KEY
    resp = httpx.get(BASE_URL, params=params, timeout=15)
    resp.raise_for_status()
    return resp.json()


def get_gold_price() -> list[dict]:
    """Preço do ouro (mensal, últimos 6 meses)."""
    data = _query({"function": "GOLD", "interval": "monthly"})
    return [
        {"data": item["date"], "preco_usd": float(item["value"])}
        for item in data.get("data", [])[:6]
        if item.get("value") and item["value"] != "."
    ]


def get_oil_price() -> list[dict]:
    """Preço do petróleo WTI (mensal, últimos 6 meses)."""
    data = _query({"function": "WTI", "interval": "monthly"})
    return [
        {"data": item["date"], "preco_usd": float(item["value"])}
        for item in data.get("data", [])[:6]
        if item.get("value") and item["value"] != "."
    ]


def get_fed_rate() -> list[dict]:
    """Taxa de juros do Fed (mensal, últimos 6 meses)."""
    data = _query({"function": "FEDERAL_FUNDS_RATE", "interval": "monthly"})
    return [
        {"data": item["date"], "taxa_pct": float(item["value"])}
        for item in data.get("data", [])[:6]
        if item.get("value") and item["value"] != "."
    ]


def get_macro_summary() -> dict:
    """Resumo de todos os indicadores macro."""
    gold = get_gold_price()
    oil = get_oil_price()
    fed = get_fed_rate()

    return {
        "ouro": {"atual": gold[0] if gold else None, "historico": gold},
        "petroleo_wti": {"atual": oil[0] if oil else None, "historico": oil},
        "taxa_juros_fed": {"atual": fed[0] if fed else None, "historico": fed},
    }
