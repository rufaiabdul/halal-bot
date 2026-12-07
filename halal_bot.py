import os
import requests
import threading
import time
import re
import json
import urllib.parse
from flask import Flask
from datetime import datetime
import pytz

daily_users = set()
ALERTS = {}
TRACKS = {}
PRICE_CACHE = {}
IS_FALLBACK = set()

HARAM_SET = {
    "GTCO", "ZENITHBANK", "UBA", "ACCESSCORP", "FIDELITYBK", "FCMB",
    "STERLINGNG", "WEMABANK",
    "AAVE", "COMP", "MKR", "LDO", "CAKE", "RLB", "FUN", "WIN"
}
HARAM_REASON = {
    "GTCO": "GTBank - Banking with interest (Riba)",
    "ZENITHBANK": "Zenith Bank - Banking with interest (Riba)",
    "UBA": "UBA Bank - Banking with interest (Riba)",
    "ACCESSCORP": "Access Bank - Banking with interest (Riba)",
    "FIDELITYBK": "Fidelity Bank - Banking with interest (Riba)",
    "FCMB": "FCMB - Banking with interest (Riba)",
    "STERLINGNG": "Sterling Bank - Banking with interest (Riba)",
    "WEMABANK": "Wema Bank - Banking with interest (Riba)",
    "AAVE": "Aave - Lending with interest (Riba)",
    "COMP": "Compound - Lending with interest (Riba)",
    "MKR": "Maker - Lending / interest (Riba)",
    "LDO": "Lido - Staking interest (Riba)",
    "CAKE": "PancakeSwap - Yield / interest (Riba)",
    "RLB": "Rollbit - Gambling / Casino",
    "FUN": "FunToken - Gambling",
    "WIN": "Wink - Gambling",
}

FALLBACK_NGX = {
    "MTNN": (796.00, 796.00),
    "JAIZBANK": (6.50, 6.50),
    "BUAFOODS": (760.60, 760.60),
    "SEPLAT": (16241.90, 16241.90),
    "PRESCO": (1656.80, 1656.80),
    "DANGCEM": (1323.00, 1323.00),
    "BUACEMENT": (512.00, 512.00),
    "NESTLE": (1690.00, 1690.00),
    "DANGSUGAR": (63.00, 63.00),
    "NASCON": (68.00, 68.00),
    "TRANSCORP": (62.00, 62.00),
    "OKOMUOIL": (920.00, 920.00),
}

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
    "DANGCEM": "⚠️ DOUBTFUL - Dangote Cement - Has interest debt, check yearly",
    "BUACEMENT": "⚠️ DOUBTFUL - BUA Cement - Has interest debt",
    "BUAFOODS": "✅ HALAL - BUA Foods - Food production",
    "MTNN": "✅ HALAL - MTN Nigeria - Telecom",
    "SEPLAT": "✅ HALAL - Seplat - Oil & Gas production, Spot only",
    "NESTLE": "✅ HALAL - Nestle Nigeria - Food",
    "DANGSUGAR": "✅ HALAL - Dangote Sugar - Food",
    "NASCON": "✅ HALAL - Nascon - Salt / Food",
    "JAIZBANK": "✅ HALAL - Jaiz Bank - Islamic Bank, No Riba",
    "PRESCO": "✅ HALAL - Presco - Palm Oil",
    "OKOMUOIL": "✅ HALAL - Okomu Oil - Palm Oil",
    "TRANSCORP": "✅ HALAL - Transcorp - Power / Hotels",
    "UNILEVER": "✅ HALAL - Unilever - Food / Home products",
    "FLOURMILL": "✅ HALAL - Flour Mills - Food",
    "GUINNESS": "⚠️ DOUBTFUL - Guinness - Alcohol production",
    "NB": "⚠️ DOUBTFUL - Nigerian Breweries - Alcohol",
    "TOTAL": "✅ HALAL - TotalEnergies - Energy, Spot only",
    "CONOIL": "✅ HALAL - Conoil - Oil & Gas",
    "ETERNA": "✅ HALAL - Eterna - Oil & Gas",
    "TRANSCORPOWER": "✅ HALAL - Transcorp Power - Power",
    "AIICO": "⚠️ DOUBTFUL - AIICO - Insurance, scholars differ",
    "CUSTODIAN": "⚠️ DOUBTFUL - Custodian - Insurance, scholars differ",
    "VITAFOAM": "✅ HALAL - Vitafoam - Mattress / Foam",
    "CADBURY": "✅ HALAL - Cadbury - Food",
    "CHAMPION": "⚠️ DOUBTFUL - Champion Breweries - Alcohol",
    "JAPAULGOLD": "✅ HALAL - Japaul Gold - Mining",
    "ARADEL": "✅ HALAL - Aradel - Oil & Gas",
}

