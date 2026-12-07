import logging
import os
import time

import pandas as pd
import requests
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)

TICKERS = [
    "PETR4", "VALE3", "ITUB4", "BBDC4", "BBAS3",
    "WEGE3", "EMBR3", "TOTS3", "VIVT3",
    "MGLU3", "RENT3", "LREN3",
    "SUZB3", "JBSS3", "ABEV3",
    "RDOR3", "HAPV3",
]


def get_brapi_b3_data(tickers=TICKERS):
    api_key = os.environ.get("BRAPI_TOKEN")
    dfs = []
    for ticker in tickers:
        url = f"https://brapi.dev/api/quote/{ticker}?token={api_key}"
        try:
            response = requests.get(url, timeout=30)
        except requests.RequestException:
            logger.exception("Erro de rede ao buscar os dados de %s.", ticker)
            continue
        time.sleep(0.5)

        if response.status_code != 200:
            logger.error(
                "Erro ao buscar os dados de %s, HTTP: %s",
                ticker,
                response.status_code,
            )
            continue

        data = response.json().get("results")
        if not data:
            logger.warning("Resposta sem 'results' para %s; ignorando.", ticker)
            continue

        df = pd.DataFrame(data)[
            [
                "symbol",
                "regularMarketPrice",
                "regularMarketChangePercent",
                "regularMarketVolume",
            ]
        ]
        df.columns = ["ticker", "preco", "variacao_pct", "volume"]
        dfs.append(df)

    if not dfs:
        raise ValueError("Nenhum dado coletado. Verifique o token ou a API.")
    return pd.concat(dfs)
