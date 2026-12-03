import requests

urls = [
    "https://api.bybit.eu/v5/market/time",
    "https://api.bybit.eu/v5/market/tickers?category=linear",
    "https://api.bybit.com/v5/market/time"
]

for url in urls:
    print("\nTEST:", url)

    try:
        r = requests.get(url, timeout=15)
        print("STATUS:", r.status_code)
        print("RISPOSTA:", r.text[:300])
    except Exception as e:
        print("ERRORE:", str(e))