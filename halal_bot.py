import os
import requests
import threading
import time
from flask import Flask, request

ALERTS = {}

HALAL_COINS = {
    # ========= HALAL - Safe to trade on Spot =========
    "BTC": "✅ HALAL - Bitcoin - Digital gold, real use",
    "ETH": "✅ HALAL - Ethereum - Smart contracts",
    "SOL": "✅ HALAL - Solana - Fast blockchain",
    "XRP": "✅ HALAL - Ripple - Bank payments",
    "ADA": "✅ HALAL - Cardano - Smart contracts",
    "LINK": "✅ HALAL - Chainlink - Data for blockchains",
    "AVAX": "✅ HALAL - Avalanche - Smart contracts",
    "DOT": "✅ HALAL - Polkadot - Connects blockchains",
    "LTC": "✅ HALAL - Litecoin - Payments, like Bitcoin",
    "MATIC": "✅ HALAL - Polygon - Helps Ethereum scale",
    "TRX": "✅ HALAL - Tron - Payments",
    "XLM": "✅ HALAL - Stellar - Sending money",
    "ATOM": "✅ HALAL - Cosmos - Connects blockchains",
    "NEAR": "✅ HALAL - Near - Smart contracts",
    "ALGO": "✅ HALAL - Algorand - Payments",
    "ARB": "✅ HALAL - Arbitrum - Helps Ethereum scale",
    "OP": "✅ HALAL - Optimism - Helps Ethereum scale",
    "SUI": "✅ HALAL - Sui - Smart contracts",
    "APT": "✅ HALAL - Aptos - Smart contracts",

    # ========= DOUBTFUL - Avoid if you can =========
    "USDT": "⚠️ DOUBTFUL - Tether - It's dollars, interest involved. Use only to swap, don't hold long",
    "USDC": "⚠️ DOUBTFUL - USD Coin - Same as USDT",
    "BNB": "⚠️ DOUBTFUL - Binance Coin - Exchange token, has staking/interest",
    "DOGE": "⚠️ DOUBTFUL - Dogecoin - Meme, no real use",
    "SHIB": "⚠️ DOUBTFUL - Shiba Inu - Meme, pure speculation",
    "PEPE": "⚠️ DOUBTFUL - Pepe - Meme, pure gamble",
    "WIF": "⚠️ DOUBTFUL - Dogwifhat - Meme",
    "BONK": "⚠️ DOUBTFUL - Bonk - Meme",
    "FLOKI": "⚠️ DOUBTFUL - Floki - Meme",

    # ========= HARAM - DO NOT TRADE =========
    "AAVE": "❌ HARAM - Aave - Lending with interest (Riba)",
    "COMP": "❌ HARAM - Compound - Lending with interest (Riba)",
    "MKR": "❌ HARAM - Maker - Lending / interest + DAI is interest-based",
    "LDO": "❌ HARAM - Lido - Staking with interest",
    "STETH": "❌ HARAM - Staked ETH - Interest from staking",
    "CAKE": "❌ HARAM - PancakeSwap - Yield farming / interest",
    "UNI": "❌ HARAM - Uniswap - If you provide liquidity you earn interest/fees from haram pools",
    "SUSHI": "❌ HARAM - SushiSwap - Same as UNI, interest / yield",
    "RLB": "❌ HARAM - Rollbit - Gambling / Casino coin",
    "FUN": "❌ HARAM - FunToken - Gambling / Casino",
    "WIN": "❌ HARAM - Wink - Gambling / Casino",
}
BOT_TOKEN = os.environ.get("BOT_TOKEN")
BASE = f"https://api.telegram.org/bot{BOT_TOKEN}"

app = Flask(__name__)

@app.route("/")
def home():
    return "HALAL BOT LIVE"

def send(chat_id, text):
    try:
        requests.post(f"{BASE}/sendMessage", json={"chat_id": chat_id, "text": text}, timeout=10)
        print("SEND OK", text[:30])
    except Exception as e:
        print("SEND FAIL", e)

