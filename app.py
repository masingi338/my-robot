import streamlit as st
import yfinance as yf
import pandas as pd

st.title("My AI Robot - Learning App")
st.write("EUR/USD - For learning only")

if st.button("Check Price"):
    try:
        ticker = yf.Ticker("EURUSD=X")
        df = ticker.history(period="1d", interval="1m")

        if df.empty:
            st.error("No data returned. Try again in a minute.")
        else:
            # Fix for new yfinance: flatten columns if needed
            if isinstance(df.columns, pd.MultiIndex):
                df.columns = df.columns.get_level_values(0)

            price = float(df['Close'].iloc[-1])
            st.success(f"Current EUR/USD Price: {price:.5f}")
            st.line_chart(df['Close'])
    except Exception as e:
        st.error(f"Could not fetch price: {e}")