NGX_STOCKS = {
    "DANGCEM": "Dangote Cement", "BUACEMENT": "BUA Cement", "BUAFOODS": "BUA Foods",
    "MTNN": "MTN Nigeria",
    "SEPLAT": "Seplat Energy",
    "NESTLE": "Nestle Nigeria", "UNILEVER": "Unilever Nigeria", "DANGSUGAR": "Dangote Sugar",
    "NASCON": "Nascon Allied", "FLOURMILL": "Flour Mills", "GUINNESS": "Guinness Nigeria",
    "NB": "Nigerian Breweries", "TOTAL": "TotalEnergies Nigeria", "CONOIL": "Conoil",
    "ETERNA": "Eterna Oil", "JAIZBANK": "Jaiz Bank - Islamic Bank",
    "TRANSCORP": "Transcorp", "TRANSCORPOWER": "Transcorp Power", "AIICO": "AIICO Insurance",
    "CUSTODIAN": "Custodian Investment", "PRESCO": "Presco Palm Oil", "OKOMUOIL": "Okomu Oil",
    "VITAFOAM": "Vitafoam", "CADBURY": "Cadbury Nigeria", "CHAMPION": "Champion Breweries",
    "JAPAULGOLD": "Japaul Gold", "ARADEL": "Aradel Holdings",
}

YAHOO_MAP = {
    "GOLD": "GC=F", "XAU": "GC=F", "SILVER": "SI=F", "XAG": "SI=F", "OIL": "CL=F",
    "AAPL": "AAPL", "MSFT": "MSFT", "NVDA": "NVDA", "TSLA": "TSLA",
    "AMZN": "AMZN", "GOOGL": "GOOGL", "META": "META", "NFLX": "NFLX",
    "EURUSD": "EURUSD=X", "GBPUSD": "GBPUSD=X", "USDJPY": "USDJPY=X", "AUDUSD": "AUDUSD=X",
    "USDCAD": "USDCAD=X", "NZDUSD": "NZDUSD=X", "USDCHF": "USDCHF=X", "EURGBP": "EURGBP=X",
    "EURJPY": "EURJPY=X", "GBPJPY": "GBPJPY=X", "AUDJPY": "AUDJPY=X", "CADJPY": "CADJPY=X",
    "CHFJPY": "CHFJPY=X", "EURAUD": "EURAUD=X", "GBPAUD": "GBPAUD=X", "EURCAD": "EURCAD=X",
    "GBPCHF": "GBPCHF=X", "USDNGN": "USDNGN=X", "EURNGN": "EURNGN=X", "GBPNGN": "GBPNGN=X",
}
NGX_YAHOO = {
    "DANGCEM": "DANGCEM.LG", "BUACEMENT": "BUACEMENT.LG", "BUAFOODS": "BUAFOODS.LG",
    "MTNN": "MTNN.LG",
    "SEPLAT": "SEPLAT.LG",
    "NESTLE": "NESTLE.LG", "UNILEVER": "UNILEVER.LG", "DANGSUGAR": "DANGSUGAR.LG",
    "NASCON": "NASCON.LG", "FLOURMILL": "FLOURMILL.LG", "GUINNESS": "GUINNESS.LG",
    "NB": "NB.LG", "TOTAL": "TOTAL.LG", "CONOIL": "CONOIL.LG", "ETERNA": "ETERNA.LG",
    "JAIZBANK": "JAIZBANK.LG", "TRANSCORP": "TRANSCORP.LG",
    "TRANSCORPOWER": "TRANSCORPOWER.LG", "AIICO": "AIICO.LG", "CUSTODIAN": "CUSTODIAN.LG",
    "PRESCO": "PRESCO.LG", "OKOMUOIL": "OKOMUOIL.LG", "VITAFOAM": "VITAFOAM.LG",
    "CADBURY": "CADBURY.LG", "CHAMPION": "CHAMPION.LG", "JAPAULGOLD": "JAPAULGOLD.LG",
    "ARADEL": "ARADEL.LG",
}
YAHOO_MAP.update(NGX_YAHOO)

BOT_TOKEN = os.environ.get("BOT_TOKEN")
BASE = f"https://api.telegram.org/bot{BOT_TOKEN}"
app = Flask(__name__)

