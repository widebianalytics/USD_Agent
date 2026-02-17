"""Configurações centralizadas."""

import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    # Azure AI Foundry
    PROJECT_ENDPOINT = os.getenv("PROJECT_ENDPOINT", "")
    MODEL_DEPLOYMENT_NAME = os.getenv("MODEL_DEPLOYMENT_NAME", "gpt-4.1-mini")

    # Data APIs
    NEWS_API_KEY = os.getenv("NEWS_API_KEY", "")
    ALPHA_VANTAGE_KEY = os.getenv("ALPHA_VANTAGE_KEY", "")

    # AwesomeAPI (sem chave)
    AWESOME_API_BASE = "https://economia.awesomeapi.com.br/json"
