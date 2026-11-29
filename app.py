import streamlit as st
import yfinance as yf
import pandas as pd

st.set_page_config(page_title="My AI Robot", page_icon="🤖", layout="centered")
st.markdown("<style>#MainMenu{visibility:hidden;} footer{visibility:hidden;} header{visibility:hidden;}</style>", unsafe_allow_html=True)

st.title("🤖 My AI Robot - MT5 Signals")
st.write("For learning only - Not financial advice. Always check MT5 chart before trading.")

PAIRS = {
    "EUR/USD": "EURUSD=X",
    "GBP/USD": "GBPUSD=X",
    "USD/JPY": "USDJPY=X",
    "Gold": "GC=F",
    "Bitcoin": "BTC-USD",
    "US100": "NQ=F"
}

def get_signal(symbol):
    try:
        df = yf.Ticker(symbol).history(period="1d", interval="5m")
        if df.empty: return None
        if isinstance(df.columns, pd.MultiIndex):
            df.columns = df.columns.get_level_values(0)
        df['Fast'] = df['Close'].rolling(5).mean()
        df['Slow'] = df['Close'].rolling(20).mean()
        # ATR for SL/TP - how much price moves
        df['ATR'] = (df['High'] - df['Low']).rolling(14).mean()
        last = df.iloc[-1]
        price = float(last['Close'])
        fast = float(last['Fast'])
        slow = float(last['Slow'])
        atr = float(last['ATR']) if pd.notna(last['ATR']) else price * 0.001

        diff_pct = abs(fast - slow) / price * 100
        if diff_pct > 0.05:
            strength = "STRONG 💪"
        elif diff_pct > 0.02:
            strength = "MEDIUM 👍"
        else:
            strength = "WEAK ⚠️"

        if fast > slow:
            signal = "BUY 🟢"
            entry = price
            sl = price - (atr * 1.5)
            tp = price + (atr * 3)
        elif fast < slow:
            signal = "SELL 🔴"
            entry = price
            sl = price + (atr * 1.5)
            tp = price - (atr * 3)
        else:
            signal = "HOLD ⚪"
            entry = price
            sl = price
            tp = price

        return {"price": price, "fast": fast, "slow": slow, "signal": signal, "strength": strength, "entry": entry, "sl": sl, "tp": tp, "df": df, "atr": atr}
    except:
        return None

# --- ALL PAIRS OVERVIEW ---
st.subheader("📊 All Pairs - Quick View")
if st.button("Refresh All Signals", use_container_width=True):
    pass

cols = st.columns(3)
for i, (name, sym) in enumerate(PAIRS.items()):
    res = get_signal(sym)
    with cols[i % 3]:
        if res:
            color = "🟢" if "BUY" in res['signal'] else "🔴" if "SELL" in res['signal'] else "⚪"
            st.metric(label=f"{color} {name}", value=f"{res['price']:.5f}", delta=res['signal'])

st.divider()

# --- DETAILED MT5 TRADE PLAN ---
st.subheader("🎯 MT5 Trade Plan - Pick One Pair")
selected = st.selectbox("Choose Pair for MT5:", list(PAIRS.keys()))
res = get_signal(PAIRS[selected])

if res:
    if "BUY" in res['signal']:
        st.success(f"ROBOT SAYS: {res['signal']} - {res['strength']}")
    elif "SELL" in res['signal']:
        st.error(f"ROBOT SAYS: {res['signal']} - {res['strength']}")
    else:
        st.info(f"ROBOT SAYS: {res['signal']} - Wait...")

    st.write("### Copy this into MT5:")
    c1, c2, c3 = st.columns(3)
    c1.metric("Entry Price", f"{res['entry']:.5f}")
    c2.metric("Stop Loss", f"{res['sl']:.5f}")
    c3.metric("Take Profit", f"{res['tp']:.5f}")

    st.warning(f"⚠️ In MT5: Set SL = {res['sl']:.5f} and TP = {res['tp']:.5f}. If signal is WEAK, SKIP the trade.")

    st.line_chart(res['df'][['Close', 'Fast', 'Slow']])
    st.caption(f"Fast MA (5): {res['fast']:.5f} | Slow MA (20): {res['slow']:.5f} | ATR: {res['atr']:.5f}")
else:
    st.error("No data. Tap Refresh.")