@app.route("/")
def home():
    return "HALAL BOT LIVE - CRYPTO + NGX TROVE"

def send(chat_id, text):
    try:
        requests.post(f"{BASE}/sendMessage", json={"chat_id": chat_id, "text": text}, timeout=10)
    except Exception as e:
        print("SEND FAIL", e)

def parse_yahoo_json(j):
    try:
        result = j["chart"]["result"]
        if not result:
            return None, None
        closes = result[0]["indicators"]["quote"][0]["close"]
        closes = [c for c in closes if c is not None]
        if len(closes) >= 2:
            return closes[-1], closes[-2]
        elif len(closes) == 1:
            return closes[0], closes[0]
        return None, None
    except:
        return None, None

def get_yahoo_via_proxy(yahoo_symbol):
    try:
        yahoo_url = f"https://query1.finance.yahoo.com/v8/finance/chart/{yahoo_symbol}?range=5d&interval=1d"
        proxy = f"https://api.allorigins.win/raw?url={urllib.parse.quote(yahoo_url, safe='')}"
        r = requests.get(proxy, timeout=8)
        if r.status_code != 200:
            return None, None
        j = r.json()
        return parse_yahoo_json(j)
    except Exception as e:
        print("PROXY FAIL", yahoo_symbol, e)
        return None, None

def get_google_ngx(symbol):
    try:
        s = symbol.replace(".LG", "")
        url = f"https://www.google.com/finance/quote/{s}:NGX?hl=en"
        headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}
        html = requests.get(url, headers=headers, timeout=8).text
        m = re.search(r'data-last-price="([\d,\.]+)"', html)
        if m:
            price = float(m.group(1).replace(",", ""))
            m2 = re.search(r'Previous close.*?([\d,\.]+)', html, re.DOTALL)
            prev = None
            if m2:
                try:
                    prev = float(m2.group(1).replace(",", ""))
                except:
                    prev = None
            if prev and prev > 0:
                return price, prev
            return price, price
        return None, None
    except Exception as e:
        print("GOOGLE FAIL", symbol, e)
        return None, None

