import streamlit as st
import yfinance as yf
import pandas as pd
import requests
import io

st.set_page_config(page_title="Nifty 500 - 3-Day 12:15 Screener", layout="wide")
st.title("🎯 Nifty 500 - గత 3 రోజుల 12:15 క్యాండిల్స్ సరళ రేఖ Screener")

@st.cache_data(ttl=86400)
def get_nifty500_symbols():
    # 1. ముందుగా NSE అధికారిక లింక్ నుండి 500 స్టాక్స్ తెచ్చుకోవడం
    try:
        url = "https://nseindia.com"
        headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}
        response = requests.get(url, headers=headers, timeout=10)
        if response.status_code == 200:
            df_csv = pd.read_csv(io.StringIO(response.text))
            return [sym.strip() + ".NS" for sym in df_csv['Symbol'].tolist()]
    except:
        pass
    
    # 2. ఒకవేళ NSE బ్లాక్ అయితే, ప్రత్యామ్నాయ సర్వర్ నుండి 500 స్టాక్స్ తెచ్చుకోవడం
    try:
        alt_url = "https://githubusercontent.com"
        df_csv = pd.read_csv(alt_url)
        return [sym.strip() + ".NS" for sym in df_csv['Symbol'].tolist()]
    except:
        pass
        
    return []

stocks = get_nifty500_symbols()
st.info(f"📊 మొత్తం లోడ్ అయిన స్టాక్స్ సంఖ్య: **{len(stocks)} Stocks**")

tolerance = st.slider("3 రోజుల 12:15 క్యాండిల్స్ మధ్య గరిష్ట తేడా (%)", 0.3, 1.5, 0.8, 0.1)

if st.button(f"🚀 మొత్తం {len(stocks)} స్టాక్స్ స్కాన్ ప్రారంభించండి"):
    results = []
    progress_bar = st.progress(0)
    status_text = st.empty()
    
    batch_size = 50
    for i in range(0, len(stocks), batch_size):
        batch = stocks[i:i+batch_size]
        status_text.text(f"స్కాన్ అవుతోంది: {min(i+batch_size, len(stocks))} / {len(stocks)} స్టాక్స్...")
        try:
            data = yf.download(batch, period="7d", interval="5m", group_by='ticker', progress=False)
            for symbol in batch:
                try:
                    df = data[symbol].dropna()
                    if len(df) < 50:
                        continue
                    df.index = df.index.tz_convert('Asia/Kolkata')
                    c_1215 = df[(df.index.hour == 12) & (df.index.minute == 15)]
                    
                    if len(c_1215) >= 3:
                        last_3 = c_1215.tail(3)
                        top = last_3['High'].max()
                        bot = last_3['Low'].min()
                        diff_pct = ((top - bot) / bot) * 100
                        
                        if diff_pct <= tolerance:
                            curr_price = df['Close'].iloc[-1]
                            results.append({
                                "కంపెనీ పేరు (Stock)": symbol.replace(".NS", ""),
                                "ప్రస్తుత ధర": round(curr_price, 2),
                                "సరళ రేఖ High": round(top, 2),
                                "సరళ రేఖ Low": round(bot, 2),
                                "3 రోజుల తేడా (%)": f"{round(diff_pct, 2)}%",
                                "3వ రోజు తేదీ": last_3.index[-1].strftime('%d-%m-%Y')
                            })
                except:
                    pass
        except:
            pass
        progress_bar.progress(min((i + batch_size) / len(stocks), 1.0))
        
    status_text.empty()
    if results:
        st.success(f"మొత్తం {len(results)} కంపెనీలలో 3 రోజుల 12:15 క్యాండిల్స్ ఒకే సరళ రేఖపైకి వచ్చాయి:")
        st.dataframe(pd.DataFrame(results), use_container_width=True)
    else:
        st.warning("ప్రస్తుతం ఈ పరిధిలో ఏ కంపెనీ దొరకలేదు. స్లైడర్‌ను 1.0% కి పెంచి మళ్లీ స్కాన్ చేయండి.")
