import pytest, requests
from src.collector import get_brapi_b3_data


def test_get_brapi_b3_data(monkeypatch):

    def fake_response(url):
        class FakeResponse:
            def json(self):
                return {
                    'results':[
                    {
                    'symbol': "PETR4",
                    'regularMarketPrice': 38.50,
                    'regularMarketChangePercent': 0.78,
                    'regularMarketVolume': 45678901
                    }
                ]
            }
        return FakeResponse()
    
    monkeypatch.setattr(requests, 'get', fake_response)

    resultado = get_brapi_b3_data(['PETR4'])
    assert resultado.iloc[0]['ticker'] == 'PETR4'
    assert resultado.iloc[0]['preco'] == 38.50
    assert resultado.iloc[0]['variacao_pct'] == 0.78
    assert resultado.iloc[0]['volume'] == 45678901