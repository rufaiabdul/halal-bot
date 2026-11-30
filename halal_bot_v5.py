import requests, time, threading
from flask import Flask

BOT_TOKEN = "9093694939:AAEpIT2tXld9Syl5-VqeHdgw6D8TxkQP04Y"
API = f"https://api.telegram.org/bot{BOT_TOKEN}"

app = Flask(__name__)
@app.route('/')
def home():
    return "TEST BOT LIVE"

def send(chat_id, text):
    try:
        r = requests.post(f"{API}/sendMessage", json={"chat_id": chat_id, "text": text}, timeout=10)
        print(f"SEND RESULT: {r.text}", flush=True)
    except Exception as e:
        print(f"SEND ERROR: {e}", flush=True)

def listen():
    offset = 0
    print("LISTEN STARTED", flush=True)
    while True:
        try:
            r = requests.get(f"{API}/getUpdates", params={"offset": offset, "timeout": 30}, timeout=35)
            data = r.json()
            print(f"POLL: {data}", flush=True)
            for u in data.get("result", []):
                offset = u["update_id"] + 1
                msg = u.get("message", {})
                chat_id = msg.get("chat", {}).get("id")
                text = msg.get("text", "")
                print(f"GOT MESSAGE: {text} FROM {chat_id}", flush=True)
                send(chat_id, "I AM ALIVE! You said: " + text)
        except Exception as e:
            print(f"LISTEN ERROR: {e}", flush=True)
            time.sleep(5)

if __name__ == "__main__":
    threading.Thread(target=lambda: app.run(host="0.0.0.0", port=10000), daemon=True).start()
    listen()
