import os
import requests
import threading
import time
from flask import Flask
from datetime import datetime
import pytz
daily_users = set()
ALERTS = {}
TRACKS = {}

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
    "GOLD": "✅ HALAL - Gold - Physical gold, best store of value",
    "XAU": "✅ HALAL - Gold",
    "SILVER": "✅ HALAL - Silver - Physical silver",
    "XAG": "✅ HALAL - Silver",
    "OIL": "⚠️ DOUBTFUL - Oil - Scholars differ on futures, Spot only",
    "AAPL": "✅ HALAL - Apple - Phones, computers - Check debt ratio yearly",
    "MSFT": "✅ HALAL - Microsoft - Software, Windows, Office",
    "NVDA": "✅ HALAL - Nvidia - Computer chips for AI",
    "TSLA": "⚠️ DOUBTFUL - Tesla - Cars + Bitcoin + interest debt, scholars differ",
    "AMZN": "⚠️ DOUBTFUL - Amazon - Has interest income, mixed",
    "GOOGL": "⚠️ DOUBTFUL - Google - Has interest income, mixed",
    "META": "⚠️ DOUBTFUL - Meta/Facebook - Ads + interest, mixed",
    "NFLX": "⚠️ DOUBTFUL - Netflix - Entertainment, mixed content",
}

