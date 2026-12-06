import streamlit as st
import yfinance as yf
import pandas as pd
import numpy as np
import urllib.request
import io

st.set_page_config(page_title="Ramesh 10th Candle Bullish/Bearish & 2Y History", page_icon="🎯", layout="wide")
st.title("🎯 NSE 10th Candle (Bullish/Bearish) + 2-Year History Analyzer")
st.markdown("**అసలు సూత్రం:** **గత నెల 10th క్యాండిల్ పైన = బుల్లిష్ (Bullish)** | **కింద = బేరిష్ (Bearish)**. గత నెల 10th పైన ఉండి, ఈ నెల 10th క్యాండిల్ పైన బ్రేక్అవుట్ ఇచ్చే స్టాక్స్.")

tab1, tab2 = st.tabs(["🚀 1. లైవ్ 10th క్యాండిల్ స్కానర్ (Nifty 500)", "📊 2. గత 2 సంవత్సరాల చరిత్ర (Backtest History)"])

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

# --- TAB 1: LIVE SCANNER ---
with tab1:
    c1, c2 = st.columns(2)
    with c1:
        scan_500 = st.checkbox("🌐 మొత్తం Nifty 500 స్టాక్స్ స్కాన్ చేయి", value=True)
    with c2:
        only_green = st.checkbox("🟢 ఈరోజు గ్రీన్ క్యాండిల్ మాత్రమే (No Red Candle)", value=True)

    if st.button("🚀 10th క్యాండిల్ బుల్లిష్ స్టాక్స్ స్కాన్ చేయండి", type="primary"):
        stock_list = get_nifty500_symbols() if scan_500 else BACKUP_STOCKS
        with st.spinner(f"మొత్తం {len(stock_list)} స్టాక్స్‌లో గత & ప్రస్తుత 10th క్యాండిల్స్ పరిశీలిస్తోంది..."):
            data_m = yf.download(stock_list, period="3y", interval="1mo", group_by='ticker', progress=False, threads=True, auto_adjust=True)
            data_d = yf.download(stock_list, period="6mo", interval="1d", group_by='ticker', progress=False, threads=True, auto_adjust=True)
            
        results = []
        for symbol in stock_list:
            try:
                if symbol not in data_m or symbol not in data_d:
                    continue
                    
                dfm = data_m[symbol][['High', 'Low', 'Close']].dropna()
                dfd = data_d[symbol][['Open', 'High', 'Low', 'Close', 'Volume']].dropna()
                if len(dfm) < 22 or len(dfd) < 40:
                    continue

                tr_m = pd.concat([
                    dfm['High'] - dfm['Low'],
                    (dfm['High'] - dfm['Close'].shift()).abs(),
                    (dfm['Low'] - dfm['Close'].shift()).abs()
                ], axis=1).max(axis=1)
                
                d_a5 = float(tr_m.iloc[-6:-1].mean())
                d_a20 = float(tr_m.iloc[-21:-1].mean())
                prev_m_close = float(dfm['Close'].iloc[-2])

                current_price = round(float(dfd['Close'].iloc[-1]), 2)
                today_open = round(float(dfd['Open'].iloc[-1]), 2)
                prev_close = round(float(dfd['Close'].iloc[-2]), 2)
                prev_high = float(dfd['High'].iloc[-2])
                prev_low = float(dfd['Low'].iloc[-2])

                if only_green and not (current_price > today_open and current_price > prev_close):
                    continue

                # Prev Range at Open Lines
                half_range = (prev_high - prev_low) / 2.0
                proj_high = round(today_open + half_range, 2)
                proj_low = round(today_open - half_range, 2)

                dfd_periods = dfd.index.to_period('M')
                unique_months = dfd_periods.unique()
                if len(unique_months) < 2:
                    continue

                curr_m_df = dfd[dfd_periods == unique_months[-1]]
                prev_m_df = dfd[dfd_periods == unique_months[-2]]

                if len(prev_m_df) < 10:
                    continue
                prev_10th_high = round(float(prev_m_df['High'].iloc[9]), 2)
                prev_10th_low = round(float(prev_m_df['Low'].iloc[9]), 2)

                # సూత్రం 1: గత నెల 10th క్యాండిల్ పైన ఉండాలి (BULLISH)
                if current_price <= prev_10th_high:
                    continue

                curr_day_num = len(curr_m_df)
                
                # సూత్రం 2: ఈ నెల 10th క్యాండిల్ స్థితి
                if curr_day_num >= 10:
                    curr_10th_high = round(float(curr_m_df['High'].iloc[9]), 2)
                    curr_10th_low = round(float(curr_m_df['Low'].iloc[9]), 2)
                    
                    if current_price <= curr_10th_high:
                        continue
                        
                    break_pct = round(((current_price - curr_10th_high) / curr_10th_high) * 100, 2)
                    if break_pct > 10.0:
                        continue
                        
                    m_high_10 = float(curr_m_df['High'].iloc[:10].max())
                    m_low_10 = float(curr_m_df['Low'].iloc[:10].min())
                    monthly_tr = max(m_high_10, prev_m_close) - min(m_low_10, prev_m_close)
                    exp_r = d_a20 if d_a5 < (d_a20 * 0.75) else max(d_a5, d_a20 * 0.9)
                    rem_move = max(exp_r - monthly_tr, exp_r * 0.35)
                    
                    tgt_10_up = round(curr_10th_high + rem_move, 2)
                    sl_level = curr_10th_low
                    curr_10_txt = f"🔥 ఈ నెల 10th ({curr_10th_high}) పైన బ్రేక్! (+{break_pct}%)"
                else:
                    # 10వ రోజు ఇంకా రాకపోతే: గత నెల 10th పైన + ఈ నెల 1st Day హై పైన
                    day1_high = round(float(curr_m_df['High'].iloc[0]), 2)
                    if current_price <= day1_high:
                        continue
                        
                    break_pct = round(((current_price - prev_10th_high) / prev_10th_high) * 100, 2)
                    if break_pct > 10.0:
                        continue
                        
                    m_high_now = float(curr_m_df['High'].max())
                    m_low_now = float(curr_m_df['Low'].min())
                    monthly_tr = max(m_high_now, prev_m_close) - min(m_low_now, prev_m_close)
                    exp_r = d_a20 if d_a5 < (d_a20 * 0.75) else max(d_a5, d_a20 * 0.9)
                    rem_move = max(exp_r - monthly_tr, exp_r * 0.35)
                    
                    tgt_10_up = round(current_price + rem_move, 2)
                    sl_level = prev_10th_low
                    curr_10_txt = f"⏳ Day {curr_day_num} (10th ఇంకా రాలేదు | 1st Day {day1_high} పైన)"

                results.append({
                    "స్టాక్": symbol.replace(".NS", ""),
                    "ప్రస్తుత ధర": current_price,
                    "గత నెల 10th High (Bullish)": f"✅ {prev_10th_high}",
                    "ఈ నెల 10th క్యాండిల్ స్థితి": curr_10_txt,
                    "రెడ్ లైన్ (Proj High)": proj_high,
                    "గ్రీన్ లైన్ (Support)": proj_low,
                    "స్టాప్ లాస్ (10th Low)": sl_level,
                    "10th ATR టార్గెట్": tgt_10_up
                })
            except Exception:
                pass

        result_df = pd.DataFrame(results)
        if not result_df.empty:
            st.success(f"గత నెల 10th క్యాండిల్ పైన బుల్లిష్‌గా ఉన్న {len(result_df)} స్టాక్స్ దొరికాయి!")
            st.dataframe(result_df, width="stretch", hide_index=True)
        else:
            st.warning("ప్రస్తుతం ఈ నియమాలకు సరిపోయే స్టాక్స్ లేవు.")

# --- TAB 2: 2-YEAR HISTORICAL BACKTEST ---
with tab2:
    st.subheader("📊 గత 2 సంవత్సరాల (24 నెలల) 10th క్యాండిల్ చరిత్ర పరిశీలన")