def get_price(symbol):
    try:
        s = symbol.upper()
        r = requests.get(f"https://api.coinbase.com/v2/prices/{s}-USD/spot", timeout=10).json()
        price = float(r["data"]["amount"])
        return f"{s}: ${price:,.2f}"
    except Exception as e:
        print("PRICE FAIL", e)
        return None

def get_halal(symbol):
    h = {
        "BTC": "Halal as asset - many scholars allow, avoid leverage.",
        "ETH": "Halal as asset - many scholars allow, avoid leverage / staking interest.",
        "SOL": "Halal as asset - check project use, avoid leverage.",
        "BNB": "Mixed opinions - some scholars say avoid due to exchange interest.",
        "USDT": "Stablecoin - use for transfer, not for interest earning.",
        "XRP": "Halal as asset - many scholars allow, avoid leverage."
    }
    return h.get(symbol.upper(), "Halal as asset - check project, avoid leverage, interest and gambling.")

def get_prayer():
    try:
        r = requests.get("https://api.aladhan.com/v1/timingsByCity?city=Kano&country=Nigeria&method=5", timeout=10).json()
        t = r["data"]["timings"]
        return f"Kano:\nFajr: {t['Fajr']}\nDhuhr: {t['Dhuhr']}\nAsr: {t['Asr']}\nMaghrib: {t['Maghrib']}\nIsha: {t['Isha']}"
    except Exception as e:
        print("PRAYER FAIL", e)
        return "Kano:\nFajr: 05:09\nDhuhr: 12:15\nAsr: 15:33\nMaghrib: 17:59\nIsha: 19:12"
def get_signal(symbol):
    try:
        s = symbol.upper()
        # 1. current price from Coinbase (we know this works)
        r = requests.get(f"https://api.coinbase.com/v2/prices/{s}-USD/spot", timeout=10).json()
        now = float(r["data"]["amount"])
        # 2. yesterday price from Coinbase candles
        c = requests.get(f"https://api.exchange.coinbase.com/products/{s}-USD/candles?granularity=86400", timeout=10).json()
        # candles: [time, low, high, open, close, volume] - last 2 days
        yesterday_close = float(c[1][4])
        change = ((now - yesterday_close) / yesterday_close) * 100
        if change > 2:
            return f"{s}: ${now:,.2f} (24h: +{change:.1f}%)\nSIGNAL: 🟢 STRONG BUY MOMENTUM\nTime limit: Good for next 1-2 hours, take profit in 2-4h. Avoid leverage."
        elif change > 0.5:
            return f"{s}: ${now:,.2f} (24h: +{change:.1f}%)\nSIGNAL: 🟢 BUY - Small uptrend\nTime limit: Good for next 2-4 hours."
        elif change < -2:
            return f"{s}: ${now:,.2f} (24h: {change:.1f}%)\nSIGNAL: 🔴 SELL / WAIT - Falling\nTime limit: Don't buy now, wait 4-6h."
        else:
            return f"{s}: ${now:,.2f} (24h: {change:.1f}%)\nSIGNAL: 🟡 HOLD / WAIT - Sideways\nTime limit: Wait for breakout, check again in 2h."
    except Exception as e:
        print("SIGNAL FAIL", e)
        return f"Could not get signal for {symbol}"
def get_prayer(city="Kano"):
    try:
        r = requests.get(f"https://api.aladhan.com/v1/timingsByCity?city={city}&country=Nigeria&method=5", timeout=10)
        t = r.json()["data"]["timings"]
        return f"🕌 Prayer Times - {city}:\nFajr: {t['Fajr']}\nDhuhr: {t['Dhuhr']}\nAsr: {t['Asr']}\nMaghrib: {t['Maghrib']}\nIsha: {t['Isha']}"
    except:
        return "Could not get prayer times. Try again."