YAHOO_MAP = {
    "GOLD": "GC=F", "XAU": "GC=F",
    "SILVER": "SI=F", "XAG": "SI=F",
    "OIL": "CL=F",
    "AAPL": "AAPL", "MSFT": "MSFT", "NVDA": "NVDA", "TSLA": "TSLA",
    "AMZN": "AMZN", "GOOGL": "GOOGL", "META": "META", "NFLX": "NFLX",
    "EURUSD": "EURUSD=X", "GBPUSD": "GBPUSD=X",
    "USDJPY": "USDJPY=X", "AUDUSD": "AUDUSD=X",
    "USDCAD": "USDCAD=X", "NZDUSD": "NZDUSD=X",
    "USDCHF": "USDCHF=X", "EURGBP": "EURGBP=X",
    "EURJPY": "EURJPY=X", "GBPJPY": "GBPJPY=X",
    "AUDJPY": "AUDJPY=X", "CADJPY": "CADJPY=X",
    "CHFJPY": "CHFJPY=X", "EURAUD": "EURAUD=X",
    "GBPAUD": "GBPAUD=X", "EURCAD": "EURCAD=X",
    "GBPCHF": "GBPCHF=X", "USDNGN": "USDNGN=X",
    "EURNGN": "EURNGN=X", "GBPNGN": "GBPNGN=X",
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

def get_yahoo_data(yahoo_symbol):
    try:
        url = f"https://query1.finance.yahoo.com/v8/finance/chart/{yahoo_symbol}?range=2d&interval=1d"
        headers = {"User-Agent": "Mozilla/5.0"}
        r = requests.get(url, headers=headers, timeout=10).json()
        result = r["chart"]["result"][0]
        closes = result["indicators"]["quote"][0]["close"]
        closes = [c for c in closes if c is not None]
        if len(closes) >= 2:
            return closes[-1], closes[-2]
        elif len(closes) == 1:
            return closes[0], closes[0]
        return None, None
    except Exception as e:
        print("YAHOO FAIL", e)
        return None, None

def get_price_value(symbol):
    try:
        s = symbol.upper()
        if s in YAHOO_MAP:
            price, _ = get_yahoo_data(YAHOO_MAP[s])
            return price
        r = requests.get(f"https://api.coinbase.com/v2/prices/{s}-USD/spot", timeout=10).json()
        return float(r["data"]["amount"])
    except:
        return None

def get_price(symbol):
    try:
        s = symbol.upper()
        price = get_price_value(s)
        if price:
            return f"{s}: ${price:,.2f}"
        return None
    except Exception as e:
        print("PRICE FAIL", e)
        return None

def get_signal_data(symbol):
    try:
        s = symbol.upper()
        if s in YAHOO_MAP:
            now, yesterday_close = get_yahoo_data(YAHOO_MAP[s])
            if now is None:
                return None
        else:
            r = requests.get(f"https://api.coinbase.com/v2/prices/{s}-USD/spot", timeout=10).json()
            now = float(r["data"]["amount"])
            c = requests.get(f"https://api.exchange.coinbase.com/products/{s}-USD/candles?granularity=86400", timeout=10).json()
            yesterday_close = float(c[1][4])
        change = ((now - yesterday_close) / yesterday_close) * 100
        if change > 0.2:
            signal = "BUY"; sl = now * 0.98; tp = now * 1.04
        elif change < -0.2:
            signal = "SELL"; sl = now * 1.02; tp = now * 0.96
        else:
            signal = "HOLD"; sl = now * 0.99; tp = now * 1.015
        return {"coin": s, "price": now, "change": change, "signal": signal, "sl": sl, "tp": tp}
    except:
        return None

def get_signal(symbol):
    try:
        d = get_signal_data(symbol)
        if not d:
            return f"Could not get signal for {symbol}"
        now = d["price"]; change = d["change"]; sl = d["sl"]; tp = d["tp"]
        if d["signal"] == "BUY":
            signal_text = "🟢 BUY - Small uptrend" if change <= 2 else "🟢 STRONG BUY MOMENTUM"
            extra = "\nCopy SL/TP to Bybit Spot" if d["coin"] not in YAHOO_MAP else "\nFor Gold/Stocks: Spot only, no leverage"
        elif d["signal"] == "SELL":
            signal_text = "🔴 SELL / WAIT - Falling"
            extra = "\n⚠️ For Spot: DON'T BUY NOW. Wait 4-6h."
        else:
            signal_text = "🟡 HOLD / WAIT - Sideways"
            extra = "\nRange Trade (Small) - Wait for breakout, check again in 2h."
        amount = 10 / now if now < 1000 else 10 / now
        risk = abs(now - sl) * (10 / now)
        reward = abs(tp - now) * (10 / now)
        if d["coin"] in ["GOLD", "XAU"]:
            risk = abs(now - sl) * (100 / now)
            reward = abs(tp - now) * (100 / now)
            return f"""{d['coin']}: ${now:,.2f} (24h: {change:+.1f}%)
SIGNAL: {signal_text}
Time limit: Good for next 2-4 hours.

Entry: ${now:,.2f}
SL: ${sl:,.2f}
TP: ${tp:,.2f}
With $100: Risk ${risk:.2f} / Reward ${reward:.2f}{extra}"""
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
    coins = ["BTC", "ETH", "SOL", "LINK", "XRP", "GOLD"]
    greens = 0; reds = 0; lines = ""; best = None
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

# ===== NEW: SALAH MODE =====
def get_kano_prayer_dict():
    try:
        r = requests.get("https://api.aladhan.com/v1/timingsByCity?city=Kano&country=Nigeria&method=5", timeout=10)
        t = r.json()["data"]["timings"]
        return {k: v.split(' ')[0] for k, v in t.items()}
    except:
        return {"Fajr": "05:15", "Dhuhr": "12:35", "Asr": "15:55", "Maghrib": "18:20", "Isha": "19:35"}

def is_prayer_time_now():
    try:
        tz = pytz.timezone('Africa/Lagos')
        now = datetime.now(tz)
        now_min = now.hour * 60 + now.minute
        prayers = get_kano_prayer_dict()
        for name in ["Fajr", "Dhuhr", "Asr", "Maghrib", "Isha"]:
            p = prayers.get(name, "00:00")
            h, m = map(int, p.split(':'))
            p_min = h * 60 + m
            diff = now_min - p_min
            if 0 <= diff <= 25:
                return name
        return None
    except:
        return None

def get_prayer(city="Kano"):
    try:
        r = requests.get(f"https://api.aladhan.com/v1/timingsByCity?city={city}&country=Nigeria&method=5", timeout=10)
        t = r.json()["data"]["timings"]
        return f"🕌 Prayer Times - {city}:\nFajr: {t['Fajr']}\nDhuhr: {t['Dhuhr']}\nAsr: {t['Asr']}\nMaghrib: {t['Maghrib']}\nIsha: {t['Isha']}\n\n✅ Salah Mode: ON - Bot pauses alerts during prayer (25 mins)"
    except:
        return "Could not get prayer times. Try again."

# ===== NEW: NAIRA GOLD PRICE =====
def get_usd_ngn_rate():
    try:
        r = requests.get("https://open.er-api.com/v6/latest/USD", timeout=10).json()
        official = float(r['rates']['NGN'])
        return round(official * 1.075)
    except:
        try:
            r2 = requests.get("https://api.exchangerate-api.com/v4/latest/USD", timeout=10).json()
            official2 = float(r2['rates']['NGN'])
            return round(official2 * 1.075)
        except:
            return 1480.0
def get_gold_naira_text():
    gold = get_price_value("GOLD")
    rate = get_usd_ngn_rate()
    if gold is None:
        return "Gold price not available, try again"
    per_ounce = gold * rate
    per_gram = per_ounce / 31.1035
    per_gram_24k = per_gram
    per_gram_22k = per_gram * 0.916
    per_gram_18k = per_gram * 0.75
    tz = pytz.timezone('Africa/Lagos')
    now_str = datetime.now(tz).strftime('%H:%M')
    return (f"🏆 GOLD IN KANO - NAIRA PRICE\n\n"
            f"💵 GOLD USD: ${gold:,.2f} / oz\n"
            f"💱 USD/NGN: ₦{rate:,.0f}\n\n"
            f"🇳🇬 PER OUNCE: ₦{per_ounce:,.0f}\n"
            f"⚖️ PER GRAM 24K: ₦{per_gram_24k:,.0f}\n"
            f"⚖️ PER GRAM 22K: ₦{per_gram_22k:,.0f}\n"
            f"⚖️ PER GRAM 18K: ₦{per_gram_18k:,.0f}\n\n"
            f"📍 Kano Gold Shop Price (approx, before shop profit)\n"
            f"🕐 Updated: {now_str} WAT\n"
            f"Use /goldnaira anytime")

def check_alerts():
    while True:
        try:
            time.sleep(60)
            # SALAH MODE: Pause all alerts during prayer
            prayer_now = is_prayer_time_now()
            if prayer_now:
                print(f"SALAH MODE PAUSED - {prayer_now}")
                continue
            for chat_id, lst in list(ALERTS.items()):
                for coin, target in lst[:]:
                    try:
                        if coin in YAHOO_MAP:
                            price, _ = get_yahoo_data(YAHOO_MAP[coin])
                        else:
                            r = requests.get(f"https://api.coinbase.com/v2/prices/{coin}-USD/spot", timeout=10).json()
                            price = float(r["data"]["amount"])
                        if price and (abs(price - target) / target < 0.005 or (price >= target and target > 0)):
                            send(chat_id, f"🚨 ALERT! {coin} hit ${price:,.2f} - Your target was ${target:,.2f}\nTime to check /signal {coin}")
                            lst.remove((coin, target))
                    except:
                        pass
            for chat_id, lst in list(TRACKS.items()):
                for item in lst[:]:
                    try:
                        coin = item["coin"]
                        if coin in YAHOO_MAP:
                            price, _ = get_yahoo_data(YAHOO_MAP[coin])
                        else:
                            r = requests.get(f"https://api.coinbase.com/v2/prices/{coin}-USD/spot", timeout=10).json()
                            price = float(r["data"]["amount"])
                        if price is None:
                            continue
                        if item["signal"] in ["BUY", "HOLD"]:
                            if price >= item["tp"]:
                                send(chat_id, f"🎉 TP HIT! {coin} hit ${price:,.2f}\nYour TP was ${item['tp']:,.2f}\nTake profit now! Alhamdulillah profit!")
                                lst.remove(item)
                            elif price <= item["sl"]:
                                send(chat_id, f"⚠️ SL HIT! {coin} dropped to ${price:,.2f}\nYour SL was ${item['sl']:,.2f}\nExit to protect capital.")
                                lst.remove(item)
                    except:
                        pass
        except Exception as e:
            print("ALERT CHECK FAIL", e)

threading.Thread(target=check_alerts, daemon=True).start()
def daily_gold_loop():
    sent_today = ""
    while True:
        try:
            time.sleep(60)
            tz = pytz.timezone('Africa/Lagos')
            now = datetime.now(tz)
            today = now.strftime('%Y-%m-%d')
            if now.hour == 8 and now.minute == 0 and sent_today != today:
                sent_today = today
                text = get_gold_naira_text() + "\n\n" + get_forex_text()
                for cid in list(daily_users):
                    try:
                        send(cid, "☀️ Good morning! Daily Gold + Forex:\n\n" + text)
                    except:
                        pass
        except Exception as e:
            print("DAILY GOLD FAIL", e)

threading.Thread(target=daily_gold_loop, daemon=True).start()
def get_forex_text():
    out = "💱 FOREX:\n\n"
    for c in ["EURUSD", "GBPUSD", "USDJPY", "AUDUSD", "USDCAD", "NZDUSD", "USDCHF", "USDNGN"]:
        d = get_signal_data(c)
        if d:
            out += f"{c}: {d['price']:,.4f} ({d['change']:+.2f}%)\n"
    return out

def get_forex_naira_text():
    rate = get_usd_ngn_rate()
    out = "💱 FOREX IN NAIRA - 1 Unit = ?\n\n"
    try:
        eurusd = get_signal_data("EURUSD")["price"]
        gbpusd = get_signal_data("GBPUSD")["price"]
        audusd = get_signal_data("AUDUSD")["price"]
        nzdusd = get_signal_data("NZDUSD")["price"]
        usdjpy = get_signal_data("USDJPY")["price"]
        usdcad = get_signal_data("USDCAD")["price"]
        usdchf = get_signal_data("USDCHF")["price"]
        out += f"1 USD = ₦{rate:,.0f}\n"
        out += f"1 EUR = ₦{eurusd*rate:,.0f}\n"
        out += f"1 GBP = ₦{gbpusd*rate:,.0f}\n"
        out += f"1 AUD = ₦{audusd*rate:,.0f}\n"
        out += f"1 NZD = ₦{nzdusd*rate:,.0f}\n"
        out += f"1 CAD = ₦{rate/usdcad:,.0f}\n"
        out += f"1 CHF = ₦{rate/usdchf:,.0f}\n"
        out += f"1 JPY = ₦{rate/usdjpy:,.0f}\n"
    except:
        out += "Could not get Forex Naira now"
    return out
def handle(text, chat_id):
    print("HANDLE:", text)
    text = text.strip()
    if text == "/start":
        send(chat_id, "Assalamu Alaikum! Crypto + Gold + Stocks!\nSend /price BTC or /price GOLD or /price AAPL\n/signal GOLD /market /top /track BTC /halal AAPL /prayer\nNEW: /goldnaira - Gold price in Naira per gram\nNEW: /salah - Kano prayer times + Salah Mode")
    elif text.startswith("/price"):
        parts = text.split()
        coin = parts[1] if len(parts) > 1 else "BTC"
        p = get_price(coin)
        if p:
            send(chat_id, p)
        else:
            send(chat_id, f"Could not get price for {coin}")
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
                send(chat_id, f"{coin} is SELL/WAIT now. No need to track. Wait for BUY signal. Use /alert {coin} <price> to set price alert.")
            else:
                TRACKS.setdefault(chat_id, []).append(d)
                send(chat_id, f"✅ TRACKING {coin}:\nEntry: ${d['price']:,.2f}\nSL: ${d['sl']:,.2f}\nTP: ${d['tp']:,.2f}\n\nI will ping you when SL or TP hits.")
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
            rate = get_usd_ngn_rate()
            send(chat_id, f"{amt} USDT = {amt*rate:,.0f} NGN (rate ₦{rate:,.0f})")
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
            send(chat_id, "Use: /alert BTC 65000 or /alert GOLD 2600")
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
    elif text == "/goldnaira" or text == "/goldngn" or text == "/gold_naira":
        daily_users.add(chat_id)
        send(chat_id, get_gold_naira_text())
    elif text == "/salah" or text == "/prayer":
        send(chat_id, get_prayer("Kano"))
    elif text.startswith("/prayer"):
        parts = text.split()
        city = parts[1] if len(parts) > 1 else "Kano"
        send(chat_id, get_prayer(city))
    elif text == "/halal list":
        msg = "📋 ALL COINS:\n\n✅ HALAL:\nBTC ETH SOL XRP ADA LINK AVAX DOT LTC MATIC TRX XLM ATOM NEAR ALGO ARB OP SUI APT KAS HBAR VET FET RENDER INJ SEI TIA JUP PYTH\n\n⚠️ DOUBTFUL:\nUSDT USDC BNB DOGE SHIB PEPE WIF BONK FLOKI XMR ZEC LUNC LUNA\n\n❌ HARAM:\nAAVE COMP MKR LDO CAKE RLB FUN WIN\n\nGOLD / STOCKS:\n✅ GOLD SILVER AAPL MSFT NVDA\n⚠️ TSLA AMZN GOOGL META NFLX OIL\n\nCheck one: /halal GOLD or /halal AAPL"
        send(chat_id, msg)
    elif text.startswith("/halal"):
        try:
            coin = text.split()[1].upper()
            result = HALAL_COINS.get(coin, "❓ I don't have a ruling for this yet.")
            send(chat_id, f"{coin}: {result}\n\nThis is general info, not a fatwa. Ask a scholar for your situation.")
        except:
            send(chat_id, "Use: /halal BTC or /halal GOLD")
    elif text == "/top":
        out = "🏆 TOP 5 SIGNALS + GOLD:\n\n"
        for c in ["BTC", "ETH", "SOL", "LINK", "XRP", "GOLD"]:
            d = get_signal_data(c)
            if d:
                emoji = "🟢 BUY" if d["signal"] == "BUY" else "🔴 SELL" if d["signal"] == "SELL" else "🟡 HOLD"
                out += f"{c}: ${d['price']:,.2f} ({d['change']:+.1f}%) - {emoji}\nEntry ${d['price']:,.2f} SL ${d['sl']:,.2f} TP ${d['tp']:,.2f}\n\n"
        send(chat_id, out)
    elif text == "/stocks":
        out = "📈 STOCKS:\n\n"
        for c in ["AAPL", "MSFT", "NVDA", "TSLA", "GOLD", "SILVER"]:
            d = get_signal_data(c)
            if d:
                emoji = "🟢 BUY" if d["signal"] == "BUY" else "🔴 SELL" if d["signal"] == "SELL" else "🟡 HOLD"
                out += f"{c}: ${d['price']:,.2f} ({d['change']:+.1f}%) - {emoji}\n"
        send(chat_id, out)
    elif text == "/forexnaira" or text == "/forexngn":
        send(chat_id, get_forex_naira_text())
    elif text == "/forex":
        out = "💱 FOREX - LIVE PRICES:\n\n"
        for c in ["EURUSD", "GBPUSD", "USDJPY", "AUDUSD", "USDCAD", "NZDUSD", "USDCHF", "EURGBP", "EURJPY", "GBPJPY", "AUDJPY", "CADJPY", "CHFJPY", "EURAUD", "GBPAUD", "EURCAD", "GBPCHF", "USDNGN", "EURNGN", "GBPNGN"]:
            d = get_signal_data(c)
            if d:
                out += f"{c}: {d['price']:,.4f} ({d['change']:+.2f}%)\n"
        out += "\nUse /price EURUSD or /signal EURUSD"
        send(chat_id, out)
    else:
        send(chat_id, "Send /price BTC or /price GOLD or /signal GOLD or /market or /stocks or /halal GOLD\nNEW: /goldnaira - Gold in Naira | /salah - Prayer times")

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
