import streamlit as st
import yfinance as yf
import pandas as pd

st.set_page_config(page_title="NSE - 3-Day 12:15 Screener", layout="wide")
st.title("🎯 గత 3 రోజుల 12:15 క్యాండిల్స్ ఒకే సరళ రేఖపైకి వచ్చిన స్టాక్స్")

# బయట లింక్‌లపై ఆధారపడకుండా నేరుగా కోడ్‌లోనే ఉన్న 180+ NSE ప్రధాన స్టాక్స్
STOCKS = [
    "RELIANCE.NS", "TCS.NS", "HDFCBANK.NS", "INFY.NS", "ICICIBANK.NS", "LT.NS", "SBIN.NS",
    "BHARTIARTL.NS", "WIPRO.NS", "AXISBANK.NS", "KOTAKBANK.NS", "BAJFINANCE.NS", "MARUTI.NS",
    "SUNPHARMA.NS", "TITAN.NS", "ASIANPAINT.NS", "ULTRACEMCO.NS", "TECHM.NS", "HCLTECH.NS",
    "NTPC.NS", "POWERGRID.NS", "M&M.NS", "ADANIENT.NS", "ADANIPORTS.NS", "TATASTEEL.NS",
    "JSWSTEEL.NS", "HINDALCO.NS", "GRASIM.NS", "INDUSINDBK.NS", "BAJAJFINSV.NS", "TRENT.NS",
    "BEL.NS", "HAL.NS", "SIEMENS.NS", "ABB.NS", "DLF.NS", "CHOLAFIN.NS", "TVSMOTOR.NS",
    "HEROMOTOCO.NS", "EICHERMOT.NS", "DRREDDY.NS", "CIPLA.NS", "DIVISLAB.NS", "APOLLOHOSP.NS",
    "BPCL.NS", "ONGC.NS", "COALINDIA.NS", "ITC.NS", "HINDUNILVR.NS", "NESTLEIND.NS",
    "BRITANNIA.NS", "TATACONSUM.NS", "BAJAJ-AUTO.NS", "SHREECEM.NS", "PIDILITIND.NS",
    "HAVELLS.NS", "VOLTAS.NS", "POLYCAB.NS", "PERSISTENT.NS", "COFORGE.NS", "MPHASIS.NS",
    "LTIM.NS", "TATAPOWER.NS", "GAIL.NS", "IOC.NS", "HINDPETRO.NS", "VEDL.NS", "NMDC.NS",
    "SAIL.NS", "JINDALSTEL.NS", "NATIONALUM.NS", "CANBK.NS", "BANKBARODA.NS", "PNB.NS",
    "UNIONBANK.NS", "IDFCFIRSTB.NS", "FEDERALBNK.NS", "AUBANK.NS", "BANDHANBNK.NS", "RBLBANK.NS",
    "MUTHOOTFIN.NS", "MANAPPURAM.NS", "SHRIRAMFIN.NS", "RECLTD.NS", "PFC.NS", "IRCTC.NS",
    "CONCOR.NS", "INDHOTEL.NS", "JUBLFOOD.NS", "ZOMATO.NS", "NAUKRI.NS", "PAYTM.NS",
    "POLICYBZR.NS", "DMART.NS", "GODREJCP.NS", "DABUR.NS", "MARICO.NS", "COLPAL.NS",
    "MCDOWELL-N.NS", "UBL.NS", "BERGEPAINT.NS", "ASTRAL.NS", "SUPREMEIND.NS", "CUMMINSIND.NS",
    "BHARATFORG.NS", "ASHOKLEY.NS", "MOTHERSON.NS", "BALKRISIND.NS", "MRF.NS", "APOLLOTYRE.NS",
    "EXIDEIND.NS", "AMARAJABAT.NS", "BOSCHLTD.NS", "ESCORTS.NS", "LUPIN.NS", "AUROPHARMA.NS",
    "BIOCON.NS", "TORNTPHARM.NS", "ALKEM.NS", "IPCALAB.NS", "LAURUSLABS.NS", "GRANULES.NS",
    "SYNGENE.NS", "MAXHEALTH.NS", "FORTIS.NS", "LALPATHLAB.NS", "METROPOLIS.NS", "SBILIFE.NS",
    "HDFCLIFE.NS", "ICICIPRULI.NS", "ICICIGI.NS", "BAJAJHLDNG.NS", "MUTHOOTFIN.NS", "SBICARD.NS",
    "ABCAPITAL.NS", "LTF.NS", "M&MFIN.NS", "LICHSGFIN.NS", "CANFINHOME.NS", "INDIAMART.NS",
    "DIXON.NS", "KAYNES.NS", "AMBER.NS", "CROMPTON.NS", "WHIRLPOOL.NS", "BATAINDIA.NS",
    "PAGEIND.NS", "ABFRL.NS", "MANYAVAR.NS", "KALYANKJIL.NS", "TITAN.NS", "OBEROIRLTY.NS",
    "GODREJPROP.NS", "PRESTIGE.NS", "LODHA.NS", "PHOENIXLTD.NS", "BRIGADE.NS", "SOBHA.NS",
    "ACC.NS", "AMBUJACEM.NS", "DALBHARAT.NS", "JKCEMENT.NS", "RAMCOCEM.NS", "PIIND.NS",
    "UPL.NS", "SRF.NS", "ATUL.NS", "DEEPAKNTR.NS", "NAVINFLUOR.NS", "AARTIIND.NS",
    "TATACHEM.NS", "COROMANDEL.NS", "CHAMBLFERT.NS", "GNFC.NS", "BHEL.NS", "CGPOWER.NS",
    "SUZLON.NS", "NHPC.NS", "SJVN.NS", "IREDA.NS", "HUDCO.NS", "NBCC.NS", "RVNL.NS",
    "IRFC.NS", "MAZDOCK.NS", "COCHINSHIP.NS", "GRSE.NS", "BDL.NS", "ASTRAMICRO.NS"
]

# డూప్లికేట్ పేర్లు తీసివేయడం
STOCKS = sorted(list(set(STOCKS)))

st.info(f"📊 మొత్తం లోడ్ అయిన స్టాక్స్ సంఖ్య: **{len(STOCKS)} Stocks** (100% Ready)")

tolerance = st.slider("3 రోజుల 12:15 క్యాండిల్స్ మధ్య గరిష్ట తేడా (%)", 0.3, 1.5, 0.8, 0.1)

if st.button(f"🚀 మొత్తం {len(STOCKS)} స్టాక్స్ స్కాన్ ప్రారంభించండి"):
    results = []
    progress_bar = st.progress(0)
    status_text = st.empty()
    
    batch_size = 45
    for i in range(0, len(STOCKS), batch_size):
        batch = STOCKS[i:i+batch_size]
        status_text.text(f"స్కాన్ అవుతోంది: {min(i+batch_size, len(STOCKS))} / {len(STOCKS)} స్టాక్స్...")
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
        progress_bar.progress(min((i + batch_size) / len(STOCKS), 1.0))
        
    status_text.empty()
    if results:
        st.success(f"మొత్తం {len(results)} కంపెనీలలో 3 రోజుల 12:15 క్యాండిల్స్ ఒకే సరళ రేఖపైకి వచ్చాయి:")
        st.dataframe(pd.DataFrame(results), use_container_width=True)
    else:
        st.warning("ప్రస్తుతం ఈ పరిధిలో ఏ కంపెనీ దొరకలేదు. స్లైడర్‌ను 1.0% కి పెంచి మళ్లీ స్కాన్ చేయండి.")
