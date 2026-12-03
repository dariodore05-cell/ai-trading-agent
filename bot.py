
import requests
from strategy import analyze

API = "https://api.bybit.com/v5/market/tickers"

def get_top_coins(limit=20):

    response = requests.get(
        API,
        params={"category": "linear"},
        timeout=20
    )

    data = response.json()

    if data["retCode"] != 0:
        raise RuntimeError(data["retMsg"])

    coins = []

    for coin in data["result"]["list"]:
        symbol = coin["symbol"]

        if not symbol.endswith("USDT"):
            continue

        volume = float(coin["turnover24h"])

        if volume >= 1_000_000:
            coins.append((symbol, volume))

    coins.sort(key=lambda x: x[1], reverse=True)

    return [coin[0] for coin in coins[:limit]]


def run_bot():

    print("\n===== AI TRADING AGENT =====")
    print("Scansione mercato Bybit...\n")

    symbols = get_top_coins()

    results = []

    for symbol in symbols:

        try:
            result = analyze(symbol)

            results.append(result)

            print(
                symbol,
                "|", result["signal"],
                "| RSI:", result["rsi"],
                "| Score:", result["score"]
            )

        except Exception as error:
            print("Errore", symbol, error)

    print("\n===== MIGLIORI SEGNALI =====")

    results.sort(
        key=lambda x: abs(x["score"]),
        reverse=True
    )

    for result in results[:10]:
        print(result)


if __name__ == "__main__":
    run_bot()
