import pytest, requests, smtplib, pandas as pd
import src.alerter
from src.collector import get_brapi_b3_data
from src.transformer import transform_data

def test_get_brapi_b3_data(monkeypatch):

    def fake_response(url, **kwargs):
        class FakeResponse:
            status_code = 200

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

@pytest.fixture
def create_df_without_variation():

    df = pd.DataFrame({
        'ticker': ['PETR4'],
        'preco': [38.50],
        'variacao_pct': [0.78],
        'volume': [45678901]
    })

    return df

def test_transform_data(create_df_without_variation):
    result = transform_data(create_df_without_variation)
    assert result['preco'].dtype == 'float64'
    assert result['variacao_pct'].dtype == 'float64'
    assert result['volume'].dtype == 'int64'

@pytest.fixture
def create_df_with_variation():

    df = pd.DataFrame({
        'ticker': ['PETR4'],
        'preco': [38.50],
        'variacao_pct': [5.50],
        'volume': [45678901]
    })

    return df

def test_verify_variation_with_alert(create_df_with_variation, monkeypatch):
    called = []
    def fake_alerter(alerts):
        called.append(True)

    monkeypatch.setattr(src.alerter, 'send_alert', fake_alerter)
    result = src.alerter.verify_variation(create_df_with_variation)
    assert len(called) == 1 

def test_verify_variation_without_alert(create_df_without_variation, monkeypatch):
    called = []
    def fake_alerter(alerts):
        called.append(True)

    monkeypatch.setattr(src.alerter, 'send_alert', fake_alerter)
    result = src.alerter.verify_variation(create_df_without_variation)
    assert len(called) == 0 

def test_send_alert(create_df_with_variation, monkeypatch):
    called = []
    def fake_sender(*args, **kwargs):
        class FakeSMTP:
            def __enter__(self):
                return self
            
            def __exit__(self, *args):
                pass

            def login(self, user, pswd):
                pass

            def send_message(self, msg):
                called.append(True)
        return FakeSMTP()
    
    monkeypatch.setenv('EMAIL', 'sender@example.com')
    monkeypatch.setenv('PASS', 'app-password')
    monkeypatch.setenv('EMAIL_TO', 'recipient@example.com')
    monkeypatch.setattr(smtplib, 'SMTP_SSL', fake_sender)
    df = create_df_with_variation
    result = src.alerter.send_alert(df)
    assert len(called) == 1