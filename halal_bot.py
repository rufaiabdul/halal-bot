import os, time, threading, requests
from flask import Flask

BOT_TOKEN = os.environ.get("BOT_TOKEN", "AAFCfrWx3DBuuG6HHr8KtvTItXYBJe_2lh4")
API = f"https://api.telegram.org/bot{BOT_TOKEN}"
app = Flask(__name__)

MAP = {"BTC":"bitcoin","ETH":"ethereum","SOL":"solana","BNB":"binancecoin","XRP":"ripple","USDT":"tether","USDC":"usd-coin","DOGE":"dogecoin","ADA":"cardano","TRX":"tron"}

HALAL = {
"BTC":"BTC: Scholars differ. Many say Halal as asset if no leverage/interest. Avoid futures/margin.",
"ETH":"ETH: Many say Halal as asset. Staking rewards debated. Avoid interest-based DeFi.",
"SOL":"SOL: Many say Halal as asset. Check project use. Avoid interest/lending.",
"BNB":"BNB: Debated - exchange token, some scholars say avoid due to BNB Vault interest.",
"XRP":"XRP: Many say Halal as asset - payment token.",
"USDT":"USDT: Debated - backed by interest-bearing assets, many scholars say avoid as store.",
"DOGE":"DOGE: Meme coin, high risk/gambling-like. Many scholars say avoid."
}

def send(chat_id, text):
    try:
        requests.post(f"{API}/sendMessage", json={"chat_id":chat_id,"text":text}, timeout=10)
    except Exception as e:
        print("SEND FAIL", e)

def get_price(coin):
    try:
        r = requests.get("https://api.coingecko.com/api/v3/simple/price", params={"ids":coin,"vs_currencies":"usd"}, timeout=10)
        return r.json()[coin]["usd"]
    except:
        return None

def handle(chat_id, text):
    t = text.strip()
    # Remove @botname if Telegram adds it: /top@halal_bot -> /top
    if "@" in t:
        t = t.split("@")[0] + (" " + " ".join(t.split()[1:]) if len(t.split())>1 else "")
    low = t.lower()
    print(f"HANDLE: '{low}'")
    if low.startswith("/start") or low.startswith("/help"):
        send(chat_id, "Salaam! Halal Bot V6\n\n/price BTC - live price\n/halal BTC - halal check\n/top - top 5 prices\n/convert 100 USDT to BTC\n/prayer - Kano times")
    elif low.startswith("/price"):
        parts = t.split()
        sym = parts[1].upper() if len(parts)>1 else "BTC"
        p = get_price(MAP.get(sym, sym.lower()))
        if p:
            send(chat_id, f"{sym} Price: ${p:,.2f} USD")
        else:
            send(chat_id, f"Could not get price for {sym}")
    elif low.startswith("/halal"):
        parts = t.split()
        sym = parts[1].upper() if len(parts)>1 else "BTC"
        send(chat_id, HALAL.get(sym, f"No ruling for {sym} yet."))
    elif low.startswith("/top"):
        msg = "Top 5:\n\n"
        for sym in ["BTC","ETH","SOL","BNB","XRP"]:
            p = get_price(MAP.get(sym, sym.lower()))
            if p:
                msg += f"{sym}: ${p:,.2f}\n"
        send(chat_id, msg)
    elif low.startswith("/convert"):
        try:
            parts = t.split()
            amount = float(parts[1])
            from_sym = parts[2].upper()
            to_sym = parts[4].upper()
            pf = get_price(MAP.get(from_sym, from_sym.lower()))
            pt = get_price(MAP.get(to_sym, to_sym.lower()))
            send(chat_id, f"{amount} {from_sym} = {(amount*pf)/pt:,.4f} {to_sym}")
        except:
            send(chat_id, "Use: /convert 100 USDT to BTC")
    elif low.startswith("/prayer"):
        try:
            r = requests.get("https://api.aladhan.com/v1/timingsByCity", params={"city":"Kano","country":"Nigeria","method":5}, timeout=10)
            tim = r.json()["data"]["timings"]
            send(chat_id, f"Kano Prayer Times:\n\nFajr: {tim['Fajr']}\nDhuhr: {tim['Dhuhr']}\nAsr: {tim['Asr']}\nMaghrib: {tim['Maghrib']}\nIsha: {tim['Isha']}")
        except:
            send(chat_id, "Could not get prayer times.")
    else:
        send(chat_id, "Send /price BTC or /halal BTC or /top or /prayer")

def listen():
    print("LISTEN STARTED")
    offset = 0
    while True:
        try:
            r = requests.get(f"{API}/getUpdates", params={"offset":offset,"timeout":30}, timeout=35)
            data = r.json()
            if not data.get("ok"):
                print("POLL:", data)
                time.sleep(3)
                continue
            for u in data.get("result", []):
                offset = u["update_id"] + 1
                msg = u.get("message", {})
                if "text" in msg:
                    handle(msg["chat"]["id"], msg["text"])
        except Exception as e:
            print("LOOP ERR", e)
            time.sleep(3)

@app.route("/")
def home():
    return "Halal Bot V6 Live"

threading.Thread(target=listen, daemon=True).start()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 10000)))
