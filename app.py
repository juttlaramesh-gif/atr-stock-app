import streamlit as st
import yfinance as yf
import pandas as pd
import numpy as np

st.set_page_config(page_title="Ramesh ATR Screener", page_icon="📈", layout="wide")

st.title("📈 Ramesh NSE All-in-One ATR, SuperTrend, BB & RSI Screener")
st.markdown("**4-కండిషన్ల లాజిక్:** `5M ATR < 20M ATR` + `SuperTrend (10,3) గ్రీన్` + `Bollinger Band లో-ప్రైస్ జోన్` + `RSI (14) బలం`")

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
    high_low = df['High'] - df['Low']
    high_close = np.abs(df['High'] - df['Close'].shift())
    low_close = np.abs(df['Low'] - df['Close'].shift())
    ranges = pd.concat([high_low, high_close, low_close], axis=1)
    true_range = np.max(ranges, axis=1)
    return true_range.rolling(window=period).mean()

def calculate_rsi(series, period=14):
    delta = series.diff()
    gain = delta.clip(lower=0)
    loss = -1 * delta.clip(upper=0)
    avg_gain = gain.ewm(com=period - 1, min_periods=period).mean()
    avg_loss = loss.ewm(com=period - 1, min_periods=period).mean()
    rs = avg_gain / avg_loss
    return 100 - (100 / (1 + rs))

def calculate_supertrend(df, period=10, multiplier=3):
    hl2 = (df['High'] + df['Low']) / 2
    atr = calculate_atr(df, period)
    upperband = (hl2 + (multiplier * atr)).values
    lowerband = (hl2 - (multiplier * atr)).values
    close = df['Close'].values
    
    in_uptrend = np.ones(len(df), dtype=bool)
    for i in range(1, len(df)):
        if close[i] > upperband[i - 1]:
            in_uptrend[i] = True
        elif close[i] < lowerband[i - 1]:
            in_uptrend[i] = False
        else:
            in_uptrend[i] = in_uptrend[i - 1]
            if in_uptrend[i] and lowerband[i] < lowerband[i - 1]:
                lowerband[i] = lowerband[i - 1]
            if not in_uptrend[i] and upperband[i] > upperband[i - 1]:
                upperband[i] = upperband[i - 1]
    return in_uptrend, lowerband

scan_mode = st.radio(
    "స్కాన్ పద్ధతిని ఎంచుకోండి:",
    [
        "💎 1. 4-in-1 లో-ప్రైస్ స్కాన్ (ATR + SuperTrend గ్రీన్ + Bollinger లో-జోన్ + RSI 45-62)",
        "🔥 2. SuperTrend 1వ/2వ గ్రీన్ క్యాండిల్ మాత్రమే (ATR బేస్‌తో)",
        "📊 3. మీ పాత 5 నెలల హై బ్రేక్అవుట్ స్కాన్ (RSI & SuperTrend విలువలతో)"
    ]
)

