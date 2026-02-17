"""
NewsAPI — Notícias que impactam o câmbio USD/BRL.
Docs: https://newsapi.org/docs
"""

import httpx
from datetime import datetime, timedelta
from config import Config


BASE_URL = "https://newsapi.org/v2"

# Queries por categoria de impacto cambial
QUERIES = {
    "cambio_brasil": '"dólar" OR "câmbio" OR "real brasileiro" OR "USD BRL"',
    "trump_tarifas": '"Trump" AND ("tariff" OR "trade war" OR "tarifa" OR "comércio")',
    "fed_juros": '"Federal Reserve" OR "Fed rate" OR "juros EUA" OR "interest rate"',
    "petroleo": '"oil price" OR "petróleo" OR "OPEC" OR "crude oil"',
    "ouro": '"gold price" OR "preço ouro" OR "gold rally"',
    "geopolitica": '"guerra" OR "war" OR "sanções" OR "sanctions" OR "conflito"',
    "brasil_macro": '"Selic" OR "Banco Central" OR "IPCA" OR "inflação Brasil"',
}


def search_news(category: str = "cambio_brasil", days_back: int = 3) -> list[dict]:
    """Busca notícias de uma categoria específica."""
    query = QUERIES.get(category, category)
    lang = "en" if category in ("trump_tarifas", "fed_juros", "geopolitica") else "pt"
    from_date = (datetime.now() - timedelta(days=days_back)).strftime("%Y-%m-%d")

    resp = httpx.get(
        f"{BASE_URL}/everything",
        params={
            "q": query,
            "from": from_date,
            "sortBy": "relevancy",
            "pageSize": 5,
            "language": lang,
            "apiKey": Config.NEWS_API_KEY,
        },
        timeout=15,
    )
    resp.raise_for_status()
    articles = resp.json().get("articles", [])

    return [
        {
            "titulo": a["title"],
            "descricao": a.get("description", ""),
            "fonte": a["source"]["name"],
            "data": a["publishedAt"][:10],
            "url": a["url"],
        }
        for a in articles
        if a.get("title") and a["title"] != "[Removed]"
    ]


def get_all_news(days_back: int = 3) -> dict:
    """Busca notícias de TODAS as categorias."""
    all_news = {}
    for category in QUERIES:
        try:
            all_news[category] = search_news(category, days_back)
        except Exception as e:
            all_news[category] = [{"erro": str(e)}]
    return all_news
