
import pandas as pd
import requests

API = "https://api.bybit.com/v5/market/kline"

def analyze(symbol, interval="15", limit=200):

    params = {
        "category": "linear",
        "symbol": symbol,
        "interval": interval,
        "limit": limit
    }

    response = requests.get(API, params=params, timeout=15)
    data = response.json()

    if data["retCode"] != 0:
        raise RuntimeError(data["retMsg"])

    candles = data["result"]["list"][::-1]

    df = pd.DataFrame(candles, columns=[
        "time", "open", "high", "low",
        "close", "volume", "turnover"
    ])

    close = df["close"].astype(float)

    # Medie mobili
    ema20 = close.ewm(span=20, adjust=False).mean()
    ema50 = close.ewm(span=50, adjust=False).mean()

    # RSI 14
    delta = close.diff()
    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)

    avg_gain = gain.ewm(
        alpha=1/14, adjust=False, min_periods=14
    ).mean()

    avg_loss = loss.ewm(
        alpha=1/14, adjust=False, min_periods=14
    ).mean()

    rs = avg_gain / avg_loss
    rsi = 100 - (100 / (1 + rs))

    # MACD
    macd = (
        close.ewm(span=12, adjust=False).mean()
        - close.ewm(span=26, adjust=False).mean()
    )

    signal = macd.ewm(span=9, adjust=False).mean()

    last_price = close.iloc[-1]
    last_rsi = rsi.iloc[-1]

    score = 0

    if ema20.iloc[-1] > ema50.iloc[-1]:
        score += 1
    else:
        score -= 1

    if macd.iloc[-1] > signal.iloc[-1]:
        score += 1
    else:
        score -= 1

    if last_rsi < 30:
        score += 1
    elif last_rsi > 70:
        score -= 1

    direction = (
        "LONG" if score >= 2
        else "SHORT" if score <= -2
        else "NEUTRAL"
    )

    return {
        "symbol": symbol,
        "price": round(last_price, 6),
        "rsi": round(last_rsi, 2),
        "score": score,
        "signal": direction
    }
