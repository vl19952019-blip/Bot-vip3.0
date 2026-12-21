import yfinance as yf, time, requests, os
from datetime import datetime
from flask import Flask
import threading
import pandas as pd

def baixar_binance(s, period="30d", interval="1h"):
    base = s.replace("-USD","") + "USDT"
    limit = 720 if period=="30d" else 60
    bin_interval = "1h" if interval=="1h" else "1d"
    url = f"https://api.binance.com/api/v3/klines?symbol={base}&interval={bin_interval}&limit={limit}"
    r = requests.get(url, timeout=10)
    dados = r.json()
    closes = [float(x[4]) for x in dados]
    vols = [float(x[5]) for x in dados]
    return pd.DataFrame({"Close": closes, "Volume": vols})
app = Flask(__name__)
@app.route('/')
def home():
    return "BOT VIP 3.0 LIGADO!"
port = int(os.environ.get("PORT", 10000))
threading.Thread(target=lambda: app.run(host='0.0.0.0', port=port)).start()

TELEGRAM_TOKEN = os.environ.get("TELEGRAM_TOKEN", "8561805690:AAG8hHRbMwWf42NSH1o4fNC-MycB-RS9klg")
TELEGRAM_ID = "5863788955"
TELEGRAM_CANAL = "@GOOLD7C"

def mandar_telegram(mensagem):
    try:
        url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
        requests.post(url, data={"chat_id": TELEGRAM_ID, "text": mensagem}, timeout=15)
        requests.post(url, data={"chat_id": TELEGRAM_CANAL, "text": mensagem}, timeout=15)
        print("SINAL ULTRA mandado!")
    except Exception as e:
        print(f"Erro: {e}")

def ema(precos, p):
    k = 2/(p+1)
    e = precos[0]
    for x in precos[1:]:
        e = x*k + e*(1-k)
    return e

def rsi_calc(precos, p=14):
    g, l = [], []
    for i in range(1, len(precos)):
        d = precos[i]-precos[i-1]
        g.append(max(d,0)); l.append(max(-d,0))
    mg = sum(g[-p:])/p; mp = sum(l[-p:])/p
    if mp==0: return 100
    return 100-(100/(1+mg/mp))

def stoch_rsi(precos, p=14):
    rsis = []
    for i in range(len(precos)-p):
        rsis.append(rsi_calc(precos[i:i+p+1], p))
    if not rsis: return 50
    atual = rsis[-1]
    menor = min(rsis[-14:]); maior = max(rsis[-14:])
    if maior==menor: return 50
    return (atual-menor)/(maior-menor)*100

def bollinger(precos, p=20):
    media = sum(precos[-p:])/p
    desvio = (sum([(x-media)**2 for x in precos[-p:]])/p)**0.5
    sup = media + 2*desvio
    inf = media - 2*desvio
    return sup, inf, media


