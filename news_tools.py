"""
Tools de Notícias — O agente usa estas funções para buscar notícias
que podem impactar o câmbio USD/BRL.
"""

import json
from data_sources.news_api import search_news, get_all_news, QUERIES


def buscar_noticias_cambio(categoria: str = "cambio_brasil", dias: int = 3) -> str:
    """
    Busca notícias de uma categoria específica que pode impactar o câmbio.

    Args:
        categoria: Uma das categorias disponíveis (cambio_brasil, trump_tarifas,
                   fed_juros, petroleo, ouro, geopolitica, brasil_macro)
        dias: Quantos dias para trás buscar (padrão: 3)
    """
    try:
        articles = search_news(category=categoria, days_back=dias)
        return json.dumps({
            "categoria": categoria,
            "total": len(articles),
            "noticias": articles,
        }, ensure_ascii=False)
    except Exception as e:
        return json.dumps({"erro": str(e)})


def buscar_todas_noticias(dias: int = 3) -> str:
    """
    Busca notícias de TODAS as categorias relevantes para o câmbio USD/BRL.
    Categorias: câmbio, Trump/tarifas, Fed/juros, petróleo, ouro,
    geopolítica, e macroeconomia brasileira.

    Args:
        dias: Quantos dias para trás buscar (padrão: 3)
    """
    try:
        all_news = get_all_news(days_back=dias)

        # Contar sentimento simplificado
        total = sum(len(v) for v in all_news.values() if isinstance(v, list))
        return json.dumps({
            "total_noticias": total,
            "categorias_disponiveis": list(QUERIES.keys()),
            "noticias_por_categoria": all_news,
        }, ensure_ascii=False)
    except Exception as e:
        return json.dumps({"erro": str(e)})


# ── Definição das tools para o Foundry Agent Service ──

NEWS_TOOL_DEFINITIONS = [
    {
        "type": "function",
        "function": {
            "name": "buscar_noticias_cambio",
            "description": (
                "Busca notícias recentes de uma categoria específica que podem impactar "
                "o câmbio USD/BRL. Categorias: cambio_brasil, trump_tarifas, fed_juros, "
                "petroleo, ouro, geopolitica, brasil_macro."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "categoria": {
                        "type": "string",
                        "description": "Categoria de notícias.",
                        "enum": list(QUERIES.keys()),
                        "default": "cambio_brasil",
                    },
                    "dias": {
                        "type": "integer",
                        "description": "Dias para trás (padrão: 3).",
                        "default": 3,
                    },
                },
                "required": [],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "buscar_todas_noticias",
            "description": (
                "Busca notícias de TODAS as categorias relevantes para o câmbio USD/BRL "
                "de uma vez. Use quando o usuário pede uma análise completa ou previsão "
                "abrangente do dólar."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "dias": {
                        "type": "integer",
                        "description": "Dias para trás (padrão: 3).",
                        "default": 3,
                    },
                },
                "required": [],
            },
        },
    },
]

NEWS_FUNCTIONS = {
    "buscar_noticias_cambio": buscar_noticias_cambio,
    "buscar_todas_noticias": buscar_todas_noticias,
}
