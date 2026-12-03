
import json
import urllib.request

API = "https://api.bybit.com/v5/market/tickers?category=linear"

def get_market():
    request = urllib.request.Request(
        API,
        headers={"User-Agent": "AI-Trading-Agent"}
    )

    with urllib.request.urlopen(request, timeout=20) as response:
        data = json.loads(response.read())

    if data["retCode"] != 0:
        raise RuntimeError(data["retMsg"])

    return data["result"]["list"]

def analyze_market():
    coins = get_market()

    opportunities = []

    for coin in coins:
        symbol = coin["symbol"]

        if not symbol.endswith("USDT"):
            continue

        price = float(coin["lastPrice"])
        change = float(coin["price24hPcnt"]) * 100
        volume = float(coin["turnover24h"])

        if volume < 1000000:
            continue

        if abs(change) >= 3:
            opportunities.append({
                "symbol": symbol,
                "price": price,
                "change": round(change, 2),
                "volume": round(volume, 2)
            })

    opportunities.sort(
        key=lambda x: abs(x["change"]),
        reverse=True
    )

    print("\n===== AI TRADING AGENT =====")
    print("Mercati analizzati:", len(coins))
    print("Opportunita individuate:\n")

    for coin in opportunities[:20]:
        direction = "LONG" if coin["change"] > 0 else "SHORT"

        print(
            coin["symbol"],
            direction,
            "| Variazione:", coin["change"], "%",
            "| Prezzo:", coin["price"]
        )

if __name__ == "__main__":
    analyze_market()
