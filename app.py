import streamlit as st
import yfinance as yf
import pandas as pd
import numpy as np

st.set_page_config(page_title="Ramesh ATR Screener", page_icon="📈", layout="wide")
st.title("📈 Ramesh NSE 4-in-1 ATR, SuperTrend, BB & RSI Screener")
st.markdown("**నియమం:** `5M ATR < 20M ATR` + `SuperTrend (10,3) గ్రీన్` + `Bollinger లో-జోన్` + `RSI (14) 45-62`")

STOCKS = [
    "RELIANCE.NS", "TCS.NS", "HDFCBANK.NS", "INFY.NS", "ICICIBANK.NS", "HINDUNILVR.NS",
    "ITC.NS", "SBIN.NS", "BHARTIARTL.NS", "KOTAKBANK.NS", "LT.NS", "AXISBANK.NS",
    "ASIANPAINT.NS", "MARUTI.NS", "TITAN.NS", "SUNPHARMA.NS", "BAJFINANCE.NS",
    "ULTRACEMCO.NS", "WIPRO.NS", "NESTLEIND.NS", "HCLTECH.NS", "M&M.NS", "NTPC.NS",
    "POWERGRID.NS", "TATASTEEL.NS", "JSWSTEEL.NS", "TATAMOTORS.NS", "ADANIENT.NS",
    "ADANIPORTS.NS", "ONGC.NS", "COALINDIA.NS", "GRASIM.NS", "TECHM.NS", "HINDALCO.NS",
    "DRREDDY.NS", "CIPLA.NS", "APOLLOHOSP.NS", "EICHERMOT.NS", "DIVISLAB.NS", "BAJAJFINSV.NS",
    "BRITANNIA.NS", "HEROMOTOCO.NS", "INDUSINDBK.NS", "SBILIFE.NS", "HDFCLIFE.NS",
    "BPCL.NS", "TATACONSUM.NS", "UPL.NS", "BAJAJ-AUTO.NS", "BEL.NS", "HAL.NS",
    "TRENT.NS", "ZOMATO.NS", "DLF.NS", "VBL.NS", "SIEMENS.NS", "ABB.NS", "PIDILITIND.NS",
    "HAVELLS.NS", "GODREJCP.NS", "DABUR.NS", "MARICO.NS", "COLPAL.NS", "BERGEPAINT.NS",
    "INDIGO.NS", "IRCTC.NS", "TVSMOTOR.NS", "MOTHERSON.NS", "BOSCHLTD.NS", "MRF.NS",
    "CHOLAFIN.NS", "SHRIRAMFIN.NS", "BAJAJHLDNG.NS", "ICICIGI.NS", "ICICIPRULI.NS",
    "MUTHOOTFIN.NS", "AUBANK.NS", "FEDERALBNK.NS", "IDFCFIRSTB.NS", "PNB.NS", "BANKBARODA.NS",
    "CANBK.NS", "UNIONBANK.NS", "IOC.NS", "GAIL.NS", "PETRONET.NS", "IGL.NS", "ATGL.NS",
    "ADANIGREEN.NS", "ADANIPOWER.NS", "TATAPOWER.NS", "NHPC.NS", "PFC.NS", "RECLTD.NS",
    "IRFC.NS", "RVNL.NS", "MAZDOCK.NS", "COCHINSHIP.NS", "BHEL.NS", "SAIL.NS", "NMDC.NS",
    "VEDL.NS", "JINDALSTEL.NS", "NATIONALUM.NS", "HINDZINC.NS", "AMBUJACEM.NS", "ACC.NS",
    "SHREECEM.NS", "DALBHARAT.NS", "RAMCOCEM.NS", "LTIM.NS", "PERSISTENT.NS", "COFORGE.NS",
    "MPHASIS.NS", "KPITTECH.NS", "TATAELXSI.NS", "POLYCAB.NS", "KEI.NS", "DIXON.NS",
    "VOLTAS.NS", "BLUESTARCO.NS", "CROMPTON.NS", "ASTRAL.NS", "SUPREMEIND.NS", "PIIND.NS",
    "SRF.NS", "DEEPAKNTR.NS", "NAVINFLUOR.NS", "TATACHEM.NS", "COROMANDEL.NS",
    "LUPIN.NS", "AUROPHARMA.NS", "TORNTPHARM.NS", "ALKEM.NS", "BIOCON.NS", "MAXHEALTH.NS",
    "FORTIS.NS", "ZYDUSLIFE.NS", "GLENMARK.NS", "LAURUSLABS.NS", "JUBLFOOD.NS", "PAGEIND.NS"
]

def calc_atr(df, p):
    tr = pd.concat([df['High']-df['Low'], (df['High']-df['Close'].shift()).abs(), (df['Low']-df['Close'].shift()).abs()], axis=1).max(axis=1)
    return tr.rolling(p).mean()

def calc_rsi(s, p=14):
    d = s.diff()
    rs = d.clip(lower=0).ewm(com=p-1, min_periods=p).mean() / (-d.clip(upper=0)).ewm(com=p-1, min_periods=p).mean()
    return 100 - (100 / (1 + rs))

