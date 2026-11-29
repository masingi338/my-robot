import streamlit as st
import yfinance as yf
import pandas as pd
import time

st.title("My AI Robot - Learning App")
st.write("For learning only - Not financial advice")

pair = st.selectbox("Choose Pair:", [
    "EUR/USD - EURUSD=X",
    "GBP/USD - GBPUSD=X",
    "USD/JPY - USDJPY=X",
    "Gold - GC=F",
    "Bitcoin - BTC-USD",
    "US100 - NQ=F"
])

ticker_symbol = pair.split(" - ")[1]

auto = st.checkbox("Auto-refresh every 30 seconds")
refresh = st.button("Check Price")

if auto:
    refresh = True

if refresh:
    try:
        ticker = yf.Ticker(ticker_symbol)
        df = ticker.history(period="1d", interval="5m")

        if df.empty:
            st.error("No data. Try again.")
        else:
            if isinstance(df.columns, pd.MultiIndex):
                df.columns = df.columns.get_level_values(0)

            price = float(df['Close'].iloc[-1])
            st.success(f"Current {pair} Price: {price:.5f}")

            df['MA_Fast'] = df['Close'].rolling(5).mean()
            df['MA_Slow'] = df['Close'].rolling(20).mean()

            fast = float(df['MA_Fast'].iloc[-1])
            slow = float(df['MA_Slow'].iloc[-1])

            if fast > slow:
                st.success("ROBOT SAYS: BUY - Fast trend is above slow trend")
            elif fast < slow:
                st.error("ROBOT SAYS: SELL - Fast trend is below slow trend")
            else:
                st.info("ROBOT SAYS: HOLD - Waiting...")

            st.line_chart(df[['Close', 'MA_Fast', 'MA_Slow']])
            st.caption(f"Fast MA (5): {fast:.5f} | Slow MA (20): {slow:.5f}")

    except Exception as e:
        st.error(f"Could not fetch price: {e}")

    if auto:
        time.sleep(30)
        st.rerun()