# ===== REAL NGX CHANGE - KOBO 7D + 30D + YTD FALLBACK + STOCKANALYSIS API =====
def get_ngx_7d_change(symbol):
    s = symbol.replace(".LG", "")
    # 1. Kobo page: "7-day change of -0.06%" / "30-day change of -6.35%" / "year-to-date change of +55.77%"
    try:
        url = f"https://koboterminal.com/stocks/{s}"
        html = requests.get(url, headers={"User-Agent": "Mozilla/5.0"}, timeout=8).text
        m = re.search(r'7-day change of\s*([+-]?[\d\.]+)%', html)
        if m:
            val = float(m.group(1))
            print("KOBO 7D OK", s, val)
            if val != 0:
                return val
            # 7D is 0, try 30D
            m30 = re.search(r'30-day change of\s*([+-]?[\d\.]+)%', html)
            if m30:
                val30 = float(m30.group(1))
                print("KOBO 30D OK (7D was 0)", s, val30)
                if val30 != 0:
                    return val30
            # 7D + 30D both 0, try YTD
            m_ytd = re.search(r'year-to-date change of\s*([+-]?[\d\.]+)%', html)
            if m_ytd:
                val_ytd = float(m_ytd.group(1))
                print("KOBO YTD OK (7D+30D were 0)", s, val_ytd)
                return val_ytd
            return val
        m2 = re.search(r'7-day.*?([+-]?[\d\.]+)%', html, re.DOTALL)
        if m2:
            val = float(m2.group(1))
            print("KOBO 7D OK2", s, val)
            if val != 0:
                return val
            m30 = re.search(r'30-day.*?([+-]?[\d\.]+)%', html, re.DOTALL)
            if m30:
                val30 = float(m30.group(1))
                print("KOBO 30D OK2 (7D was 0)", s, val30)
                if val30 != 0:
                    return val30
            m_ytd = re.search(r'year-to-date.*?([+-]?[\d\.]+)%', html, re.DOTALL)
            if m_ytd:
                val_ytd = float(m_ytd.group(1))
                print("KOBO YTD OK2 (7D+30D were 0)", s, val_ytd)
                return val_ytd
            return val
        # No 7D at all, try 30D directly
        m30_only = re.search(r'30-day change of\s*([+-]?[\d\.]+)%', html)
        if m30_only:
            val30 = float(m30_only.group(1))
            print("KOBO 30D ONLY OK", s, val30)
            if val30 != 0:
                return val30
            m_ytd_only = re.search(r'year-to-date change of\s*([+-]?[\d\.]+)%', html)
            if m_ytd_only:
                return float(m_ytd_only.group(1))
            return val30
        # No 7D / 30D, try YTD directly
        m_ytd_only2 = re.search(r'year-to-date change of\s*([+-]?[\d\.]+)%', html)
        if m_ytd_only2:
            val_ytd = float(m_ytd_only2.group(1))
            print("KOBO YTD ONLY OK", s, val_ytd)
            return val_ytd
    except Exception as e:
        print("KOBO 7D FAIL", s, e)
    # 2. StockAnalysis API
    for ticker in [f"ngx:{s.lower()}", s.lower(), f"ngx-{s.lower()}"]:
        try:
            url = f"https://stockanalysis.com/api/symbol/s/{ticker}/history?range=1Y&period=Daily"
            r = requests.get(url, headers={"User-Agent": "Mozilla/5.0"}, timeout=8)
            if r.status_code != 200:
                continue
            j = r.json()
            data = j.get("data") or j.get("rows") or []
            if isinstance(data, list) and len(data) >= 8:
                closes = []
                for row in data:
                    if isinstance(row, dict) and row.get("c") is not None:
                        closes.append(float(row["c"]))
                    elif isinstance(row, list) and len(row) >= 2:
                        closes.append(float(row[1]))
                if len(closes) >= 8:
                    today = closes[0]
                    week_ago = closes[7]
                    if week_ago and week_ago > 0:
                        chg = ((today - week_ago) / week_ago) * 100
                        print("SA API 7D OK", s, ticker, chg)
                        if chg != 0:
                            return chg
                        if len(closes) >= 31:
                            month_ago = closes[30]
                            if month_ago and month_ago > 0:
                                chg30 = ((today - month_ago) / month_ago) * 100
                                print("SA API 30D OK (7D was 0)", s, chg30)
                                if chg30 != 0:
                                    return chg30
                        return chg
            if isinstance(data, list) and len(data) >= 8 and isinstance(data[0], list):
                closes = [float(x[1]) for x in data]
                today = closes[-1]
                week_ago = closes[-8]
                if week_ago > 0:
                    return ((today - week_ago) / week_ago) * 100
        except Exception as e:
            print("SA API 7D FAIL", ticker, e)
            continue
    # 3. StockAnalysis API type=chart
    for ticker in [f"ngx:{s.lower()}", s.lower()]:
        try:
            url = f"https://stockanalysis.com/api/symbol/s/{ticker}/history?type=chart&range=1Y"
            r = requests.get(url, headers={"User-Agent": "Mozilla/5.0"}, timeout=8)
            if r.status_code != 200:
                continue
            j = r.json()
            data = j.get("data", [])
            if isinstance(data, list) and len(data) >= 8:
                closes = [float(x[1]) for x in data if isinstance(x, list) and len(x) >= 2]
                if len(closes) >= 8:
                    today = closes[-1]
                    week_ago = closes[-8]
                    if week_ago > 0:
                        chg = ((today - week_ago) / week_ago) * 100
                        print("SA CHART 7D OK", s, chg)
                        if chg != 0:
                            return chg
                        if len(closes) >= 31:
                            month_ago = closes[-31]
                            if month_ago > 0:
                                chg30 = ((today - month_ago) / month_ago) * 100
                                print("SA CHART 30D OK (7D was 0)", s, chg30)
                                return chg30
                        return chg
        except Exception as e:
            print("SA CHART FAIL", ticker, e)
    print("7D CHANGE NOT FOUND", s)
    return None

def get_stockanalysis_ngx(symbol):
    try:
        s = symbol.replace(".LG", "")
        url = f"https://stockanalysis.com/stocks/NGX:{s}/"
        headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36", "Accept": "text/html"}
        html = requests.get(url, headers=headers, timeout=8).text
        m = re.search(r'"regularMarketPrice":\{"raw":([\d\.]+)', html)
        price = None
        if m:
            price = float(m.group(1))
        if price is None:
            m2 = re.search(r'"price":\s*([\d\.]+)', html)
            if m2:
                p = float(m2.group(1))
                if 0.1 < p < 100000:
                    price = p
        if price is None:
            return None, None
        return price, price
    except Exception as e:
        print("STOCKANALYSIS FAIL", symbol, e)
        return None, None