def check_alerts():
    while True:
        try:
            time.sleep(60)  # check every 60 seconds
            for chat_id, lst in list(ALERTS.items()):
                for coin, target in lst[:]:
                    try:
                        r = requests.get(f"https://api.coinbase.com/v2/prices/{coin}-USD/spot", timeout=10).json()
                        price = float(r["data"]["amount"])
                        # trigger if price crosses target (within 0.5%)
                        if abs(price - target) / target < 0.005 or (price >= target and target > 0):
                            send(chat_id, f"🚨 ALERT! {coin} hit ${price:,.2f} - Your target was ${target:,.2f}\nTime to check /signal {coin}")
                            lst.remove((coin, target))
                    except:
                        pass
        except Exception as e:
            print("ALERT CHECK FAIL", e)

# start the checker in background
threading.Thread(target=check_alerts, daemon=True).start()
def handle(text, chat_id):
    print("HANDLE:", text)
    text = text.strip()
    if text == "/start":
        send(chat_id, "Assalamu Alaikum! Send /price BTC or /halal BTC or /top or /prayer")
    elif text.startswith("/price"):
        parts = text.split()
        coin = parts[1] if len(parts) > 1 else "BTC"
        p = get_price(coin)
        if p:
            send(chat_id, p)
    elif text.startswith("/signal"):
        parts = text.split()
        coin = parts[1] if len(parts) > 1 else "BTC"
        send(chat_id, get_signal(coin))
    elif text.startswith("/convert"):
        try:
            parts = text.split()
            amt = float(parts[1])
            send(chat_id, f"{amt} USDT = {amt*1550:,.0f} NGN (rate ~1550)")
        except:
            send(chat_id, "Use: /convert 100 USDT")
    elif text.startswith("/alert"):
        try:
            parts = text.split()
            coin = parts[1].upper()
            target = float(parts[2])
            ALERTS.setdefault(chat_id, []).append((coin, target))
            send(chat_id, f"✅ Alert set: I will ping you when {coin} hits ${target:,.2f}")
        except:
            send(chat_id, "Use: /alert BTC 65000")
    elif text == "/alerts":
        lst = ALERTS.get(chat_id, [])
        if not lst:
            send(chat_id, "No active alerts.")
        else:
            msg = "🔔 Your alerts:\n"
            for c, t in lst:
                msg += f"{c} at ${t}\n"
            send(chat_id, msg)
    elif text == "/clearalerts":
        ALERTS[chat_id] = []
        send(chat_id, "🗑️ All alerts cleared.")
    elif text.startswith("/prayer"):
        parts = text.split()
        city = parts[1] if len(parts) > 1 else "Kano"
        send(chat_id, get_prayer(city))
    elif text.startswith("/halal"):
        try:
            coin = text.split()[1].upper()
            verdict, reason = HALAL_COINS.get(coin, ("Unknown ❓", "I don't have a ruling for this coin yet."))
            send(chat_id, f"{coin}: {verdict}\n{reason}\n\nThis is general info, not a fatwa. Ask a scholar for your situation.")
        except:
            send(chat_id, "Use: /halal BTC")
    elif text == "/top":
        out = "Top 5:\n"
        for c in ["BTC", "ETH", "SOL", "BNB", "USDT"]:
            p = get_price(c)
            if p:
                out += p + "\n"
        send(chat_id, out)
    else:
        send(chat_id, "Send /price BTC or /halal BTC or /top or /prayer")
def listen():
    print("LISTEN STARTED")
    offset = 0
    while True:
        try:
            r = requests.get(f"{BASE}/getUpdates", params={"offset": offset, "timeout": 30}, timeout=35).json()
            for u in r.get("result", []):
                offset = u["update_id"] + 1
                msg = u.get("message", {})
                t = msg.get("text", "")
                cid = msg.get("chat", {}).get("id")
                if t and cid:
                    handle(t, cid)
        except Exception as e:
            print("LISTEN FAIL", e)

threading.Thread(target=listen, daemon=True).start()

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)
