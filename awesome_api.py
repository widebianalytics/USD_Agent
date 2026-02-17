"""
AwesomeAPI — Cotação USD/BRL atual e histórica.
100% gratuita, sem chave necessária.
Docs: https://docs.awesomeapi.com.br/api-de-moedas
"""

import httpx
from datetime import datetime


BASE_URL = "https://economia.awesomeapi.com.br/json"


def get_current_rate() -> dict:
    """Cotação atual USD/BRL."""
    resp = httpx.get(f"{BASE_URL}/last/USD-BRL", timeout=10)
    resp.raise_for_status()
    data = resp.json()["USDBRL"]
    return {
        "compra": float(data["bid"]),
        "venda": float(data["ask"]),
        "maxima_dia": float(data["high"]),
        "minima_dia": float(data["low"]),
        "variacao_pct": float(data["pctChange"]),
        "timestamp": data["create_date"],
    }


def get_historical(days: int = 30) -> list[dict]:
    """Cotação histórica dos últimos N dias (máx 360)."""
    days = min(days, 360)
    resp = httpx.get(f"{BASE_URL}/daily/USD-BRL/{days}", timeout=10)
    resp.raise_for_status()
    data = resp.json()
    results = [
        {
            "data": datetime.fromtimestamp(int(item["timestamp"])).strftime("%Y-%m-%d"),
            "compra": float(item["bid"]),
            "venda": float(item["ask"]),
            "maxima": float(item["high"]),
            "minima": float(item["low"]),
            "variacao_pct": float(item["pctChange"]),
        }
        for item in data
    ]
    return sorted(results, key=lambda x: x["data"])
