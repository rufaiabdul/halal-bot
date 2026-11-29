import threading, os
from http.server import BaseHTTPRequestHandler, HTTPServer
def _keep():
    class H(BaseHTTPRequestHandler):
        def do_GET(self):
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b"Bot is alive")
        def log_message(self, *a):
            pass
    try:
        HTTPServer(("0.0.0.0", int(os.environ.get("PORT", 10000))), H).serve_forever()
    except:
        pass
threading.Thread(target=_keep, daemon=True).start()
import requests
import time
import threading
from datetime import datetime

# === PUT YOUR REAL TOKEN AND CHAT ID ===
BOT_TOKEN = "9093694939:AAFhzjgHLs5SJYGAWsIOMF2RiWPwXl6Pj7g"
CHAT_ID = "5769987418"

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

def send(msg):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    requests.post(url, json={"chat_id": CHAT_ID, "text": msg})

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

def signal(sym):
    # Simple signal: compare price now vs 1 min ago logic in main loop
    return "📊 Signal: Watching..."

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
                text = msg.get("text", "").upper().strip()
                if text == "/PRICE":
                    send(get_price_text())
                elif text.startswith("/HALAL"):
                    parts = text.split()
                    if len(parts) > 1 and parts[1] in HALAL:
                        send(f"{parts[1]}: {HALAL[parts[1]]}")
                    else:
                        send("Type: /halal BTC\nCoins: BTC ETH SOL BNB XRP ADA DOGE PEPE USDT")
                elif text.startswith("/PROFIT"):
                    # /profit 1000 BTC
                    try:
                        parts = text.split()
                        amount = float(parts[1])
                        coin = parts[2]
                        p = get_prices()
                        price = p[IDS[coin]]["usd"]
                        coins_you_get = amount / price
                        send(f"💰 With ${amount} you get {coins_you_get:.4f} {coin} at ${price}\nIf {coin} goes up 10%, you make ${amount*0.10:.2f} profit InshaAllah")
                    except:
                        send("Type like: /profit 1000 BTC")
                elif text == "/SIGNAL":
                    send(get_price_text() + "\n\n📊 SIGNAL: BTC is strong above $59,000. If it stays above, UP trend. If it drops below $58,000, WAIT. This is not financial advice - do your own research.")
                elif text == "/START":
                    send("🤖 Salaam! V5 Commands:\n/price\n/halal BTC\n/profit 1000 BTC\n/signal")
        except:
            pass
        time.sleep(2)

threading.Thread(target=listen, daemon=True).start()
send("🤖 Halal Bot V5 Started! Try /signal and /profit 1000 BTC")

last = {}
while True:
    try:
        prices = get_prices()
        for sym, cid in IDS.items():
            price = prices[cid]["usd"]
            if cid in last:
                change = (price - last[cid]) / last[cid] * 100
                if abs(change) >= 2:
                    emoji = "🟢 UP" if change > 0 else "🔴 DOWN"
                    send(f"{emoji} {sym} ${price} ({change:.2f}%)\n{HALAL[sym]}")
            last[cid] = price
        print("Checked V5...", datetime.now())
    except Exception as e:
        print("Error:", e)
    time.sleep(60)