def get_kobo_ngx(symbol):
    try:
        s = symbol.replace(".LG", "")
        url = f"https://koboterminal.com/stocks/{s}"
        html = requests.get(url, headers={"User-Agent": "Mozilla/5.0"}, timeout=8).text
        m = re.search(r'₦([\d,\.]+)', html)
        if m:
            price = float(m.group(1).replace(",", ""))
            return price, price
        return None, None
    except Exception as e:
        print("KOBO FAIL", symbol, e)
        return None, None

def get_stooq_data(symbol):
    try:
        s = symbol.replace(".LG", "").lower() + ".ng"
        url = f"https://stooq.com/q/d/l/?s={s}&i=d"
        r = requests.get(url, headers={"User-Agent": "Mozilla/5.0"}, timeout=5).text.strip().splitlines()
        closes = []
        for line in r[1:]:
            parts = line.split(",")
            if len(parts) >= 5:
                try:
                    closes.append(float(parts[4]))
                except:
                    pass
        if len(closes) >= 2:
            return closes[-1], closes[-2]
        elif len(closes) == 1:
            return closes[0], closes[0]
        return None, None
    except Exception as e:
        print("STOOQ FAIL", symbol, e)
        return None, None

def get_yahoo_data(yahoo_symbol):
    now_ts = time.time()
    if yahoo_symbol in PRICE_CACHE:
        ts, val = PRICE_CACHE[yahoo_symbol]
        if now_ts - ts < 600:
            return val
    result = None
    if yahoo_symbol.endswith(".LG"):
        p1, p2 = get_stockanalysis_ngx(yahoo_symbol)
        if p1 is not None:
            result = (p1, p2)
    if result is None and yahoo_symbol.endswith(".LG"):
        p1, p2 = get_kobo_ngx(yahoo_symbol)
        if p1 is not None:
            result = (p1, p2)
    if result is None:
        try:
            url = f"https://query1.finance.yahoo.com/v8/finance/chart/{yahoo_symbol}?range=5d&interval=1d"
            r = requests.get(url, headers={"User-Agent": "Mozilla/5.0"}, timeout=5).json()
            p1, p2 = parse_yahoo_json(r)
            if p1 is not None:
                result = (p1, p2)
        except Exception as e:
            print("YAHOO FAIL", yahoo_symbol, e)
    if result is None:
        p1, p2 = get_yahoo_via_proxy(yahoo_symbol)
        if p1 is not None:
            result = (p1, p2)
    if result is None and yahoo_symbol.endswith(".LG"):
        p1, p2 = get_stooq_data(yahoo_symbol)
        if p1 is not None:
            result = (p1, p2)
    if result is None and yahoo_symbol.endswith(".LG"):
        p1, p2 = get_google_ngx(yahoo_symbol)
        if p1 is not None:
            result = (p1, p2)
    if result is None and yahoo_symbol.endswith(".LG"):
        base = yahoo_symbol.replace(".LG", "")
        if base in FALLBACK_NGX:
            result = FALLBACK_NGX[base]
            IS_FALLBACK.add(yahoo_symbol)
        else:
            IS_FALLBACK.discard(yahoo_symbol)
    else:
        IS_FALLBACK.discard(yahoo_symbol)
    if result is None:
        result = (None, None)
    PRICE_CACHE[yahoo_symbol] = (now_ts, result)
    return result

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
        if s in HARAM_SET:
            return None
        if s in YAHOO_MAP:
            now, yesterday_close = get_yahoo_data(YAHOO_MAP[s])
            if now is None:
                return None
            if s in NGX_STOCKS:
                chg7 = get_ngx_7d_change(YAHOO_MAP[s])
                if chg7 is not None:
                    change = chg7
                    print("NGX 7D/30D/YTD CHANGE USED", s, change)
                else:
                    change = ((now - yesterday_close) / yesterday_close) * 100 if yesterday_close else 0
            else:
                change = ((now - yesterday_close) / yesterday_close) * 100 if yesterday_close else 0
        else:
            r = requests.get(f"https://api.coinbase.com/v2/prices/{s}-USD/spot", timeout=10).json()
            now = float(r["data"]["amount"])
            c = requests.get(f"https://api.exchange.coinbase.com/products/{s}-USD/candles?granularity=86400", timeout=10).json()
            yesterday_close = float(c[1][4])
            change = ((now - yesterday_close) / yesterday_close) * 100 if yesterday_close else 0
        if s in NGX_STOCKS:
            if change > 0.5:
                signal = "BUY"; sl = now * 0.98; tp = now * 1.04
            elif change < -0.5:
                signal = "SELL"; sl = now * 1.02; tp = now * 0.96
            else:
                signal = "HOLD"; sl = now * 0.99; tp = now * 1.015
        else:
            if change > 0.2:
                signal = "BUY"; sl = now * 0.98; tp = now * 1.04
            elif change < -0.2:
                signal = "SELL"; sl = now * 1.02; tp = now * 0.96
            else:
                signal = "HOLD"; sl = now * 0.99; tp = now * 1.015
        return {"coin": s, "price": now, "change": change, "signal": signal, "sl": sl, "tp": tp}
    except Exception as e:
        print("SIGNAL DATA FAIL", symbol, e)
        return None

