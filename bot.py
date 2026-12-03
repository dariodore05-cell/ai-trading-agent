import requests
from strategy import analyze

API = "https://api.bybit.com/v5/market/tickers"

def get_bybit_json(url, params, timeout=20):
    headers = {
        "User-Agent": "Mozilla/5.0 AI-Trading-Agent/1.0",
        "Accept": "application/json",
    }

    response = requests.get(url, params=params, headers=headers, timeout=timeout)
    response.raise_for_status()

    try:
        data = response.json()
    except requests.exceptions.JSONDecodeError as error:
        preview = response.text[:400].replace("\n", " ")
        raise RuntimeError(
            f"Bybit non ha restituito JSON valido. "
            f"HTTP {response.status_code}; risposta: {preview}"
        ) from error

    if not isinstance(data, dict):
        raise RuntimeError(f"Risposta Bybit inattesa: {str(data)[:300]}")

    if data.get("retCode") != 0:
        raise RuntimeError(
            f"Errore API Bybit ({data.get('retCode')}): {data.get('retMsg')}"
        )

    return data


def get_top_coins(limit=20):
    data = get_bybit_json(API, {"category": "linear"})

    coins = []

    for coin in data.get("result", {}).get("list", []):
        symbol = coin.get("symbol", "")

        if not symbol.endswith("USDT"):
            continue

        try:
            volume = float(coin.get("turnover24h", 0))
        except (TypeError, ValueError):
            continue

        if volume >= 1_000_000:
            coins.append((symbol, volume))

    coins.sort(key=lambda x: x[1], reverse=True)

    if not coins:
        raise RuntimeError("Bybit non ha restituito contratti USDT con volume sufficiente.")

    return [coin[0] for coin in coins[:limit]]


def run_bot():
    print("\n===== AI TRADING AGENT =====", flush=True)
    print("Scansione mercato Bybit...", flush=True)

    symbols = get_top_coins()
    print(f"Trovate {len(symbols)} coppie da analizzare.\n", flush=True)

    results = []

    for symbol in symbols:
        try:
            result = analyze(symbol)
            results.append(result)

            print(
                symbol,
                "|", result["signal"],
                "| RSI:", result["rsi"],
                "| Score:", result["score"],
                flush=True,
            )
        except Exception as error:
            print(f"Errore su {symbol}: {error}", flush=True)

    print("\n===== MIGLIORI SEGNALI =====", flush=True)

    results.sort(key=lambda x: abs(x["score"]), reverse=True)

    for result in results[:10]:
        print(result, flush=True)

    if not results:
        raise RuntimeError("Nessuna coppia è stata analizzata correttamente.")


if __name__ == "__main__":
    run_bot() 
