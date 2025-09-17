# Multisport Bot (Fixed) — Tennis + Soccer + Basket

## Fix inclusi
- Tennis: confronto date corretto (niente più errore datetime64 vs datetime)
- Soccer: BTTS (Gol/No Gol) calcolato solo dai CSV (niente più errori 422)
- Soccer: Over/Under 2.5 preso dalle API (totals)
- Basket: invariato (Vincente + Totali punti)
- Telegram: messaggio completo con torneo, squadre, quota, probabilità, edge

## Deploy
1. Carica i file su GitHub
2. Crea Background Worker su Render
3. Build Command: `pip install -r requirements.txt`
4. Start Command: vuoto (usa Procfile) oppure `python download_csv.py && python bot.py`
5. Variabili d'ambiente: ODDS_API_KEY, TELEGRAM_TOKEN, TELEGRAM_CHAT_ID
