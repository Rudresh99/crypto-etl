import requests
import pandas as pd
from sqlalchemy import create_engine, text
from datetime import datetime

# Postgres connection
engine = create_engine('postgresql://localhost/crypto_db')

def extract():
    url = "https://api.alternative.me/v2/ticker/bitcoin/?convert=USD"
    response = requests.get(url)
    data = response.json()
    return data

def transform(data):
    btc_data = data['data']['1']
    df = pd.DataFrame([{
        'crypto_name': btc_data['name'],
        'symbol': btc_data['symbol'],
        'usd_price': float(btc_data['quotes']['USD']['price']),
        'market_cap_usd': float(btc_data['quotes']['USD']['market_cap']),
        'percent_change_1h': float(btc_data['quotes']['USD']['percent_change_1h']),
        'percent_change_24h': float(btc_data['quotes']['USD']['percent_change_24h']),
        'percent_change_7d': float(btc_data['quotes']['USD']['percent_change_7d']),
        'timestamp': datetime.fromtimestamp(int(btc_data['last_updated']))
    }])
    return df

def load(df):
    with engine.connect() as conn:
        conn.execute(text('''
            CREATE TABLE IF NOT EXISTS crypto_prices (
                id SERIAL PRIMARY KEY,
                crypto_name VARCHAR,
                symbol VARCHAR,
                usd_price FLOAT,
                market_cap_usd FLOAT,
                percent_change_1h FLOAT,
                percent_change_24h FLOAT,
                percent_change_7d FLOAT,
                timestamp TIMESTAMP
            );
        '''))
    df.to_sql('crypto_prices', engine, if_exists='append', index=False)
    print(f"{len(df)} records inserted at {datetime.now()}")
    print("Data loaded successfully.")

def run_etl():
    data = extract()
    df = transform(data)
    load(df)

if __name__ == "__main__":
    run_etl()