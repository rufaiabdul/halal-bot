import os, time, threading, requests
from flask import Flask

BOT_TOKEN = os.environ.get("BOT_TOKEN", "9093694939:AAEe0bKPiSu_WIYE8cJu72KgMgu3Aoq6j0k")
API = f"https://api.telegram.org/bot{BOT_TOKEN}"
app = Flask(__name__)

def send(chat_id, text):
    try:
        r = requests.post(f"{API}/sendMessage", json={"chat_id":chat_id,"text":text}, timeout=10)
        print("SEND RESULT:", r.text[:300])
    except Exception as e:
        print("SEND FAIL", e)
        print("SEND RESULT:", r.text[:300])
    except Exception as e:
        print("SEND FAIL", e)
        print("SEND RESULT:", r.text[:300])
    except Exception as e:
        print("SEND FAIL", e)
        print("SEND RESULT:", r.text[:200])
    except Exception as e:
        print("SEND FAIL", e)
    except Exception as e:
        print("SEND FAIL", e)

def get_price(symbol):
    mapping = {"BTC":"bitcoin","ETH":"ethereum","SOL":"solana","BNB":"bnb","USDT":"tether","XRP":"xrp","ADA":"cardano","DOGE":"dogecoin"}
    coin = mapping.get(symbol.upper(), symbol.lower())
    try:
        r = requests.get(f"https://api.coingecko.com/api/v3/simple/price?ids={coin}&vs_currencies=usd&include_24hr_change=true", timeout=10).json()
        if coin in r:
            p = r[coin]['usd']
            ch = r[coin].get('usd_24h_change', 0)
            return f"{symbol.upper()}: ${p:,.2f} | 24h: {ch:+.2f}%"
    except Exception as e:
        print("PRICE FAIL", e)
    return None

def handle(chat_id, text):
    t = text.strip().lower()
    print(f"HANDLE: {t}")
    if t.startswith("/start") or t.startswith("/help"):
        send(chat_id, "Salaam! Halal Bot\n\n/price BTC - live price\n/halal BTC - halal check\n/top - top 5 prices\n/prayer - Kano times")
    elif t.startswith("/price"):
        parts = text.split()
        sym = parts[1].upper() if len(parts)>1 else "BTC"
        p = get_price(sym)
        send(chat_id, f"{sym} Price: ${p:,.2f} USD" if p else f"Could not get price for {sym}")
    elif t.startswith("/halal"):
        parts = text.split()
        sym = parts[1].upper() if len(parts)>1 else "BTC"
        d = {"BTC":"Halal as asset - many scholars allow, avoid leverage.","ETH":"Halal as asset - staking debated.","SOL":"Halal as asset - check project.","BNB":"Debated - exchange token."}
        send(chat_id, d.get(sym, f"No ruling for {sym} yet."))
    elif t.startswith("/top"):
        msg = "Top 5:\n\n"
        for sym in ["BTC","ETH","SOL","BNB","XRP"]:
            p = get_price(sym)
            if p: msg += f"{sym}: ${p:,.2f}\n"
        send(chat_id, msg)
    elif t.startswith("/prayer"):
        try:
            r = requests.get("https://api.aladhan.com/v1/timingsByCity", params={"city":"Kano","country":"Nigeria","method":5}, timeout=10)
            tim = r.json()["data"]["timings"]
            send(chat_id, f"Kano:\nFajr: {tim['Fajr']}\nDhuhr: {tim['Dhuhr']}\nAsr: {tim['Asr']}\nMaghrib: {tim['Maghrib']}\nIsha: {tim['Isha']}")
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
                print("POLL:", data); time.sleep(3); continue
            for u in data.get("result", []):
                offset = u["update_id"] + 1
                msg = u.get("message", {})
                if "text" in msg:
                    handle(msg["chat"]["id"], msg["text"])
        except Exception as e:
            print("LOOP ERR", e); time.sleep(3)

@app.route("/")
def home(): return "Halal Bot Live"
threading.Thread(target=listen, daemon=True).start()
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 10000)))
