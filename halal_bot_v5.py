import requests
import time
import threading
from flask import Flask

# === PUT YOUR NEW TOKEN HERE ===
BOT_TOKEN = "9093694939:AAEpIT2tXld9Syl5-VqeHdgw6D8TxkQP04Y"
CHAT_ID = "5769987418"

app = Flask(__name__)

@app.route('/')
def home():
    return "Bot is alive!"

def run_web():
    import os
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)

threading.Thread(target=run_web, daemon=True).start()

HALAL = {
    "BTC": "✅ Halal - Digital Gold",
    "ETH": "✅ Halal - Utility",
    "SOL": "⚠️ Doubtful - Staking may be Riba",
    "BNB": "⚠️ Doubtful - Exchange token",
    "XRP": "✅ Halal - Payment",
    "ADA": "✅ Halal - Utility",
    "DOGE": "⚠️ Doubtful - Meme, no utility",
    "PEPE": "⛔ Haram - Meme gambling coin",
    "USDT": "✅ Halal - Stable Dollar",
}

IDS = {"BTC":"bitcoin","ETH":"ethereum","SOL":"solana","BNB":"binancecoin","XRP":"ripple","ADA":"cardano","DOGE":"dogecoin","PEPE":"pepe","USDT":"tether"}

def send(msg, chat_id=None):
    if chat_id is None:
        chat_id = CHAT_ID
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    requests.post(url, json={"chat_id": chat_id, "text": msg})

def get_prices():
    ids = ",".join(IDS.values())
    url = f"https://api.coingecko.com/api/v3/simple/price?ids={ids}&vs_currencies=usd"
    return requests.get(url, timeout=10).json()

def get_price_text():
    p = get_prices()
    text = "💰 LIVE PRICES:\n\n"
    for sym, cid in IDS.items():
        price = p[cid]["usd"]
        text += f"{sym}: ${price} - {HALAL[sym]}\n"
    return text

last_update = 0
def listen():
    global last_update
    while True:
        try:
            url = f"https://api.telegram.org/bot{BOT_TOKEN}/getUpdates?offset={last_update+1}&timeout=10"
            data = requests.get(url, timeout=15).json()
            for upd in data.get("result", []):
                last_update = upd["update_id"]
                msg = upd.get("message", {})
                chat_id = msg.get("chat", {}).get("id")
                text = msg.get("text", "").upper().strip()
                if text == "/PRICE":
                    send(get_price_text(), chat_id)
                elif text.startswith("/HALAL"):
                    parts = text.split()
                    if len(parts) > 1 and parts[1] in HALAL:
                        send(f"{parts[1]}: {HALAL[parts[1]]}", chat_id)
                    else:
                        send("Type: /halal BTC\nCoins: BTC ETH SOL BNB XRP ADA DOGE PEPE USDT", chat_id)
                elif text.startswith("/PROFIT"):
                    try:
                        parts = text.split()
                        amount = float(parts[1])
                        coin = parts[2]
                        p = get_prices()
                        price = p[IDS[coin]]["usd"]
                        coins_you_get = amount / price
                        send(f"💰 With ${amount} you get {coins_you_get:.4f} {coin} at ${price}\nIf {coin} goes up 10%, you make ${amount*0.10:.2f} profit InshaAllah", chat_id)
                    except:
                        send("Type like: /profit 1000 BTC", chat_id)
                elif text == "/SIGNAL":
                    send(get_price_text() + "\n\n📊 SIGNAL: BTC is strong above $59,000. If it stays above, UP trend. If it drops below $58,000, WAIT. This is not financial advice - do your own research.", chat_id)
                elif text == "/START":
                    send("🤖 Salaam! V5 Commands:\n/price\n/halal BTC\n/profit 1000 BTC\n/signal", chat_id)
        except Exception as e:
            print("listen error:", e)
        time.sleep(2)

threading.Thread(target=listen, daemon=True).start()

# Keep alive - main loop
while True:
    time.sleep(10)
