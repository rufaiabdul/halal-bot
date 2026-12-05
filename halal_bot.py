import os
import requests
import threading
import time
from flask import Flask

ALERTS = {}
TRACKS = {}  # NEW: For SL/TP auto alerts

HALAL_COINS = {
    "BTC": "✅ HALAL - Bitcoin - Digital gold",
    "ETH": "✅ HALAL - Ethereum - Smart contracts",
    "SOL": "✅ HALAL - Solana - Fast blockchain",
    "XRP": "✅ HALAL - Ripple - Bank payments",
    "ADA": "✅ HALAL - Cardano",
    "LINK": "✅ HALAL - Chainlink",
    "AVAX": "✅ HALAL - Avalanche",
    "DOT": "✅ HALAL - Polkadot",
    "LTC": "✅ HALAL - Litecoin",
    "MATIC": "✅ HALAL - Polygon",
    "TRX": "✅ HALAL - Tron",
    "XLM": "✅ HALAL - Stellar",
    "ATOM": "✅ HALAL - Cosmos",
    "NEAR": "✅ HALAL - Near",
    "ALGO": "✅ HALAL - Algorand",
    "ARB": "✅ HALAL - Arbitrum",
    "OP": "✅ HALAL - Optimism",
    "SUI": "✅ HALAL - Sui",
    "APT": "✅ HALAL - Aptos",
    "USDT": "⚠️ DOUBTFUL - Tether - Interest involved, use only to swap",
    "USDC": "⚠️ DOUBTFUL - USD Coin",
    "BNB": "⚠️ DOUBTFUL - Binance Coin - Has staking/interest",
    "DOGE": "⚠️ DOUBTFUL - Dogecoin - Meme",
    "SHIB": "⚠️ DOUBTFUL - Shiba Inu - Meme",
    "PEPE": "⚠️ DOUBTFUL - Pepe - Meme",
    "WIF": "⚠️ DOUBTFUL - Dogwifhat - Meme",
    "BONK": "⚠️ DOUBTFUL - Bonk - Meme",
    "FLOKI": "⚠️ DOUBTFUL - Floki - Meme",
    "AAVE": "❌ HARAM - Aave - Lending with interest (Riba)",
    "COMP": "❌ HARAM - Compound - Lending with interest",
    "MKR": "❌ HARAM - Maker - Lending / interest",
    "LDO": "❌ HARAM - Lido - Staking interest",
    "CAKE": "❌ HARAM - PancakeSwap - Yield / interest",
    "RLB": "❌ HARAM - Rollbit - Gambling / Casino",
    "FUN": "❌ HARAM - FunToken - Gambling",
    "WIN": "❌ HARAM - Wink - Gambling",
    "XMR": "⚠️ DOUBTFUL - Monero - Privacy coin, used to hide transactions, scholars differ",
    "ZEC": "⚠️ DOUBTFUL - Zcash - Privacy coin, hiding transactions",
    "LUNC": "⚠️ DOUBTFUL - Terra Classic - Collapsed project, pure speculation",
    "LUNA": "⚠️ DOUBTFUL - Terra - Collapsed once, high risk",
    "KAS": "✅ HALAL - Kaspa - Fast payments, like Bitcoin",
    "HBAR": "✅ HALAL - Hedera - Used by companies for payments",
    "VET": "✅ HALAL - VeChain - Supply chain tracking",
    "FET": "✅ HALAL - Fetch.ai - AI + blockchain",
    "RENDER": "✅ HALAL - Render - Rent computer power for graphics",
    "INJ": "✅ HALAL - Injective - Trading blockchain",
    "SEI": "✅ HALAL - Sei - Trading blockchain",
    "TIA": "✅ HALAL - Celestia - Helps blockchains scale",
    "JUP": "✅ HALAL - Jupiter - Solana exchange token, Spot only",
    "PYTH": "✅ HALAL - Pyth - Price data for blockchains",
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

def get_signal_data(symbol):
    # Helper - returns dict for reuse in /signal, /top, /market, /track
    try:
        s = symbol.upper()
        r = requests.get(f"https://api.coinbase.com/v2/prices/{s}-USD/spot", timeout=10).json()
        now = float(r["data"]["amount"])
        c = requests.get(f"https://api.exchange.coinbase.com/products/{s}-USD/candles?granularity=86400", timeout=10).json()
        yesterday_close = float(c[1][4])
        change = ((now - yesterday_close) / yesterday_close) * 100
        if change > 0.2:
            signal = "BUY"
            sl = now * 0.98
            tp = now * 1.04
        elif change < -0.2:
            signal = "SELL"
            sl = now * 1.02
            tp = now * 0.96
        else:
            signal = "HOLD"
            sl = now * 0.99
            tp = now * 1.015
        return {"coin": s, "price": now, "change": change, "signal": signal, "sl": sl, "tp": tp}
    except:
        return None

def get_signal(symbol):
    try:
        d = get_signal_data(symbol)
        if not d:
            return f"Could not get signal for {symbol}"
        now = d["price"]
        change = d["change"]
        sl = d["sl"]
        tp = d["tp"]
        if d["signal"] == "BUY":
            signal_text = "🟢 BUY - Small uptrend" if change <= 2 else "🟢 STRONG BUY MOMENTUM"
            extra = "\nCopy SL/TP to Bybit Spot"
        elif d["signal"] == "SELL":
            signal_text = "🔴 SELL / WAIT - Falling"
            extra = "\n⚠️ For Spot: DON'T BUY NOW. Wait 4-6h."
        else:
            signal_text = "🟡 HOLD / WAIT - Sideways"
            extra = "\nRange Trade (Small) - Wait for breakout, check again in 2h."
        amount = 10 / now
        risk = abs(now - sl) * amount
        reward = abs(tp - now) * amount
        return f"""{d['coin']}: ${now:,.2f} (24h: {change:+.1f}%)
SIGNAL: {signal_text}
Time limit: Good for next 2-4 hours.

Entry: ${now:,.2f}
SL: ${sl:,.2f}
TP: ${tp:,.2f}
With $10: Risk ${risk:.2f} / Reward ${reward:.2f}{extra}"""
    except Exception as e:
        print("SIGNAL FAIL", e)
        return f"Could not get signal for {symbol}"

def get_market():
    # NEW: /market overview
    coins = ["BTC", "ETH", "SOL", "LINK", "XRP"]
    greens = 0
    reds = 0
    lines = ""
    best = None
    for c in coins:
        d = get_signal_data(c)
        if d:
            emoji = "🟢" if d["signal"] == "BUY" else "🔴" if d["signal"] == "SELL" else "🟡"
            lines += f"{emoji} {c}: ${d['price']:,.2f} ({d['change']:+.1f}%) - {d['signal']}\n"
            if d["signal"] == "BUY":
                greens += 1
                if best is None or d["change"] > best["change"]:
                    best = d
            elif d["signal"] == "SELL":
                reds += 1
    if greens >= 3:
        verdict = "🟢 MARKET IS GREEN - Good day to trade!\nLook for BUY coins above."
    elif reds >= 3:
        verdict = "🔴 MARKET IS RED - Best to WAIT today!\nDon't force trades. Cash is a position. Set /alert for lower prices."
    else:
        verdict = "🟡 MARKET IS MIXED - Be careful, only trade strong BUY coins."
    best_txt = f"\n\n⭐ BEST TODAY: {best['coin']} ({best['change']:+.1f}%) - Entry ${best['price']:,.2f} SL ${best['sl']:,.2f} TP ${best['tp']:,.2f}" if best else ""
    return f"📊 MARKET OVERVIEW:\n\n{lines}\n{verdict}{best_txt}"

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
            time.sleep(60)
            # OLD price alerts
            for chat_id, lst in list(ALERTS.items()):
                for coin, target in lst[:]:
                    try:
                        r = requests.get(f"https://api.coinbase.com/v2/prices/{coin}-USD/spot", timeout=10).json()
                        price = float(r["data"]["amount"])
                        if abs(price - target) / target < 0.005 or (price >= target and target > 0):
                            send(chat_id, f"🚨 ALERT! {coin} hit ${price:,.2f} - Your target was ${target:,.2f}\nTime to check /signal {coin}")
                            lst.remove((coin, target))
                    except:
                        pass
            # NEW: SL/TP tracking alerts
            for chat_id, lst in list(TRACKS.items()):
                for item in lst[:]:
                    try:
                        coin = item["coin"]
                        r = requests.get(f"https://api.coinbase.com/v2/prices/{coin}-USD/spot", timeout=10).json()
                        price = float(r["data"]["amount"])
                        # For BUY track: TP if price >= TP, SL if price <= SL
                        if item["signal"] == "BUY":
                            if price >= item["tp"]:
                                send(chat_id, f"🎉 TP HIT! {coin} hit ${price:,.2f}\nYour TP was ${item['tp']:,.2f}\nTake profit now on Bybit! Alhamdulillah profit!")
                                lst.remove(item)
                            elif price <= item["sl"]:
                                send(chat_id, f"⚠️ SL HIT! {coin} dropped to ${price:,.2f}\nYour SL was ${item['sl']:,.2f}\nExit to protect capital. Don't chase.")
                                lst.remove(item)
                        # For HOLD track: similar
                        elif item["signal"] == "HOLD":
                            if price >= item["tp"]:
                                send(chat_id, f"🎉 TP HIT! {coin} hit ${price:,.2f}\nYour TP was ${item['tp']:,.2f}\nTake profit!")
                                lst.remove(item)
                            elif price <= item["sl"]:
                                send(chat_id, f"⚠️ SL HIT! {coin} dropped to ${price:,.2f}\nYour SL was ${item['sl']:,.2f}")
                                lst.remove(item)
                    except:
                        pass
        except Exception as e:
            print("ALERT CHECK FAIL", e)

threading.Thread(target=check_alerts, daemon=True).start()

def handle(text, chat_id):
    print("HANDLE:", text)
    text = text.strip()
    if text == "/start":
        send(chat_id, "Assalamu Alaikum! Send /price BTC or /signal BTC or /market or /top or /track BTC or /halal BTC or /prayer")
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
    elif text == "/market":
        send(chat_id, get_market())
    elif text.startswith("/track"):
        try:
            parts = text.split()
            coin = parts[1] if len(parts) > 1 else "BTC"
            d = get_signal_data(coin)
            if not d:
                send(chat_id, "Could not get signal to track")
            elif d["signal"] == "SELL":
                send(chat_id, f"{coin} is SELL/WAIT now. No need to track. Wait for BUY signal. Use /alert {coin} 0 to set price alert instead.")
            else:
                TRACKS.setdefault(chat_id, []).append(d)
                send(chat_id, f"✅ TRACKING {coin}:\nEntry: ${d['price']:,.2f}\nSL: ${d['sl']:,.2f}\nTP: ${d['tp']:,.2f}\n\nI will ping you when SL or TP hits. No need to keep checking.")
        except:
            send(chat_id, "Use: /track BTC")
    elif text == "/tracks":
        lst = TRACKS.get(chat_id, [])
        if not lst:
            send(chat_id, "No active tracks. Use /track BTC")
        else:
            msg = "👀 Tracking:\n"
            for d in lst:
                msg += f"{d['coin']} Entry ${d['price']:,.2f} SL ${d['sl']:,.2f} TP ${d['tp']:,.2f}\n"
            send(chat_id, msg)
    elif text == "/cleartracks":
        TRACKS[chat_id] = []
        send(chat_id, "🗑️ All tracks cleared.")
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
    elif text == "/halal list":
        msg = "📋 ALL COINS:\n\n✅ HALAL:\nBTC ETH SOL XRP ADA LINK AVAX DOT LTC MATIC TRX XLM ATOM NEAR ALGO ARB OP SUI APT KAS HBAR VET FET RENDER INJ SEI TIA JUP PYTH\n\n⚠️ DOUBTFUL:\nUSDT USDC BNB DOGE SHIB PEPE WIF BONK FLOKI XMR ZEC LUNC LUNA\n\n❌ HARAM:\nAAVE COMP MKR LDO CAKE RLB FUN WIN\n\nCheck one: /halal BTC"
        send(chat_id, msg)
    elif text.startswith("/halal"):
        try:
            coin = text.split()[1].upper()
            result = HALAL_COINS.get(coin, "❓ I don't have a ruling for this coin yet.")
            send(chat_id, f"{coin}: {result}\n\nThis is general info, not a fatwa. Ask a scholar for your situation.")
        except:
            send(chat_id, "Use: /halal BTC")
    elif text == "/top":
        out = "🏆 TOP 5 SIGNALS:\n\n"
        for c in ["BTC", "ETH", "SOL", "LINK", "XRP"]:
            d = get_signal_data(c)
            if d:
                emoji = "🟢 BUY" if d["signal"] == "BUY" else "🔴 SELL" if d["signal"] == "SELL" else "🟡 HOLD"
                out += f"{c}: ${d['price']:,.2f} ({d['change']:+.1f}%) - {emoji}\nEntry ${d['price']:,.2f} SL ${d['sl']:,.2f} TP ${d['tp']:,.2f}\n\n"
        send(chat_id, out)
    else:
        send(chat_id, "Send /price BTC or /signal BTC or /market or /top or /track BTC or /halal BTC or /prayer")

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
