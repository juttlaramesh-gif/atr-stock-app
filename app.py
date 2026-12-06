import streamlit as st
import yfinance as yf
import pandas as pd
import numpy as np

st.set_page_config(page_title="Ramesh Pre-Breakout Screener", page_icon="🎯", layout="wide")
st.title("🎯 NSE Low-Price Pre-Breakout Screener")
st.markdown("**లక్ష్యం:** బ్రేక్అవుట్ అయిపోయినవి కాకుండా, **బ్రేక్అవుట్‌కు 1%–5% ముందు (తక్కువ ధరలో)** సిద్ధంగా ఉన్న స్టాక్స్ పట్టడం.")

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
    "TRENT.NS", "ETERNAL.NS", "DLF.NS", "VBL.NS", "SIEMENS.NS", "ABB.NS", "PIDILITIND.NS",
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

def calculate_atr(df, period):
    tr = pd.concat([
        df['High'] - df['Low'],
        (df['High'] - df['Close'].shift()).abs(),
        (df['Low'] - df['Close'].shift()).abs()
    ], axis=1).max(axis=1)
    return tr.rolling(window=period).mean()

def calc_st(df, p=10, m=3):
    hl2 = (df['High'] + df['Low']) / 2
    atr = calculate_atr(df, p).bfill()
    ub = (hl2 + m * atr).values.copy()
    lb = (hl2 - m * atr).values.copy()
    cl = df['Close'].values
    up = np.ones(len(df), dtype=bool)
    for i in range(1, len(df)):
        if cl[i] > ub[i-1]: up[i] = True
        elif cl[i] < lb[i-1]: up[i] = False
        else:
            up[i] = up[i-1]
            if up[i] and lb[i] < lb[i-1]: lb[i] = lb[i-1]
            if not up[i] and ub[i] > ub[i-1]: ub[i] = ub[i-1]
    return up

if st.button("🎯 తక్కువ ధరలో ఉన్న స్టాక్స్ పట్టండి (Scan Pre-Breakout)", type="primary"):
    with st.spinner("డేటా చెక్ అవుతోంది..."):
        data_m = yf.download(STOCKS, period="3y", interval="1mo", group_by='ticker', progress=False, threads=True, auto_adjust=True)
        data_d = yf.download(STOCKS, period="6mo", interval="1d", group_by='ticker', progress=False, threads=True, auto_adjust=True)
        
    results = []
    for symbol in STOCKS:
        try:
            df = data_m[symbol][['High', 'Low', 'Close']].dropna()
            if len(df) < 21: continue
                
            atr_5 = round(float(calculate_atr(df, 5).iloc[-1]), 2)
            atr_20 = round(float(calculate_atr(df, 20).iloc[-1]), 2)
            breakout_level = round(float(df['High'].rolling(window=5).max().shift(1).iloc[-1]), 2)
            current_price = round(float(df['Close'].iloc[-1]), 2)
            
            if pd.isna(atr_5) or pd.isna(atr_20) or pd.isna(breakout_level) or breakout_level == 0: continue

            diff_pct = round(((current_price - breakout_level) / breakout_level) * 100, 2)

            # కీలక నియమం: 5M ATR < 20M ATR మరియు ధర బ్రేక్అవుట్ కంటే 0% నుండి 6% తక్కువగా ఉండాలి (ఇంకా దాటకూడదు)
            if atr_5 < atr_20 and (-6.0 <= diff_pct <= 0.5):
                dfd = data_d[symbol][['High', 'Low', 'Close']].dropna()
                if len(dfd) < 25: continue
                
                up = calc_st(dfd, 10, 3)
                sma20 = float(dfd['Close'].rolling(20).mean().iloc[-1])
                
                # డైలీ SuperTrend గ్రీన్ ఉండి + ధర 20 SMA పైన ఉంటేనే (అంటే పైకి వెళ్ళడానికి రెడీగా ఉంటేనే)
                if up[-1] and current_price > sma20:
                    days = 0
                    for v in reversed(up):
                        if v: days += 1
                        else: break
                    
                    st_signal = "🔥 1వ గ్రీన్ (బెస్ట్ ఎంట్రీ)" if days == 1 else ("⚡ 2వ గ్రీన్" if days == 2 else f"🟢 గ్రీన్ ({days} రోజులు)")
                    
                    results.append({
                        "స్టాక్": symbol.replace(".NS", ""),
                        "ప్రస్తుత ధర (Buy)": current_price,
                        "బ్రేక్అవుట్ లెవెల్": breakout_level,
                        "బ్రేక్అవుట్‌కు దూరం (%)": diff_pct,
                        "SuperTrend సిగ్నల్": st_signal,
                        "స్టాప్ లాస్": round(current_price - (0.5 * atr_5), 2),
                        "టార్గెట్ 1": round(breakout_level + atr_20, 2),
                        "టార్గెట్ 2": round(breakout_level + (1.5 * atr_20), 2)
                    })
        except Exception:
            pass

    result_df = pd.DataFrame(results)
    if not result_df.empty:
        # బ్రేక్అవుట్‌కు అతి దగ్గరగా ఉన్నవి పైన కనిపిస్తాయి
        result_df = result_df.sort_values(by="బ్రేక్అవుట్‌కు దూరం (%)", ascending=False)
        st.success(f"బ్రేక్అవుట్‌కు సిద్ధంగా ఉన్న {len(result_df)} లో-ప్రైస్ స్టాక్స్ దొరికాయి!")
        st.dataframe(result_df, use_container_width=True, hide_index=True)
    else:
        st.warning("ప్రస్తుతం ఈ నియమాలకు సరిపోయే స్టాక్స్ లేవు.")
