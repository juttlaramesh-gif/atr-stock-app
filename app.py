import streamlit as st
import yfinance as yf
import pandas as pd
import numpy as np

st.set_page_config(page_title="Ramesh Pro ATR & Swing Rally Screener", page_icon="🎯", layout="wide")
st.title("🎯 NSE Precision ATR & 7-10 Day Swing Rally Screener")
st.markdown("**నియమం:** `5M ATR < 20M ATR` + **200 EMA & 20/75 EMA పైన** + **Fresh SuperTrend (1–5 రోజులు)** + **Prev Range Open Breakout (రెడ్ లైన్ పైన)**.")

# ఫిల్టర్ ఆప్షన్ (మీకు కావాలంటే కేవలం 7-10 రోజుల ర్యాలీ స్టాక్స్ మాత్రమే చూడవచ్చు)
only_rally = st.checkbox("🔥 కేవలం 7-10 రోజుల ర్యాలీ స్టార్ట్ అయిన స్టాక్స్ మాత్రమే చూపించు (Above Projected High & 20/75 EMA)", value=False)

STOCKS = [
    "RELIANCE.NS", "TCS.NS", "HDFCBANK.NS", "INFY.NS", "ICICIBANK.NS", "HINDUNILVR.NS",
    "ITC.NS", "SBIN.NS", "BHARTIARTL.NS", "KOTAKBANK.NS", "LT.NS", "AXISBANK.NS",
    "ASIANPAINT.NS", "MARUTI.NS", "TITAN.NS", "SUNPHARMA.NS", "BAJFINANCE.NS",
    "ULTRACEMCO.NS", "WIPRO.NS", "NESTLEIND.NS", "HCLTECH.NS", "M&M.NS", "NTPC.NS",
    "POWERGRID.NS", "TATASTEEL.NS", "JSWSTEEL.NS", "TMPV.NS", "ADANIENT.NS",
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
    "SHREECEM.NS", "DALBHARAT.NS", "RAMCOCEM.NS", "LTIMINDTREE.NS", "PERSISTENT.NS", "COFORGE.NS",
    "MPHASIS.NS", "KPITTECH.NS", "TATAELXSI.NS", "POLYCAB.NS", "KEI.NS", "DIXON.NS",
    "VOLTAS.NS", "BLUESTARCO.NS", "CROMPTON.NS", "ASTRAL.NS", "SUPREMEIND.NS", "PIIND.NS",
    "SRF.NS", "DEEPAKNTR.NS", "NAVINFLUOR.NS", "TATACHEM.NS", "COROMANDEL.NS",
    "LUPIN.NS", "AUROPHARMA.NS", "TORNTPHARM.NS", "ALKEM.NS", "BIOCON.NS", "MAXHEALTH.NS",
    "FORTIS.NS", "ZYDUSLIFE.NS", "GLENMARK.NS", "LAURUSLABS.NS", "JUBLFOOD.NS", "PAGEIND.NS"
]

# Wilder's RMA (అసలు చార్ట్‌లతో 100% కలిసే ATR ఫార్ములా)
def calculate_wilder_atr(df, period):
    tr = pd.concat([
        df['High'] - df['Low'],
        (df['High'] - df['Close'].shift()).abs(),
        (df['Low'] - df['Close'].shift()).abs()
    ], axis=1).max(axis=1)
    return tr.ewm(alpha=1/period, adjust=False).mean()

# ఖచ్చితమైన SuperTrend ఫార్ములా
def calc_st(df, p=10, m=3):
    hl2 = (df['High'] + df['Low']) / 2
    atr = calculate_wilder_atr(df, p)
    ub = (hl2 + m * atr).values.copy()
    lb = (hl2 - m * atr).values.copy()
    cl = df['Close'].values
    up = np.ones(len(df), dtype=bool)
    
    for i in range(1, len(df)):
        if cl[i] > ub[i-1]:
            up[i] = True
        elif cl[i] < lb[i-1]:
            up[i] = False
        else:
            up[i] = up[i-1]
            if up[i] and lb[i] < lb[i-1]:
                lb[i] = lb[i-1]
            if not up[i] and ub[i] > ub[i-1]:
                ub[i] = ub[i-1]
    return up, lb

