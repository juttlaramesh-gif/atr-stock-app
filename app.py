import streamlit as st
import yfinance as yf
import pandas as pd
import numpy as np

st.set_page_config(page_title="Ramesh ATR Screener", page_icon="📈", layout="wide")
st.title("📈 Ramesh NSE ATR & SuperTrend Breakout Screener")
st.markdown("**నియమం:** `5M ATR < 20M ATR` + `5 నెలల హై లిస్టు` + **SuperTrend గ్రీన్ జోన్ వివరాలు**.")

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

def calc_st(df, p=10, m=3):
    hl2 = (df['High'] + df['Low']) / 2
    atr = calc_atr(df, p).fillna(0)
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

if st.button("🚀 స్టాక్స్ స్కాన్ చేయండి (Scan NSE Stocks)", type="primary"):
    bar = st.progress(0)
    st.info("లైవ్ మార్కెట్ డేటా వస్తోంది (25 సెకన్లు వేచి ఉండండి)...")
    data = yf.download(STOCKS, period="2y", interval="1d", group_by='ticker', progress=False, threads=True)
    res = []
    for idx, sym in enumerate(STOCKS):
        bar.progress((idx + 1) / len(STOCKS))
        try:
            df_d = data[sym].copy()
            if isinstance(df_d.columns, pd.MultiIndex):
                df_d.columns = df_d.columns.get_level_values(-1)
            df_d = df_d[['Open', 'High', 'Low', 'Close']].dropna()
            if len(df_d) < 300: continue
            df_d.index = pd.to_datetime(df_d.index)
            df_m = df_d.groupby(df_d.index.to_period('M')).agg({'Open': 'first', 'High': 'max', 'Low': 'min', 'Close': 'last'}).dropna()
            if len(df_m) < 21: continue
            a5 = round(float(calc_atr(df_m, 5).iloc[-1]), 2)
            a20 = round(float(calc_atr(df_m, 20).iloc[-1]), 2)
            hi = round(float(df_m['High'].rolling(5).max().shift(1).iloc[-1]), 2)
            cmp = round(float(df_d['Close'].iloc[-1]), 2)
            if pd.isna(a5) or pd.isna(a20) or pd.isna(hi) or hi == 0 or a5 >= a20: continue
            up, lb = calc_st(df_d, 10, 3)
            sl_st = round(float(lb[-1]), 2)
            if up[-1]:
                days = 0
                for v in reversed(up):
                    if v: days += 1
                    else: break
                st_txt = "🔥 1వ క్యాండిల్ (ఈరోజే గ్రీన్!)" if days == 1 else ("⚡ 2వ క్యాండిల్ (నిన్న గ్రీన్!)" if days == 2 else f"🟢 గ్రీన్ ({days} రోజులు)")
            else:
                st_txt = "🔴 రెడ్ జోన్"
            dp = round(((cmp - hi) / hi) * 100, 2)
            status = "బ్రేక్అవుట్ అయింది! 🚀" if cmp > hi else f"లెవెల్ దగ్గర ({dp}%) 🔥"
            res.append({
                "స్టాక్": sym[:-3], "ప్రస్తుత ధర": cmp, "SuperTrend స్థితి": st_txt, "ST సపోర్ట్": sl_st,
                "5M ATR": a5, "20M ATR": a20, "బ్రేక్అవుట్ లెవెల్": hi, "తేడా (%)": dp,
                "స్థితి (Status)": status, "టార్గెట్ 1": round(hi + a20, 2),
                "టార్గెట్ 2": round(hi + 1.5*a20, 2), "స్టాప్ లాస్": round(hi - 0.5*a5, 2)
            })
        except Exception:
            pass
    df_out = pd.DataFrame(res)
    if not df_out.empty:
        df_out = df_out.sort_values(by="తేడా (%)", ascending=False)
        st.success(f"మొత్తం {len(df_out)} స్టాక్స్ దొరికాయి!")
        st.dataframe(df_out, use_container_width=True, hide_index=True)
        st.download_button("📥 Excel / CSV డౌన్‌లోడ్", df_out.to_csv(index=False).encode('utf-8'), "NSE_ATR_SuperTrend.csv", "text/csv")
    else:
        st.warning("ప్రస్తుతం ఈ నియమానికి సరిపోయే స్టాక్స్ లేవు.")
