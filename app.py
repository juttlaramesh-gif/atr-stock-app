import streamlit as st
import yfinance as yf
import pandas as pd
import numpy as np

st.set_page_config(page_title="Ramesh ATR Screener", page_icon="📈", layout="wide")
st.title("📈 NSE Mainboard ATR, SuperTrend & Bollinger Screener")
st.markdown("**నియమం:** `5M ATR < 20M ATR` మరియు `5 నెలల గరిష్ట స్థాయి` + **SuperTrend గ్రీన్ & Bollinger Band స్థితి**.")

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

def calculate_atr(df, period):
    tr = pd.concat([df['High']-df['Low'], (df['High']-df['Close'].shift()).abs(), (df['Low']-df['Close'].shift()).abs()], axis=1).max(axis=1)
    return tr.rolling(window=period).mean()

def calc_st(df, p=10, m=3):
    hl2 = (df['High'] + df['Low']) / 2
    atr = calculate_atr(df, p).fillna(0)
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
    data_m = yf.download(STOCKS, period="3y", interval="1mo", group_by='ticker', progress=False, threads=True)
    data_d = yf.download(STOCKS, period="2mo", interval="1d", group_by='ticker', progress=False, threads=True)
    results = []
    for idx, symbol in enumerate(STOCKS):
        bar.progress((idx + 1) / len(STOCKS))
        try:
            df = data_m[symbol].dropna()
            if len(df) < 21: continue
            atr_5 = round(float(calculate_atr(df, 5).iloc[-1]), 2)
            atr_20 = round(float(calculate_atr(df, 20).iloc[-1]), 2)
            breakout_level = round(float(df['High'].rolling(window=5).max().shift(1).iloc[-1]), 2)
            current_price = round(float(df['Close'].iloc[-1]), 2)
            if pd.isna(atr_5) or pd.isna(atr_20) or pd.isna(breakout_level) or breakout_level == 0: continue

            if atr_5 < atr_20:
                st_txt, bb_txt = "—", "—"
                try:
                    dfd = data_d[symbol].dropna()
                    if len(dfd) >= 21:
                        up, _ = calc_st(dfd, 10, 3)
                        sma20 = dfd['Close'].rolling(20).mean().iloc[-1]
                        std20 = dfd['Close'].rolling(20).std().iloc[-1]
                        upper_bb = sma20 + (2 * std20)
                        if up[-1]:
                            days = 0
                            for v in reversed(up):
                                if v: days += 1
                                else: break
                            st_txt = "🔥 1వ గ్రీన్ (ఈరోజే)" if days == 1 else ("⚡ 2వ గ్రీన్" if days == 2 else f"🟢 గ్రీన్ ({days} రోజులు)")
                            bb_txt = "✅ BB లోపల (తీసుకునే ఛాన్స్)" if current_price < upper_bb else "⚠️ BB పైకి వెళ్ళింది"
                        else:
                            st_txt = "🔴 రెడ్"
                            bb_txt = "❌ రెడ్ జోన్"
                except Exception:
                    pass
                diff_pct = round(((current_price - breakout_level) / breakout_level) * 100, 2)
                status = "బ్రేక్అవుట్ అయింది! 🚀" if current_price > breakout_level else f"లెవెల్ దగ్గర ({diff_pct}%) 🔥"
                results.append({
                    "స్టాక్": symbol.replace(".NS", ""), "ప్రస్తుత ధర": current_price,
                    "SuperTrend": st_txt, "Bollinger స్థితి": bb_txt,
                    "5M ATR": atr_5, "20M ATR": atr_20, "బ్రేక్అవుట్ లెవెల్": breakout_level, "తేడా (%)": diff_pct,
                    "స్థితి (Status)": status, "టార్గెట్ 1": round(breakout_level + atr_20, 2),
                    "టార్గెట్ 2": round(breakout_level + (1.5 * atr_20), 2), "స్టాప్ లాస్": round(breakout_level - (0.5 * atr_5), 2)
                })
        except Exception:
            pass
    result_df = pd.DataFrame(results)
    if not result_df.empty:
        result_df = result_df.sort_values(by="తేడా (%)", ascending=False)
        st.success(f"మొత్తం {len(result_df)} స్టాక్స్ దొరికాయి!")
        st.dataframe(result_df, use_container_width=True, hide_index=True)
        st.download_button("📥 Excel / CSV డౌన్‌లోడ్ చేయండి", data=result_df.to_csv(index=False).encode('utf-8'), file_name="NSE_ATR_Breakouts.csv", mime="text/csv")
    else:
        st.warning("ప్రస్తుతం ఈ నియమానికి సరిపోయే స్టాక్స్ లేవు.")
