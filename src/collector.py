from dotenv import load_dotenv
import os
import requests
import pandas as pd
import time

load_dotenv()

api_key = os.environ.get('BRAPI_TOKEN')

TICKERS = [
    "PETR4", "VALE3", "ITUB4", "BBDC4", "BBAS3", 
    "WEGE3", "EMBR3", "TOTS3", "VIVT3",            
    "MGLU3", "RENT3", "LREN3",                      
    "SUZB3", "JBSS3", "ABEV3",                      
    "RDOR3", "HAPV3"                                  
]

def get_brapi_b3_data(tickers = TICKERS):
    dfs = []
    for ticker in tickers:
        url = f'https://brapi.dev/api/quote/{ticker}?token={api_key}'
        response = requests.get(url)
        time.sleep(0.5)
        
        if response.status_code != 200:
            print(f'Erro ao buscar os dados de {ticker}, HTTP: {response.status_code}')
            continue
       
        data = response.json()['results']
        df = pd.DataFrame(data)[['symbol', 'regularMarketPrice', 'regularMarketChangePercent',
        'regularMarketVolume']]
        df.columns = ['ticker','preco', 'variacao_pct', 'volume']
        dfs.append(df)
        
    if not dfs:
        raise ValueError("Nenhum dado coletado. Verifique o token ou a API.")
    return pd.concat(dfs)