def is_ngx_open():
    tz = pytz.timezone('Africa/Lagos')
    now = datetime.now(tz)
    if now.weekday() >= 5:
        return False, "NGX CLOSED - Weekend. Opens Monday 9:30am"
    mins = now.hour * 60 + now.minute
    if mins < 570:
        return False, "NGX NOT OPEN YET - Opens 9:30am today"
    if mins > 870:
        return False, "NGX CLOSED - Closed 2:30pm. Opens tomorrow 9:30am"
    return True, "NGX OPEN"

def get_trove_fee(amount_naira):
    fee_one_way = amount_naira * 0.0165
    fee_round = amount_naira * 0.033
    return fee_one_way, fee_round

def get_ngx_signal_text(symbol):
    d = get_signal_data(symbol)
    if not d:
        return f"Could not get signal for {symbol}\n\nTry again in 5 mins, or check Trove app directly."
    open_now, msg = is_ngx_open()
    now = d["price"]; change = d["change"]; sl = d["sl"]; tp = d["tp"]
    if d["signal"] == "BUY":
        signal_text = "🟢 BUY - Uptrend (7-day)" if change <= 2 else "🟢 STRONG BUY MOMENTUM (7-day)"
        extra = "\nCopy SL/TP to Trove - NGX Spot only"
    elif d["signal"] == "SELL":
        signal_text = "🔴 SELL / WAIT - Falling (7-day)"
        extra = "\n⚠️ For Trove Spot: DON'T BUY NOW. Wait."
    else:
        signal_text = "🟡 HOLD / WAIT - Sideways (7-day)"
        extra = "\nWait for breakout, check again in 2h."
    risk = abs(now - sl) * (10000 / now)
    reward = abs(tp - now) * (10000 / now)
    fee_one, fee_round = get_trove_fee(10000)
    real_reward = reward - fee_round
    prayer_now = is_prayer_time_now()
    salah_note = f"\n🕌 SALAH MODE: {prayer_now} now - Pray first, trade after!" if prayer_now else ""
    halal = HALAL_COINS.get(symbol, "")
    is_fallback = YAHOO_MAP.get(symbol, "") in IS_FALLBACK
    fallback_note = "\n⚠️ Price is last known close (delayed) - Live sources blocked, check Trove for live price." if is_fallback else ""
    return f"""{symbol} - {NGX_STOCKS.get(symbol,'')}: ₦{now:,.2f} (7-day: {change:+.2f}%)
SIGNAL: {signal_text}
Halal: {halal}
Market: {msg}{fallback_note}
Time limit: Good for today only - NGX closes 2:30pm

Entry: ₦{now:,.2f}
SL: ₦{sl:,.2f}
TP: ₦{tp:,.2f}
With ₦10,000: Risk ₦{risk:.0f} / Reward ₦{reward:.0f}
💸 Trove Fee (Buy+Sell): ~₦{fee_round:.0f}
✅ Real Profit After Fees: ~₦{real_reward:.0f}{salah_note}{extra}"""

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
    per_gram_22k = per_gram * 0.916
    per_gram_18k = per_gram * 0.75
    tz = pytz.timezone('Africa/Lagos')
    now_str = datetime.now(tz).strftime('%H:%M')
    return (f"🏆 GOLD IN KANO - NAIRA PRICE\n\n"
            f"💵 GOLD USD: ${gold:,.2f} / oz\n"
            f"💱 USD/NGN: ₦{rate:,.0f}\n\n"
            f"🇳🇬 PER OUNCE: ₦{per_ounce:,.0f}\n"
            f"⚖️ PER GRAM 24K: ₦{per_gram:,.0f}\n"
            f"⚖️ PER GRAM 22K: ₦{per_gram_22k:,.0f}\n"
            f"⚖️ PER GRAM 18K: ₦{per_gram_18k:,.0f}\n\n"
            f"📍 Kano Gold Shop Price (approx, before shop profit)\n"
            f"🕐 Updated: {now_str} WAT\n"
            f"Use /goldnaira anytime")

