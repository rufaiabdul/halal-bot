import requests, time, threading
from flask import Flask

BOT_TOKEN = "9093694939:AAFJQTP0jd6mNcvfNY0HtOVuoj7ighTjBhg"
API = f"https://api.telegram.org/bot{BOT_TOKEN}"

app = Flask(__name__)
@app.route('/')
def home():
    return "Halal Bot V5 Live"

def send(chat_id, text):
    try:
        r = requests.post(f"{API}/sendMessage", json={"chat_id": chat_id, "text": text}, timeout=10)
        print(f"SEND: {r.text}", flush=True)
    except Exception as e:
        print(f"SEND ERROR: {e}", flush=True)

def get_price(symbol):
    try:
        r = requests.get("https://api.coingecko.com/api/v3/simple/price", params={"ids": symbol, "vs_currencies": "usd"}, timeout=10)
        return r.json().get(symbol, {}).get("usd")
    except:
        return None

MAP = {"BTC":"bitcoin","ETH":"ethereum","SOL":"solana","BNB":"binancecoin","XRP":"ripple","ADA":"cardano","DOGE":"dogecoin","USDT":"tether","USDC":"usd-coin"}

HALAL = {
 "BTC":"HALAL - Bitcoin is generally considered Halal (decentralized, no riba).",
 "ETH":"HALAL with caution - Ethereum staking rewards need scholar review.",
 "SOL":"HALAL with caution - Check project use case.",
 "BNB":"QUESTIONABLE - BNB Chain has many DeFi / interest projects.",
 "XRP":"HALAL with caution - Centralized but no riba in itself.",
 "ADA":"HALAL - Cardano is generally considered Halal.",
 "DOGE":"QUESTIONABLE - Meme coin, high speculation / gharar.",
 "USDT":"HALAL as stablecoin for transactions, not for interest.",
 "USDC":"HALAL as stablecoin for transactions, not for interest.",
}

def handle(chat_id, text):
    t = text.strip()
    low = t.lower()
    if low in ["/start","/help"]:
        send(chat_id, "Salaam! Halal Bot V6\n\n/price BTC - live price\n/halal BTC - halal check\n/top - top 5 prices\n/convert 100 USDT to BTC\n/prayer - Kano times\n\nTry: /top")
    elif low.startswith("/price"):
        parts = t.split()
        sym = parts[1].upper() if len(parts)>1 else "BTC"
        coin = MAP.get(sym, sym.lower())
        p = get_price(coin)
        if p:
            send(chat_id, f"{sym} Price: ${p:,.2f} USD")
        else:
            send(chat_id, f"Could not get price for {sym}. Try BTC, ETH, SOL")
    elif low.startswith("/halal"):
        parts = t.split()
        sym = parts[1].upper() if len(parts)>1 else "BTC"
        send(chat_id, HALAL.get(sym, f"No ruling saved for {sym} yet. Ask a scholar."))
        elif low == "/top":
        msg = "📈 TOP 5:\n\n"
        for sym in ["BTC","ETH","SOL","BNB","XRP"]:
            coin = MAP.get(sym, sym.lower())
            p = get_price(coin)
            if p:
                msg += f"{sym}: ${p:,.2f}\n"
        send(chat_id, msg)
    elif low.startswith("/convert"):
        try:
            # /convert 100 USDT to BTC
            parts = t.split()
            amount = float(parts[1])
            from_sym = parts[2].upper()
            to_sym = parts[4].upper()
            p_from = get_price(MAP.get(from_sym, from_sym.lower()))
            p_to = get_price(MAP.get(to_sym, to_sym.lower()))
            result = (amount * p_from) / p_to
            send(chat_id, f"{amount} {from_sym} = {result:,.4f} {to_sym}")
        except:
            send(chat_id, "Use: /convert 100 USDT to BTC")
    elif low == "/prayer":
        try:
            r = requests.get("https://api.aladhan.com/v1/timingsByCity", params={"city":"Kano","country":"Nigeria","method":5}, timeout=10)
            tim = r.json()["data"]["timings"]
            send(chat_id, f"🕌 Kano Prayer Times:\n\nFajr: {tim['Fajr']}\nDhuhr: {tim['Dhuhr']}\nAsr: {tim['Asr']}\nMaghrib: {tim['Maghrib']}\nIsha: {tim['Isha']}")
        except:
            send(chat_id, "Could not get prayer times. Try again.")
    elif low in ["/start","/help"]:
        # keep this if you already have it, ignore if duplicate
        pass
    else:
        send(chat_id, "Send /price BTC or /halal BTC or /top or /prayer")

def listen():
    offset = 0
    print("LISTEN STARTED", flush=True)
    while True:
        try:
            r = requests.get(f"{API}/getUpdates", params={"offset": offset, "timeout": 30}, timeout=35)
            for u in r.json().get("result", []):
                offset = u["update_id"] + 1
                msg = u.get("message", {})
                chat_id = msg.get("chat", {}).get("id")
                text = msg.get("text", "")
                if chat_id and text:
                    handle(chat_id, text)
        except Exception as e:
            print(f"LISTEN ERROR: {e}", flush=True)
            time.sleep(5)

if __name__ == "__main__":
    threading.Thread(target=lambda: app.run(host="0.0.0.0", port=10000), daemon=True).start()
    listen()
