import streamlit as st
import yfinance as yf
import pandas as pd
import numpy as np
import urllib.request
import io

st.set_page_config(page_title="Ramesh 10th Candle LOW-PRICE Catcher", page_icon="🎯", layout="wide")
st.title("🎯 NSE 10th Candle LOW-PRICE Bounce Screener (రోజు కనిపించదు - కేవలం లో ఎంట్రీ రోజు మాత్రమే!)")
st.markdown("**అసలు సూత్రం:** స్టాక్ **10th క్యాండిల్ జోన్ / లో ప్రైస్ దగ్గర** సపోర్ట్ తీసుకుని, నిన్నటి రెడ్/సైడ్‌వేస్ క్యాండిల్ తర్వాత **సరిగ్గా ఈరోజే నిన్నటి హై పైన గ్రీన్ క్యాండిల్‌తో పైకి తిరిగినవి మాత్రమే**.")

scan_500 = st.checkbox("🌐 మొత్తం Nifty 500 స్టాక్స్ స్కాన్ చేయి (500 Stocks)", value=True)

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

if st.button("🎯 లో-ప్రైస్ (Low Entry) 10th క్యాండిల్ స్టాక్స్ పట్టండి", type="primary"):
    stock_list = get_nifty500_symbols() if scan_500 else BACKUP_STOCKS
    with st.spinner(f"మొత్తం {len(stock_list)} స్టాక్స్‌లో లో-ప్రైస్ బౌన్స్ స్టాక్స్ వెతుకుతోంది..."):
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
            today_low = round(float(dfd['Low'].iloc[-1]), 2)
            
            prev_open = float(dfd['Open'].iloc[-2])
            prev_close = float(dfd['Close'].iloc[-2])
            prev_high = float(dfd['High'].iloc[-2])
            prev_low = float(dfd['Low'].iloc[-2])

            # 1. సరిగ్గా ఈరోజే పైకి తిరిగి ఉండాలి (నిన్న రెడ్ క్యాండిల్ లేదా సైడ్‌వేస్ ఉండి, ఈరోజు నిన్నటి హై పైన గ్రీన్ క్లోజ్!)
            # దీనివల్ల ఆ స్టాక్ రోజూ కనిపించదు - కేవలం తిరిగే ఒక్క రోజు మాత్రమే కనిపిస్తుంది!
            yesterday_was_dip = (prev_close <= prev_open) or (prev_close < float(dfd['Close'].iloc[-3]))
            today_fresh_turn = (current_price > today_open) and (current_price > prev_high)
            
            if not (yesterday_was_dip and today_fresh_turn):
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

            # ఏ 10th క్యాండిల్ రిఫరెన్స్ తీసుకోవాలి? (10వ రోజు దాటితే ఈ నెలది, లేదంటే గత నెలది)
            if len(curr_m_df) >= 10:
                ref_10th_high = round(float(curr_m_df['High'].iloc[9]), 2)
                ref_10th_low = round(float(curr_m_df['Low'].iloc[9]), 2)
                ref_label = "ఈ నెల 10th"
            else:
                ref_10th_high = round(float(prev_m_df['High'].iloc[9]), 2)
                ref_10th_low = round(float(prev_m_df['Low'].iloc[9]), 2)
                ref_label = "గత నెల 10th"

            # 2. లో ప్రైస్ (LOW PRICE) కండిషన్:
            # స్టాక్ ధర 10th Low కిందకు పడిపోకుండా (సపోర్ట్ తీసుకుని), 10th High కంటే కేవలం 0% నుండి 3% లోపు (అతి తక్కువ ధరలో!) ఉండాలి!
            if current_price < ref_10th_low:
                continue
                
            dist_from_10th_high = round(((current_price - ref_10th_high) / ref_10th_high) * 100, 2)
            
            # 10th High కంటే 3% కంటే ఎక్కువ పెరిగిపోయినవి రావు! కేవలం లో ప్రైస్ దగ్గర ఉన్నవి మాత్రమే!
            if not (-2.0 <= dist_from_10th_high <= 3.0):
                continue

            # 10th ATR టార్గెట్
            m_high_now = float(curr_m_df['High'].max())
            m_low_now = float(curr_m_df['Low'].min())
            monthly_tr = max(m_high_now, prev_m_close) - min(m_low_now, prev_m_close)
            exp_r = d_a20 if d_a5 < (d_a20 * 0.75) else max(d_a5, d_a20 * 0.9)
            rem_move = max(exp_r - monthly_tr, exp_r * 0.35)
            tgt_10_up = round(current_price + rem_move, 2)

            results.append({
                "స్టాక్": symbol.replace(".NS", ""),
                "ప్రస్తుత లో-ఎంట్రీ ధర": current_price,
                f"{ref_label} Low (సపోర్ట్)": ref_10th_low,
                f"{ref_label} High": ref_10th_high,
                "10th High నుండి తేడా (%)": f"{dist_from_10th_high}% (లో ప్రైస్!)",
                "రెడ్ లైన్ (Proj High)": proj_high,
                "గ్రీన్ లైన్ (Support)": proj_low,
                "స్టాప్ లాస్ (10th Low)": ref_10th_low,
                "10th ATR టార్గెట్": tgt_10_up
            })
        except Exception:
            pass

    result_df = pd.DataFrame(results)
    if not result_df.empty:
        st.success(f"10th క్యాండిల్ లో-ప్రైస్ దగ్గర సపోర్ట్ తీసుకుని, ఈరోజే పైకి తిరిగిన {len(result_df)} పర్ఫెక్ట్ స్టాక్స్ దొరికాయి!")
        st.dataframe(result_df, width="stretch", hide_index=True)
    else:
        st.warning("ఈరోజు 10th క్యాండిల్ లో-ప్రైస్ వద్ద కొత్తగా పైకి తిరిగిన స్టాక్స్ లేవు (ఆల్రెడీ పెరిగినవి రావు).")