def check_alerts():
    while True:
        try:
            time.sleep(60)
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
                            unit = "₦" if coin in NGX_STOCKS else "$"
                            send(chat_id, f"🚨 ALERT! {coin} hit {unit}{price:,.2f} - Your target was {unit}{target:,.2f}\nTime to check /signal {coin}")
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
                            unit = "₦" if coin in NGX_STOCKS else "$"
                            if price >= item["tp"]:
                                send(chat_id, f"🎉 TP HIT! {coin} hit {unit}{price:,.2f}\nYour TP was {unit}{item['tp']:,.2f}\nTake profit now! Alhamdulillah profit!")
                                lst.remove(item)
                            elif price <= item["sl"]:
                                send(chat_id, f"⚠️ SL HIT! {coin} dropped to {unit}{price:,.2f}\nYour SL was {unit}{item['sl']:,.2f}\nExit to protect capital.")
                                lst.remove(item)
                    except:
                        pass
        except Exception as e:
            print("ALERT CHECK FAIL", e)

threading.Thread(target=check_alerts, daemon=True).start()

def get_forex_text():
    out = "💱 FOREX:\n\n"
    for c in ["EURUSD", "GBPUSD", "USDJPY", "AUDUSD", "USDCAD", "NZDUSD", "USDCHF", "USDNGN"]:
        d = get_signal_data(c)
        if d:
            out += f"{c}: {d['price']:,.4f} ({d['change']:+.2f}%)\n"
    return out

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
        send(chat_id, "Assalamu Alaikum! Crypto + Gold + NGX Stocks - Halal Only, No Haram!\nSend /price BTC or /signal MTNN\n/market /ngx /ngxlist /top /track BTC /halal MTNN /prayer\nNEW: /ngx - Nigeria Stocks for Trove (Halal Only)\nNEW: /goldnaira - Gold price in Naira")
    elif text.startswith("/price"):
        parts = text.split()
        coin = parts[1].upper() if len(parts) > 1 else "BTC"
        if coin in HARAM_SET:
            send(chat_id, f"❌ {coin} is HARAM - {HARAM_REASON.get(coin,'Riba / Gambling')}\nRemoved from bot. Try Halal: /price MTNN or /price JAIZBANK")
        elif coin in NGX_STOCKS:
            d = get_signal_data(coin)
            if d:
                send(chat_id, f"{coin} - {NGX_STOCKS[coin]}: ₦{d['price']:,.2f} ({d['change']:+.1f}%) - Use /signal {coin} for Trove")
            else:
                send(chat_id, f"Could not get price for {coin}")
        else:
            p = get_price(coin)
            if p:
                send(chat_id, p)
            else:
                send(chat_id, f"Could not get price for {coin}")
    elif text.startswith("/signal"):
        parts = text.split()
        coin = parts[1].upper() if len(parts) > 1 else "BTC"
        if coin in HARAM_SET:
            send(chat_id, f"❌ {coin} is HARAM - {HARAM_REASON.get(coin,'Riba / Gambling')}\n\nI will not give a signal for Haram. Choose Halal instead:\nHalal NGX: MTNN, JAIZBANK, BUAFOODS, PRESCO, SEPLAT\nUse /signal MTNN")
        elif coin in NGX_STOCKS:
            send(chat_id, get_ngx_signal_text(coin))
        else:
            send(chat_id, get_signal(coin))
    elif text == "/market":
        send(chat_id, get_market())
    elif text.startswith("/track"):
        try:
            parts = text.split()
            coin = parts[1].upper() if len(parts) > 1 else "BTC"
            if coin in HARAM_SET:
                send(chat_id, f"❌ Cannot track {coin} - HARAM. Choose Halal.")
                return
            d = get_signal_data(coin)
            if not d:
                send(chat_id, "Could not get signal to track")
            elif d["signal"] == "SELL":
                send(chat_id, f"{coin} is SELL/WAIT now. No need to track. Wait for BUY signal. Use /alert {coin} <price> to set price alert.")
            else:
                TRACKS.setdefault(chat_id, []).append(d)
                unit = "₦" if coin in NGX_STOCKS else "$"
                send(chat_id, f"✅ TRACKING {coin}:\nEntry: {unit}{d['price']:,.2f}\nSL: {unit}{d['sl']:,.2f}\nTP: {unit}{d['tp']:,.2f}\n\nI will ping you when SL or TP hits.")
        except:
            send(chat_id, "Use: /track BTC")
    elif text == "/tracks":
        lst = TRACKS.get(chat_id, [])
        if not lst:
            send(chat_id, "No active tracks. Use /track BTC")
        else:
            msg = "👀 Tracking:\n"
            for d in lst:
                unit = "₦" if d['coin'] in NGX_STOCKS else "$"
                msg += f"{d['coin']} Entry {unit}{d['price']:,.2f} SL {unit}{d['sl']:,.2f} TP {unit}{d['tp']:,.2f}\n"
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
            if coin in HARAM_SET:
                send(chat_id, f"❌ Cannot set alert for {coin} - HARAM.")
                return
            target = float(parts[2])
            ALERTS.setdefault(chat_id, []).append((coin, target))
            unit = "₦" if coin in NGX_STOCKS else "$"
            send(chat_id, f"✅ Alert set: I will ping you when {coin} hits {unit}{target:,.2f}")
        except:
            send(chat_id, "Use: /alert BTC 65000 or /alert MTNN 400")
    elif text == "/alerts":
        lst = ALERTS.get(chat_id, [])
        if not lst:
            send(chat_id, "No active alerts.")
        else:
            msg = "🔔 Your alerts:\n"
            for c, t in lst:
                unit = "₦" if c in NGX_STOCKS else "$"
                msg += f"{c} at {unit}{t}\n"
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
        msg = "📋 ALL COINS - HALAL ONLY BOT:\n\n✅ HALAL:\nBTC ETH SOL XRP ADA LINK AVAX DOT LTC MATIC TRX XLM ATOM NEAR ALGO ARB OP SUI APT KAS HBAR VET FET RENDER INJ SEI TIA JUP PYTH\n\n⚠️ DOUBTFUL:\nUSDT USDC BNB DOGE SHIB PEPE WIF BONK FLOKI XMR ZEC LUNC LUNA\n\n❌ HARAM: Removed from bot - Bot will not show Haram.\n\nGOLD / STOCKS:\n✅ GOLD SILVER AAPL MSFT NVDA\n⚠️ TSLA AMZN GOOGL META NFLX OIL\n\nNGX HALAL: MTNN SEPLAT BUAFOODS JAIZBANK PRESCO\nNGX HARAM: Removed - No Riba Banks\n\nCheck one: /halal GOLD or /halal MTNN"
        send(chat_id, msg)
    elif text.startswith("/halal"):
        try:
            coin = text.split()[1].upper()
            if coin in HARAM_SET:
                send(chat_id, f"{coin}: ❌ HARAM - {HARAM_REASON.get(coin,'Riba / Gambling')}\nRemoved from bot. Choose Halal instead.\n\nThis is general info, not a fatwa. Ask a scholar for your situation.")
            else:
                result = HALAL_COINS.get(coin, "❓ I don't have a ruling for this yet.")
                send(chat_id, f"{coin}: {result}\n\nThis is general info, not a fatwa. Ask a scholar for your situation.")
        except:
            send(chat_id, "Use: /halal BTC or /halal MTNN")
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
    elif text == "/ngx" or text == "/trove" or text == "/nigeria":
        send(chat_id, "⏳ Loading NGX... please wait 10 sec...")
        out = "🇳🇬 NGX - NIGERIA STOCKS (Trove) - HALAL ONLY:\n\n"
        found = 0
        for c in ["MTNN", "JAIZBANK", "BUAFOODS", "SEPLAT", "PRESCO"]:
            d = get_signal_data(c)
            if d:
                found += 1
                emoji = "🟢 BUY" if d["signal"] == "BUY" else "🔴 SELL" if d["signal"] == "SELL" else "🟡 HOLD"
                out += f"{c}: ₦{d['price']:,.2f} ({d['change']:+.2f}%) - {emoji}\n"
        if found == 0:
            out += "NGX prices unavailable right now.\nTry again in 5 mins or check Trove app.\n"
        out += "\nUse /signal MTNN or /signal JAIZBANK\nUse /ngxlist for ALL 27 Halal NGX stocks"
        send(chat_id, out)
    elif text == "/ngxlist":
        msg = "📋 ALL NGX STOCKS IN BOT - HALAL ONLY (27):\n\n" + ", ".join(list(NGX_STOCKS.keys()))
        msg += "\n\nHaram banks REMOVED.\nCheck one: /signal MTNN"
        send(chat_id, msg)
    else:
        send(chat_id, "Send /price BTC or /signal MTNN or /market or /ngx or /halal MTNN\nNEW: /ngx - Nigeria Stocks for Trove (Halal Only) | /goldnaira - Gold in Naira | /salah - Prayer times")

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