if st.button("🚀 స్కాన్ చేయండి (Scan Exact Setup)", type="primary"):
    with st.spinner("డేటా లెక్కిస్తోంది... దయచేసి వేచి ఉండండి"):
        data_m = yf.download(STOCKS, period="3y", interval="1mo", group_by='ticker', progress=False, threads=True, auto_adjust=True)
        data_d = yf.download(STOCKS, period="1y", interval="1d", group_by='ticker', progress=False, threads=True, auto_adjust=True)
        
    results = []
    for symbol in STOCKS:
        try:
            if symbol not in data_m or symbol not in data_d:
                continue
                
            dfm = data_m[symbol][['High', 'Low', 'Close']].dropna()
            if len(dfm) < 22:
                continue
            
            # పూర్తయిన చివరి నెల (-2) ఆధారంగా ATR లెక్కింపు
            atr_5 = round(float(calculate_wilder_atr(dfm, 5).iloc[-2]), 2)
            atr_20 = round(float(calculate_wilder_atr(dfm, 20).iloc[-2]), 2)
            breakout_level = round(float(dfm['High'].iloc[-6:-1].max()), 2)
            
            dfd = data_d[symbol][['Open', 'High', 'Low', 'Close', 'Volume']].dropna()
            if len(dfd) < 200:
                continue
                
            current_price = round(float(dfd['Close'].iloc[-1]), 2)
            today_open = round(float(dfd['Open'].iloc[-1]), 2)
            prev_high = float(dfd['High'].iloc[-2])
            prev_low = float(dfd['Low'].iloc[-2])
            
            # --- కొత్త లాజిక్ 1: Prev Range at Open (రెడ్/ఎల్లో/గ్రీన్ లైన్స్) ---
            half_range = (prev_high - prev_low) / 2.0
            proj_high = round(today_open + half_range, 2)  # రెడ్ లైన్ (Resistance/Breakout)
            proj_low = round(today_open - half_range, 2)   # గ్రీన్ లైన్ (Support)
            
            # --- కొత్త లాజిక్ 2: 20 EMA, 75 EMA & 200 EMA ---
            ema_20 = float(dfd['Close'].ewm(span=20, adjust=False).mean().iloc[-1])
            ema_75 = float(dfd['Close'].ewm(span=75, adjust=False).mean().iloc[-1])
            ema_200 = float(dfd['Close'].ewm(span=200, adjust=False).mean().iloc[-1])
            
            # --- కొత్త లాజిక్ 3: నెల 1వ రోజు & 10వ రోజు జోన్ చెక్ ---
            curr_month = dfd.index[-1].to_period('M')
            month_df = dfd[dfd.index.to_period('M') == curr_month]
            day1_high = float(month_df['High'].iloc[0])
            above_day1 = current_price > day1_high
            
            above_day10 = False
            if len(month_df) >= 10:
                day10_high = float(month_df['High'].iloc[9])
                above_day10 = current_price > day10_high
            
            if pd.isna(atr_5) or pd.isna(atr_20) or breakout_level == 0:
                continue

            diff_pct = round(((current_price - breakout_level) / breakout_level) * 100, 2)

            # 1. 5M ATR < 20M ATR
            # 2. ధర 200 EMA పైన
            # 3. బ్రేక్అవుట్ కంటే 10% కింద నుండి 1% పైన లోపు
            if atr_5 < atr_20 and current_price > ema_200 and (-10.0 <= diff_pct <= 1.0):
                up, lb = calc_st(dfd, 10, 3)
                
                if up[-1]:
                    days = 0
                    for v in reversed(up):
                        if v: days += 1
                        else: break
                    
                    if days <= 5:
                        # 7-10 రోజుల ర్యాలీ కండిషన్ (Projected High పైన + 20 EMA & 75 EMA పైన)
                        is_rally_ready = (current_price > proj_high) and (current_price > ema_20) and (ema_20 > ema_75)
                        
                        if only_rally and not is_rally_ready:
                            continue
                            
                        vol_today = float(dfd['Volume'].iloc[-1])
                        vol_avg20 = float(dfd['Volume'].rolling(20).mean().iloc[-1])
                        vol_status = "📈 హై వాల్యూమ్" if vol_today > vol_avg20 else "📊 నార్మల్ వాల్యూమ్"
                        
                        st_signal = "🔥 1వ గ్రీన్ (ఈరోజే)" if days == 1 else ("⚡ 2వ గ్రీన్" if days == 2 else f"🟢 {days}వ రోజు గ్రీన్")
                        st_sl = round(float(lb[-1]), 2)
                        
                        # జోన్ మరియు ర్యాలీ స్టేటస్
                        zone_txt = []
                        if is_rally_ready: zone_txt.append("🚀 7-10D ర్యాలీ")
                        if above_day1: zone_txt.append("1st Day పైన")
                        if above_day10: zone_txt.append("10th Day పైన")
                        rally_status = " | ".join(zone_txt) if zone_txt else "⏳ రేంజ్ లోపల"
                        
                        results.append({
                            "స్టాక్": symbol.replace(".NS", ""),
                            "ప్రస్తుత ధర": current_price,
                            "రెడ్ లైన్ (Proj High)": proj_high,
                            "గ్రీన్ లైన్ (Support)": proj_low,
                            "ర్యాలీ & జోన్ స్టేటస్": rally_status,
                            "5M బ్రేక్అవుట్": breakout_level,
                            "తేడా (%)": diff_pct,
                            "SuperTrend": st_signal,
                            "వాల్యూమ్": vol_status,
                            "స్టాప్ లాస్ (ST)": st_sl,
                            "టార్గెట్ 1": round(breakout_level + atr_20, 2),
                            "టార్గెట్ 2": round(breakout_level + (1.5 * atr_20), 2)
                        })
        except Exception:
            pass

    result_df = pd.DataFrame(results)
    if not result_df.empty:
        result_df = result_df.sort_values(by="తేడా (%)", ascending=False)
        st.success(f"ఖచ్చితమైన టెక్నికల్ నియమాలకు సరిపోయే {len(result_df)} స్టాక్స్ దొరికాయి!")
        st.dataframe(result_df, width="stretch", hide_index=True)
        st.download_button(
            "📥 Excel డౌన్‌లోడ్ చేయండి",
            data=result_df.to_csv(index=False).encode('utf-8-sig'),
            file_name="NSE_Precision_Rally_Screener.csv",
            mime="text/csv"
        )
    else:
        st.warning("ప్రస్తుతం ఈ నియమాలకు సరిపోయే ఫ్రెష్ గ్రీన్ స్టాక్స్ లేవు.")