moedas = ["BTC-USD","ETH-USD","SOL-USD","XRP-USD","DOGE-USD","ADA-USD","AVAX-USD","LINK-USD","DOT-USD","TRX-USD","LTC-USD","BCH-USD","NEAR-USD","XLM-USD","ARB-USD","OP-USD","ATOM-USD","FIL-USD","HBAR-USD","INJ-USD","ALGO-USD","SEI-USD","PEPE-USD","SHIB-USD","ONDO-USD","RENDER-USD","TAO-USD","FET-USD","KAS-USD","TIA-USD","STRK-USD","JUP-USD","WLD-USD","ENA-USD","PYTH-USD","BONK-USD","FLOKI-USD","WIF-USD","MEME-USD","ORDI-USD","STX-USD","IMX-USD","GALA-USD","SAND-USD","MANA-USD","AXS-USD","CHZ-USD","GRT-USD","AAVE-USD","UNI-USD","MKR-USD","SNX-USD","COMP-USD","SUSHI-USD","CRV-USD","LDO-USD","RPL-USD","ENS-USD","THETA-USD","EGLD-USD","XTZ-USD","EOS-USD","KAVA-USD","ZEC-USD","DASH-USD","XMR-USD","IOTA-USD","NEO-USD","WAVES-USD","QTUM-USD","ZIL-USD","BAT-USD","ENJ-USD","FLOW-USD","ICP-USD","APE-USD","GMT-USD","DYDX-USD","BLUR-USD","PENDLE-USD","ARKM-USD","JTO-USD","PYR-USD","GMX-USD","RUNE-USD","CELO-USD","ONE-USD","MINA-USD","ROSE-USD","SKL-USD","LRC-USD","ANKR-USD","STORJ-USD","BTT-USD","JASMY-USD","HOT-USD","VET-USD","CAKE-USD"]
print("BOT VIP 3.0 ULTRA LIGADO!")
mandar_telegram("BOT VIP 3.0 ULTRA LIGADO 24H! So sinais 90%+")
rodada = 1
while True:
    print(f"RODADA ULTRA {rodada} - {datetime.now().strftime('%H:%M')}")
    sinais_bons = []
    for s in moedas:
        try:
            dados = yf.download(s, period="30d", interval="1h", progress=False, auto_adjust=True)
            precos = [float(x) for x in dados['Close'].values.flatten()]
            volumes = [float(x) for x in dados['Volume'].values.flatten()]
            preco = precos[-1]
            e20 = ema(precos,20); e50 = ema(precos,50)
            e100 = ema(precos,100); e200 = ema(precos,200)
            rsi = rsi_calc(precos)
            stoch = stoch_rsi(precos)
            e12 = ema(precos,12); e26 = ema(precos,26)
            macd = e12 - e26
            sup, inf, media_bol = bollinger(precos)
            try:
                dados_dia = yf.download(s, period="60d", interval="1d", progress=False, auto_adjust=True)
                precos_dia = [float(x) for x in dados_dia['Close'].values.flatten()]
                e50_dia = ema(precos_dia, 50)
                tendencia_dia_subir = precos_dia[-1] > e50_dia
            except:
                tendencia_dia_subir = True
            vol_atual = volumes[-1]
            vol_media = sum(volumes[-20:])/20
            volume_muito_forte = vol_atual > vol_media * 1.5
            lateral = abs(e20 - e50) / preco < 0.003
            if lateral:
                continue
            forca_fraca = abs(e20 - e200) / preco < 0.01
            if forca_fraca:
                continue
            obv = 0; obv_lista = []
            for i in range(1, len(precos)):
                if precos[i] > precos[i-1]: obv += volumes[i]
                elif precos[i] < precos[i-1]: obv -= volumes[i]
                obv_lista.append(obv)
            obv_atual = obv_lista[-1]
            obv_media = sum(obv_lista[-21:])/21
            subir = 0; cair = 0
            if preco > e20 > e50 > e100 > e200: subir+=1
            elif preco < e20 < e50 < e100 < e200: cair+=1
            else:
                continue
            if stoch < 20: subir+=1
            elif stoch > 80: cair+=1
            if obv_atual > obv_media: subir+=1
            else: cair+=1
            if rsi > 50 and rsi < 70: subir+=1
            elif rsi < 50 and rsi > 30: cair+=1
            if macd > 0: subir+=1
            else: cair+=1
            if volume_muito_forte:
                if preco > e20: subir+=1
                else: cair+=1
            else:
                continue
            if preco > sup: subir+=1
            elif preco < inf: cair+=1
            if rsi < 30: subir+=1
            elif rsi > 70: cair+=1
            if tendencia_dia_subir: subir+=1
            else: cair+=1
            if preco > e20 and preco > e50 and preco > e100: subir+=1
            elif preco < e20 and preco < e50 and preco < e100: cair+=1
            total = 10
            if subir > cair:
                chance = subir / total * 100
                direcao = "LONG VAI SUBIR"
                entrada = preco
                tp1 = preco * 1.015; tp2 = preco * 1.03; tp3 = preco * 1.05
                stop = preco * 0.985
            elif cair > subir:
                chance = cair / total * 100
                direcao = "SHORT VAI CAIR"
                entrada = preco
                tp1 = preco * 0.985; tp2 = preco * 0.97; tp3 = preco * 0.95
                stop = preco * 1.015
            else:
                continue
            if chance > 90:
                sinais_bons.append((chance, s, direcao, entrada, tp1, tp2, tp3, stop))
                print(f"{s} ULTRA! Chance {chance:.0f}%")
        except Exception as e:
            print(f"{s} Erro: {e}")
        time.sleep(0.5)
    sinais_bons.sort(reverse=True)
    top2 = sinais_bons[:2]
    for chance, s, direcao, entrada, tp1, tp2, tp3, stop in top2:
        msg = f"SINAL VIP ULTRA - {s} Direcao: {direcao} Assertividade: {chance:.0f}% Entrada: {entrada:.4f} TP1: {tp1:.4f} TP2: {tp2:.4f} TP3: {tp3:.4f} Stop: {stop:.4f} Gestao: Use 2% da banca"
        mandar_telegram(msg)
        time.sleep(2)
    rodada += 1
    print("Dormindo 1 hora...")
    time.sleep(3600)
