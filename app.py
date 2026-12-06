import streamlit as st
import yfinance as yf
import pandas as pd
import numpy as np
import urllib.request
import io

st.set_page_config(page_title="Ramesh Pro Nifty 500 Bottom-to-Rally Screener", page_icon="🚀", layout="wide")
st.title("🚀 NSE Nifty 500 Bottom-to-Rally Precision Screener (7-10 Days)")
st.markdown("**నియమం:** `5M ATR < 20M ATR` + **200 EMA & 20 EMA పైన** + **ఇప్పుడే గ్రీన్ లోకి మారిన SuperTrend (1–3 రోజులు)** + **బలమైన గ్రీన్ క్యాండిల్ (No Red Candles)**.")

col1, col2 = st.columns(2)
with col1:
    scan_500 = st.checkbox("🌐 మొత్తం Nifty 500 స్టాక్స్ స్కాన్ చేయి (500 Stocks)", value=True)
with col2:
    strict_rally = st.checkbox("🔥 కేవలం రెడ్ లైన్ (Projected High) పైన బ్రేక్అవుట్ ఇచ్చినవి మాత్రమే", value=False)

BACKUP_STOCKS = [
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

@st.cache_data(ttl=86400)
def get_nifty500_symbols():
    try:
        url = "https://nseindia.com"
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=10) as response:
            csv_text = response.read().decode('utf-8')
            df = pd.read_csv(io.StringIO(csv_text))
            syms = [f"{s.strip()}.NS" for s in df['Symbol'].dropna() if s.strip() != "DUMMYHDLVR"]
            if len(syms) > 400:
                return syms
    except Exception:
        pass
    return BACKUP_STOCKS

def calculate_wilder_atr(df, period):
    tr = pd.concat([
        df['High'] - df['Low'],
        (df['High'] - df['Close'].shift()).abs(),
        (df['Low'] - df['Close'].shift()).abs()
    ], axis=1).max(axis=1)
    return tr.ewm(alpha=1/period, adjust=False).mean()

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

if st.button("🚀 బాటమ్ ర్యాలీ స్టాక్స్ స్కాన్ చేయండి (Scan Nifty 500)", type="primary"):
    stock_list = get_nifty500_symbols() if scan_500 else BACKUP_STOCKS
    with st.spinner(f"మొత్తం {len(stock_list)} స్టాక్స్‌ను పరిశీలిస్తోంది... దయచేసి 15 సెకన్లు వేచి ఉండండి"):
        data_m = yf.download(stock_list, period="3y", interval="1mo", group_by='ticker', progress=False, threads=True, auto_adjust=True)
        data_d = yf.download(stock_list, period="1y", interval="1d", group_by='ticker', progress=False, threads=True, auto_adjust=True)
        
    results = []
    for symbol in stock_list:
        try:
            if symbol not in data_m or symbol not in data_d:
                continue
                
            dfm = data_m[symbol][['High', 'Low', 'Close']].dropna()
            if len(dfm) < 22:
                continue
            
            atr_5 = round(float(calculate_wilder_atr(dfm, 5).iloc[-2]), 2)
            atr_20 = round(float(calculate_wilder_atr(dfm, 20).iloc[-2]), 2)
            breakout_level = round(float(dfm['High'].iloc[-6:-1].max()), 2)
            
            dfd = data_d[symbol][['Open', 'High', 'Low', 'Close', 'Volume']].dropna()
            if len(dfd) < 200:
                continue
                
            current_price = round(float(dfd['Close'].iloc[-1]), 2)
            today_open = round(float(dfd['Open'].iloc[-1]), 2)
            prev_close = round(float(dfd['Close'].iloc[-2]), 2)
            prev_high = float(dfd['High'].iloc[-2])
            prev_low = float(dfd['Low'].iloc[-2])
            
            # --- Prev Range at Open (రెడ్/ఎల్లో/గ్రీన్ లైన్స్) ---
            half_range = (prev_high - prev_low) / 2.0
            proj_high = round(today_open + half_range, 2)  # రెడ్ లైన్
            proj_low = round(today_open - half_range, 2)   # గ్రీన్ లైన్
            
            # --- EMAs ---
            ema_20 = float(dfd['Close'].ewm(span=20, adjust=False).mean().iloc[-1])
            ema_200 = float(dfd['Close'].ewm(span=200, adjust=False).mean().iloc[-1])
            
            if pd.isna(atr_5) or pd.isna(atr_20) or breakout_level == 0:
                continue

            diff_pct = round(((current_price - breakout_level) / breakout_level) * 100, 2)
            dist_from_20ema = ((current_price - ema_20) / ema_20) * 100

            # గ్రీన్ క్యాండిల్ కండిషన్
            is_green_candle = (current_price > today_open) and (current_price > prev_close)
            
            if atr_5 < atr_20 and current_price > ema_200 and current_price > ema_20 and (dist_from_20ema <= 5.0) and is_green_candle and (-10.0 <= diff_pct <= 2.5):
                up, lb = calc_st(dfd, 10, 3)
                
                if up[-1]:
                    days = 0
                    for v in reversed(up):
                        if v: days += 1
                        else: break
                    
                    # బాటమ్ నుండి 1 నుండి 3 రోజుల లోపు గ్రీన్ అయినవి మాత్రమే
                    if days <= 3:
                        is_proj_break = current_price > proj_high
                        if strict_rally and not is_proj_break:
                            continue
                            
                        vol_today = float(dfd['Volume'].iloc[-1])
                        vol_avg20 = float(dfd['Volume'].rolling(20).mean().iloc[-1])
                        vol_status = "📈 హై వాల్యూమ్" if vol_today > vol_avg20 else "📊 నార్మల్ వాల్యూమ్"
                        
                        st_signal = "🔥 1వ రోజు గ్రీన్ (బాటమ్)" if days == 1 else f"⚡ {days}వ రోజు గ్రీన్ (ఫ్రెష్)"
                        st_sl = round(float(lb[-1]), 2)
                        rally_status = "🚀 రెడ్ లైన్ బ్రేక్ (Strong)" if is_proj_break else "🟢 గ్రీన్ క్యాండిల్ బౌన్స్"
                        
                        results.append({
                            "స్టాక్": symbol.replace(".NS", ""),
                            "ప్రస్తుత ధర": current_price,
                            "రెడ్ లైన్ (Proj High)": proj_high,
                            "గ్రీన్ లైన్ (Support)": proj_low,
                            "ర్యాలీ స్టేటస్": rally_status,
                            "20 EMA": round(ema_20, 2),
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
        st.success(f"మొత్తం {len(stock_list)} స్టాక్స్‌లో, బాటమ్ నుండి 7-10 రోజుల ర్యాలీకి సిద్ధంగా ఉన్న {len(result_df)} ఫ్రెష్ స్టాక్స్ దొరికాయి!")
        st.dataframe(result_df, width="stretch", hide_index=True)
        st.download_button(
            "📥 Excel డౌన్‌లోడ్ చేయండి",
            data=result_df.to_csv(index=False).encode('utf-8-sig'),
            file_name="NSE_Nifty500_Bottom_Rally.csv",
            mime="text/csv"
        )
    else:
        st.warning("ఈరోజు నియమాలకు సరిపోయే ఫ్రెష్ బాటమ్ ర్యాలీ స్టాక్స్ లేవు.")
