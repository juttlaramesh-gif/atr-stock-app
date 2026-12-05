import streamlit as st
import yfinance as yf
import pandas as pd
import numpy as np

st.set_page_config(page_title="Ramesh ATR Screener", page_icon="📈", layout="wide")

st.title("📈 NSE Mainboard ATR Breakout Screener")
st.markdown("**నియమం:** `5M ATR < 20M ATR` మరియు `5 నెలల గరిష్ట స్థాయి (Breakout Level)` దాటిన లేదా దగ్గరలో ఉన్న స్టాక్స్.")

# టాప్ 150+ ప్రధాన NSE మెయిన్‌బోర్డ్ స్టాక్స్ జాబితా (వేగంగా 20 సెకన్లలో రావడానికి)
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

if st.button("🚀 స్టాక్స్ స్కాన్ చేయండి (Scan NSE Stocks)", type="primary"):
    progress_bar = st.progress(0)
    status_text = st.empty()
    status_text.text("లైవ్ మార్కెట్ డేటా డౌన్‌లోడ్ అవుతోంది...")
    
    data = yf.download(STOCKS, period="3y", interval="1mo", group_by='ticker', progress=False, threads=True)
    results = []
    total = len(STOCKS)
    
    for idx, symbol in enumerate(STOCKS):
        progress_bar.progress((idx + 1) / total)
        try:
            df = data[symbol].dropna()
            if len(df) < 21:
                continue
            df['ATR_5'] = calculate_atr(df, 5)
            df['ATR_20'] = calculate_atr(df, 20)
            df['High_5M'] = df['High'].rolling(window=5).max().shift(1)
            
            latest = df.iloc[-1]
            current_price = round(float(latest['Close']), 2)
            atr_5 = round(float(latest['ATR_5']), 2)
            atr_20 = round(float(latest['ATR_20']), 2)
            breakout_level = round(float(latest['High_5M']), 2)
            
            if pd.isna(atr_5) or pd.isna(atr_20) or pd.isna(breakout_level) or breakout_level == 0:
                continue

            if atr_5 < atr_20:
                diff_pct = round(((current_price - breakout_level) / breakout_level) * 100, 2)
                status = "బ్రేక్అవుట్ అయింది! 🚀" if current_price > breakout_level else f"లెవెల్ దగ్గర ({diff_pct}%) 🔥"
                target_1 = round(breakout_level + atr_20, 2)
                target_2 = round(breakout_level + (1.5 * atr_20), 2)
                stop_loss = round(breakout_level - (0.5 * atr_5), 2)
                
                results.append({
                    "స్టాక్": symbol.replace(".NS", ""),
                    "ప్రస్తుత ధర": current_price,
                    "5M ATR": atr_5,
                    "20M ATR": atr_20,
                    "బ్రేక్అవుట్ లెవెల్": breakout_level,
                    "తేడా (%)": diff_pct,
                    "స్థితి (Status)": status,
                    "టార్గెట్ 1": target_1,
                    "టార్గెట్ 2": target_2,
                    "స్టాప్ లాస్": stop_loss
                })
        except Exception:
            pass

    status_text.text("✅ స్కానింగ్ పూర్తయింది!")
    result_df = pd.DataFrame(results)
    
    if not result_df.empty:
        result_df = result_df.sort_values(by="తేడా (%)", ascending=False)
        st.success(f"మొత్తం {len(result_df)} స్టాక్స్ 5M ATR < 20M ATR నియమానికి సరిపోయాయి!")
        st.dataframe(result_df, use_container_width=True, hide_index=True)
        
        csv = result_df.to_csv(index=False).encode('utf-8')
        st.download_button("📥 Excel / CSV డౌన్‌లోడ్ చేయండి", data=csv, file_name="NSE_ATR_Breakouts.csv", mime="text/csv")
    else:
        st.warning("ప్రస్తుతం ఈ నియమానికి సరిపోయే స్టాక్స్ లేవు.")