def calc_st(df, p=10, m=3):
    hl2 = (df['High'] + df['Low']) / 2
    atr = calc_atr(df, p)
    ub, lb, cl = (hl2 + m * atr).values, (hl2 - m * atr).values, df['Close'].values
    up = np.ones(len(df), dtype=bool)
    for i in range(1, len(df)):
        if cl[i] > ub[i-1]: up[i] = True
        elif cl[i] < lb[i-1]: up[i] = False
        else:
            up[i] = up[i-1]
            if up[i] and lb[i] < lb[i-1]: lb[i] = lb[i-1]
            if not up[i] and ub[i] > ub[i-1]: ub[i] = ub[i-1]
    return up, lb

mode = st.radio("స్కాన్ ఎంచుకోండి:", [
    "💎 1. 4-in-1 లో-ప్రైస్ స్కాన్ (ATR + SuperTrend + BB లో-జోన్ + RSI 45-62)",
    "🔥 2. SuperTrend 1వ/2వ గ్రీన్ క్యాండిల్ మాత్రమే",
    "📊 3. మీ పాత 5 నెలల హై బ్రేక్అవుట్ స్కాన్"
])

if st.button("🚀 స్టాక్స్ స్కాన్ చేయండి", type="primary"):
    bar = st.progress(0)
    data_m = yf.download(STOCKS, period="3y", interval="1mo", group_by='ticker', progress=False, threads=True)
    data_d = yf.download(STOCKS, period="4mo", interval="1d", group_by='ticker', progress=False, threads=True)
    res = []
    for idx, sym in enumerate(STOCKS):
        bar.progress((idx + 1) / len(STOCKS))
        try:
            df_m, df_d = data_m[sym].dropna(), data_d[sym].dropna()
            if len(df_m) < 21 or len(df_d) < 25: continue
            a5, a20 = round(float(calc_atr(df_m, 5).iloc[-1]), 2), round(float(calc_atr(df_m, 20).iloc[-1]), 2)
            if pd.isna(a5) or pd.isna(a20) or a5 >= a20: continue
            cmp = round(float(df_d['Close'].iloc[-1]), 2)
            sma20, std20 = df_d['Close'].rolling(20).mean(), df_d['Close'].rolling(20).std()
            ubb = round(float((sma20 + 2 * std20).iloc[-1]), 2)
            gap = round(((ubb - cmp) / cmp) * 100, 2)
            rsi = round(float(calc_rsi(df_d['Close'], 14).iloc[-1]), 1)
            up, lb = calc_st(df_d, 10, 3)
            g1, g2, sl_st = bool(up[-1] and not up[-2]), bool(up[-1] and up[-2] and not up[-3]), round(float(lb[-1]), 2)
            if mode.startswith("💎") and up[-1] and gap >= 2.5 and (45 <= rsi <= 62):
                tag = "🔥 1వ గ్రీన్" if g1 else ("⚡ 2వ గ్రీన్" if g2 else "✅ లో-ప్రైస్")
                res.append({"స్టాక్": sym[:-3], "ధర": cmp, "RSI": rsi, "BB గ్యాప్": f"+{gap}%", "5M ATR": a5, "20M ATR": a20, "స్థితి": tag, "టార్గెట్ 1": ubb, "టార్గెట్ 2": round(ubb + 0.5*a5, 2), "స్టాప్ లాస్": sl_st})
            elif mode.startswith("🔥") and (g1 or g2):
                res.append({"స్టాక్": sym[:-3], "ధర": cmp, "RSI": rsi, "BB గ్యాప్": f"+{gap}%", "5M ATR": a5, "20M ATR": a20, "స్థితి": "🔥 1వ గ్రీన్" if g1 else "⚡ 2వ గ్రీన్", "టార్గెట్ 1": ubb, "టార్గెట్ 2": round(cmp + a5, 2), "స్టాప్ లాస్": sl_st})
            elif mode.startswith("📊"):
                hi = round(float(df_m['High'].rolling(5).max().shift(1).iloc[-1]), 2)
                if pd.isna(hi) or hi == 0: continue
                dp = round(((cmp - hi) / hi) * 100, 2)
                res.append({"స్టాక్": sym[:-3], "ధర": cmp, "RSI": rsi, "ST": "🟢" if up[-1] else "🔴", "5M ATR": a5, "20M ATR": a20, "లెవెల్": hi, "తేడా (%)": dp, "టార్గెట్ 1": round(hi + a20, 2), "టార్గెట్ 2": round(hi + 1.5*a20, 2), "స్టాప్ లాస్": round(hi - 0.5*a5, 2)})
        except Exception: pass
    df_out = pd.DataFrame(res)
    if not df_out.empty:
        if mode.startswith("📊"): df_out = df_out.sort_values(by="తేడా (%)", ascending=False)
        st.success(f"మొత్తం {len(df_out)} స్టాక్స్ దొరికాయి!")
        st.dataframe(df_out, use_container_width=True, hide_index=True)
        st.download_button("📥 Excel / CSV డౌన్‌లోడ్", df_out.to_csv(index=False).encode('utf-8'), "Ramesh_Screener.csv", "text/csv")
    else:
        st.warning("ప్రస్తుతం ఈ నియమానికి సరిపోయే స్టాక్స్ లేవు.")