if st.button("🚀 స్టాక్స్ స్కాన్ చేయండి (Scan NSE Stocks)", type="primary"):
    progress_bar = st.progress(0)
    status_text = st.empty()
    status_text.text("లైవ్ మార్కెట్ డేటా విశ్లేషణ జరుగుతోంది (20 సెకన్లు వేచి ఉండండి)...")
    
    data_m = yf.download(STOCKS, period="3y", interval="1mo", group_by='ticker', progress=False, threads=True)
    data_d = yf.download(STOCKS, period="4mo", interval="1d", group_by='ticker', progress=False, threads=True)
    
    results = []
    total = len(STOCKS)
    
    for idx, symbol in enumerate(STOCKS):
        progress_bar.progress((idx + 1) / total)
        try:
            df_m = data_m[symbol].dropna()
            df_d = data_d[symbol].dropna()
            if len(df_m) < 21 or len(df_d) < 25:
                continue
                
            df_m['ATR_5'] = calculate_atr(df_m, 5)
            df_m['ATR_20'] = calculate_atr(df_m, 20)
            df_m['High_5M'] = df_m['High'].rolling(window=5).max().shift(1)
            
            latest_m = df_m.iloc[-1]
            atr_5 = round(float(latest_m['ATR_5']), 2)
            atr_20 = round(float(latest_m['ATR_20']), 2)
            
            if pd.isna(atr_5) or pd.isna(atr_20) or atr_5 >= atr_20:
                continue

            current_price = round(float(df_d['Close'].iloc[-1]), 2)
            prev_close = float(df_d['Close'].iloc[-2])
            day_change_pct = round(((current_price - prev_close) / prev_close) * 100, 2)
            
            # Bollinger Bands (20, 2)
            sma_20 = df_d['Close'].rolling(window=20).mean()
            std_20 = df_d['Close'].rolling(window=20).std()
            upper_bb = round(float((sma_20 + 2 * std_20).iloc[-1]), 2)
            mid_bb = round(float(sma_20.iloc[-1]), 2)
            room_to_upper_bb = round(((upper_bb - current_price) / current_price) * 100, 2)
            
            # RSI (14) - Wilder's standard RSI (TradingView లాగా ఖచ్చితంగా)
            rsi_val = round(float(calculate_rsi(df_d['Close'], 14).iloc[-1]), 1)
            
            # SuperTrend (10, 3)
            st_trend, st_lower = calculate_supertrend(df_d, 10, 3)
            is_green = bool(st_trend[-1] == True)
            is_day1_green = bool(st_trend[-1] == True and st_trend[-2] == False)
            is_day2_green = bool(st_trend[-1] == True and st_trend[-2] == True and st_trend[-3] == False)
            st_support = round(float(st_lower[-1]), 2)
            
            if scan_mode.startswith("💎"):
                # 4-in-1 లో-ప్రైస్ స్కాన్: SuperTrend గ్రీన్ + Upper BB కంటే 2.5%+ కింద + RSI 45-62 మధ్య
                if is_green and room_to_upper_bb >= 2.5 and (45 <= rsi_val <= 62):
                    if is_day1_green:
                        tag = "🔥 1వ గ్రీన్ క్యాండిల్ (Day-1)"
                    elif is_day2_green:
                        tag = "⚡ 2వ గ్రీన్ క్యాండిల్ (Day-2)"
                    else:
                        tag = "✅ లో-ప్రైస్ అప్‌ట్రెండ్"
                    results.append({
                        "స్టాక్": symbol.replace(".NS", ""),
                        "ప్రస్తుత ధర": current_price,
                        "RSI (14)": rsi_val,
                        "BB టార్గెట్ గ్యాప్": f"+{room_to_upper_bb}%",
                        "5M ATR": atr_5,
                        "20M ATR": atr_20,
                        "స్థితి (Status)": tag,
                        "టార్గెట్ 1 (Upper BB)": upper_bb,
                        "టార్గెట్ 2": round(upper_bb + (0.5 * atr_5), 2),
                        "స్టాప్ లాస్ (ST)": st_support
                    })
            elif scan_mode.startswith("🔥"):
                if is_day1_green or is_day2_green:
                    tag = "🔥 1వ గ్రీన్ క్యాండిల్" if is_day1_green else "⚡ 2వ గ్రీన్ క్యాండిల్"
                    results.append({
                        "స్టాక్": symbol.replace(".NS", ""),
                        "ప్రస్తుత ధర": current_price,
                        "RSI (14)": rsi_val,
                        "BB గ్యాప్": f"+{room_to_upper_bb}%",
                        "5M ATR": atr_5,
                        "20M ATR": atr_20,
                        "స్థితి (Status)": tag,
                        "టార్గెట్ 1": upper_bb,
                        "టార్గెట్ 2": round(current_price + atr_5, 2),
                        "స్టాప్ లాస్ (ST)": st_support
                    })
            else:
                breakout_level = round(float(latest_m['High_5M']), 2)
                if pd.isna(breakout_level) or breakout_level == 0:
                    continue
                diff_pct = round(((current_price - breakout_level) / breakout_level) * 100, 2)
                status = "బ్రేక్అవుట్ అయింది! 🚀" if current_price > breakout_level else f"లెవెల్ దగ్గర ({diff_pct}%) 🔥"
                st_label = "Green 🟢" if is_green else "Red 🔴"
                results.append({
                    "స్టాక్": symbol.replace(".NS", ""),
                    "ప్రస్తుత ధర": current_price,
                    "RSI (14)": rsi_val,
                    "SuperTrend": st_label,
                    "5M ATR": atr_5,
                    "20M ATR": atr_20,
                    "బ్రేక్అవుట్ లెవెల్": breakout_level,
                    "తేడా (%)": diff_pct,
                    "స్థితి (Status)": status,
                    "టార్గెట్ 1": round(breakout_level + atr_20, 2),
                    "టార్గెట్ 2": round(breakout_level + (1.5 * atr_20), 2),
                    "స్టాప్ లాస్": round(breakout_level - (0.5 * atr_5), 2)
                })
        except Exception:
            pass

    status_text.text("✅ స్కానింగ్ పూర్తయింది!")
    result_df = pd.DataFrame(results)
    
    if not result_df.empty:
