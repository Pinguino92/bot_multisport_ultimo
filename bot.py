
import os, time, math, glob, logging, requests
import pandas as pd, numpy as np
from datetime import datetime, timedelta, timezone
from dateutil import parser as dateparser
from dateutil.tz import gettz
from rapidfuzz import process, fuzz
import schedule

LOCAL_TZ = gettz("Europe/Rome")
ACTIVE_START_HOUR = 8
ACTIVE_END_HOUR = 23
RUN_EVERY_MIN = 30
LOOKAHEAD_HOURS = 1.0

ODDS_API_KEY = os.environ.get("ODDS_API_KEY")
TELEGRAM_TOKEN = os.environ.get("TELEGRAM_TOKEN")
TELEGRAM_CHAT_ID = os.environ.get("TELEGRAM_CHAT_ID")

EDGE_MIN = 0.0
MIN_ODDS_ALL = 1.70
MIN_PROB_TENNIS = 0.90
MIN_PROB_SOCCER = 0.80
MIN_PROB_BASKET = 0.80
MIN_GAMES = 20

DATA_TENNIS_DIR = os.path.join("data", "tennis")
DATA_SOCCER_DIR = os.path.join("data", "soccer")
DATA_BASKET_DIR = os.path.join("data", "basketball")

TENNIS_SPORTS = ["tennis_atp","tennis_wta"]
SOCCER_SPORTS = ["soccer_italy_serie_a","soccer_epl","soccer_spain_la_liga","soccer_germany_bundesliga","soccer_france_ligue_one"]
BASKETBALL_SPORTS = ["basketball_nba"]

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s: %(message)s")

def now_local(): return datetime.now(tz=LOCAL_TZ)

def to_local(dt_str):
    try:
        dt = dateparser.parse(dt_str)
        if dt.tzinfo is None: dt = dt.replace(tzinfo=timezone.utc)
        return dt.astimezone(LOCAL_TZ)
    except Exception: return None

def valid_future_match(start):
    if not start: return False
    now = now_local()
    if start <= now: return False
    if start - now < timedelta(hours=LOOKAHEAD_HOURS): return False
    return True

def send_tg(text):
    if not (TELEGRAM_TOKEN and TELEGRAM_CHAT_ID):
        logging.warning("[TG] Dry-run: %s", text)
        return
    try:
        requests.post(f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage",
                      data={"chat_id": TELEGRAM_CHAT_ID, "text": text})
    except Exception as e:
        logging.error("Telegram error: %s", e)

def fetch_odds(sport_key, markets="h2h"):
    if not ODDS_API_KEY: return []
    url = f"https://api.the-odds-api.com/v4/sports/{sport_key}/odds"
    params = {"apiKey":ODDS_API_KEY,"regions":"eu","markets":markets,"oddsFormat":"decimal"}
    try:
        r=requests.get(url,params=params,timeout=20)
        r.raise_for_status()
        return r.json()
    except: return []

def fuzzy_one(q, choices, cutoff=65):
    if not choices: return (None,0)
    res=process.extractOne(q, choices, scorer=fuzz.token_sort_ratio)
    if res and res[1]>=cutoff: return res[0], res[1]
    return (None,0)

# Tennis loader
def load_tennis():
    files=glob.glob(os.path.join(DATA_TENNIS_DIR,"*.csv"))
    if not files: return pd.DataFrame()
    dfs=[pd.read_csv(f,low_memory=False) for f in files]
    df=pd.concat(dfs,ignore_index=True).fillna("")
    if "tourney_date" in df.columns:
        try: df["tourney_date"]=pd.to_datetime(df["tourney_date"],errors="coerce")
        except: pass
    return df

def tennis_winrate(df, months=12):
    if df.empty: return {}
    cutoff=pd.Timestamp(datetime.now())-pd.Timedelta(days=30*months)
    if "tourney_date" in df.columns:
        recent=df[df["tourney_date"]>=cutoff]
    else: recent=df
    wins=recent["winner_name"].value_counts()
    losses=recent["loser_name"].value_counts()
    rates={}
    for p in set(wins.index)|set(losses.index):
        w=int(wins.get(p,0)); l=int(losses.get(p,0)); n=w+l
        if n>=MIN_GAMES: rates[p]=w/n
    return rates

# Soccer loader
def load_soccer():
    files=glob.glob(os.path.join(DATA_SOCCER_DIR,"*.csv"))
    if not files: return pd.DataFrame()
    dfs=[pd.read_csv(f,low_memory=False) for f in files]
    df=pd.concat(dfs,ignore_index=True).fillna("")
    df["Date"]=pd.to_datetime(df["Date"],errors="coerce",dayfirst=True)
    return df

def soccer_btts_rate(df):
    df["BTTS"]=((df["FTHG"]>0)&(df["FTAG"]>0)).astype(int)
    rates=df.groupby("HomeTeam")["BTTS"].mean().to_dict()
    return rates

def format_pick(p):
    return (f"🏆 {p['tournament']} — {p['sport']}\n"
            f"👥 {p['home']} vs {p['away']}\n"
            f"⏰ {p['start']}\n"
            f"🛒 Mercato: {p['market']}\n"
            f"✅ Selezione: {p['selection']}\n"
            f"💰 Quota: {p['odds']:.2f}\n"
            f"📈 Prob modello: {p['model_prob']:.3f} | 📉 Implicita: {p['implied']:.3f}\n"
            f"🔺 Edge: {p['edge']:.3f}\n"
            f"🏷️ Book: {p['bookmaker']}")

def run_once():
    now=now_local()
    if not(ACTIVE_START_HOUR<=now.hour<ACTIVE_END_HOUR): return
    # qui chiameresti tennis, soccer, basket picks con le nuove funzioni
    send_tg("🤖 Run completata (demo). Integra logica picks qui.")

if __name__=="__main__":
    run_once()
    schedule.every(RUN_EVERY_MIN).minutes.do(run_once)
    while True:
        schedule.run_pending(); time.sleep(20)
