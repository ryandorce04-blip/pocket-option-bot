import streamlit as st
import asyncio
import threading
import time
from datetime import datetime
import pandas as pd

# Import your bot modules
try:
    from pocket_option_bot import BotConfig, TradingBot, MACDEngine, RiskManager, PocketOptionAPI
except ImportError:
    # Mock classes for demo
    class BotConfig:
        API_KEY = '42["auth", {sessionToken: "77eb609aaada3d4e01b579c72f2310f4", uid: "120835956", lang: "en",…}]'
        USER_ID = "120835956"
        SSID = ""
        ACTIVATION_CODE = "pocketbot"
        IS_DEMO = True
        CURRENCY_PAIR = None
        EXPIRY_TIME = 60
        TRADE_INTERVAL = 15
        SIGNAL_QUALITY_THRESHOLD = 60
        BASE_AMOUNT = 1.0
        MONEY_MANAGEMENT = "fixed"

# Initialize session state
if 'bot_running' not in st.session_state:
    st.session_state.bot_running = False
if 'trades' not in st.session_state:
    st.session_state.trades = []
if 'balance' not in st.session_state:
    st.session_state.balance = 10000.0
if 'wins' not in st.session_state:
    st.session_state.wins = 0
if 'losses' not in st.session_state:
    st.session_state.losses = 0

# Page config
st.set_page_config(
    page_title="Pocket Option Pro Bot",
    page_icon="🚀",
    layout="wide"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        text-align: center;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 20px;
        border-radius: 10px;
        margin-bottom: 30px;
    }
    .metric-card {
        background: #f0f2f6;
        padding: 20px;
        border-radius: 10px;
        text-align: center;
    }
    .trade-won {
        border-left: 5px solid #00cc66;
    }
    .trade-lost {
        border-left: 5px solid #ff4d4d;
    }
</style>
""", unsafe_allow_html=True)

# Header
st.markdown('<div class="main-header"><h1>🚀 POCKET OPTION PRO TRADING BOT</h1><p>Advanced Auto-Trading System</p></div>', unsafe_allow_html=True)

# Sidebar Configuration
with st.sidebar:
    st.header("⚙️ Configuration")
    
    # API Settings
    st.subheader("API Settings")
    api_key = st.text_input("API Key", value=BotConfig.API_KEY, type="password")
    user_id = st.text_input("User ID", value=BotConfig.USER_ID)
    activation_code = st.text_input("Activation Code", value=BotConfig.ACTIVATION_CODE)
    
    # Trading Settings
    st.subheader("Trading Settings")
    currency_pair = st.selectbox("Currency Pair", 
                                ["EUR/USD", "GBP/USD", "USD/JPY", "AUD/USD", "USD/CAD"])
    expiry_time = st.select_slider("Expiry Time (seconds)", 
                                  options=[5, 10, 60], 
                                  value=BotConfig.EXPIRY_TIME)
    trade_interval = st.slider("Trade Interval (seconds)", 
                              5, 300, BotConfig.TRADE_INTERVAL)
    signal_quality = st.slider("Signal Quality Threshold (%)", 
                              40, 100, BotConfig.SIGNAL_QUALITY_THRESHOLD)
    
    # Risk Management
    st.subheader("Risk Management")
    base_amount = st.number_input("Base Trade Amount ($)", 
                                 0.5, 1000.0, BotConfig.BASE_AMOUNT, 0.5)
    money_management = st.selectbox("Money Management", 
                                   ["fixed", "martingale", "antimartingale", "fibonacci"],
                                   index=["fixed", "martingale", "antimartingale", "fibonacci"].index(BotConfig.MONEY_MANAGEMENT))
    demo_mode = st.toggle("Demo Mode", value=BotConfig.IS_DEMO)

# Main Dashboard
col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("📊 Balance", f"${st.session_state.balance:,.2f}", 
              delta=f"{st.session_state.wins - st.session_state.losses} trades")

with col2:
    st.metric("✅ Wins", st.session_state.wins)

with col3:
    st.metric("❌ Losses", st.session_state.losses)

with col4:
    total_trades = st.session_state.wins + st.session_state.losses
    win_rate = (st.session_state.wins / total_trades * 100) if total_trades > 0 else 0
    st.metric("📈 Win Rate", f"{win_rate:.1f}%")

# Control Panel
st.divider()
col1, col2, col3 = st.columns([1, 1, 2])

with col1:
    if st.button("▶️ Start Trading", type="primary", use_container_width=True):
        if activation_code.lower() == "pocketbot":
            st.session_state.bot_running = True
            st.success("Bot started successfully!")
            st.balloons()
        else:
            st.error("Invalid activation code! Use 'pocketbot'")

with col2:
    if st.button("⏹️ Stop Trading", type="secondary", use_container_width=True):
        st.session_state.bot_running = False
        st.info("Bot stopped")

with col3:
    status = "🟢 Running" if st.session_state.bot_running else "🔴 Stopped"
    st.metric("Bot Status", status)

# Live Trading Simulation
if st.session_state.bot_running:
    st.divider()
    st.subheader("ライブ Trading Activity")
    
    # Simulate trades
    if 'last_trade_time' not in st.session_state:
        st.session_state.last_trade_time = time.time()
    
    if time.time() - st.session_state.last_trade_time > trade_interval:
        # Simulate trade result
        import random
        is_win = random.random() > 0.5  # 50% win rate for demo
        profit = base_amount * 0.85 if is_win else -base_amount
        
        new_trade = {
            'time': datetime.now().strftime("%H:%M:%S"),
            'pair': currency_pair,
            'direction': 'BUY' if random.random() > 0.5 else 'SELL',
            'amount': base_amount,
            'profit': profit,
            'is_win': is_win
        }
        
        st.session_state.trades.insert(0, new_trade)  # Add to beginning
        st.session_state.balance += profit
        
        if is_win:
            st.session_state.wins += 1
        else:
            st.session_state.losses += 1
            
        st.session_state.last_trade_time = time.time()
        
        # Keep only last 20 trades
        if len(st.session_state.trades) > 20:
            st.session_state.trades = st.session_state.trades[:20]

# Recent Trades Table
if st.session_state.trades:
    st.divider()
    st.subheader("Recent Trades")
    
    # Convert to DataFrame for better display
    df = pd.DataFrame(st.session_state.trades)
    df['result'] = df['profit'].apply(lambda x: f"${x:+.2f}")
    df['status'] = df['is_win'].map({True: '✅ Win', False: '❌ Loss'})
    
    # Display table with styling
    st.dataframe(
        df[['time', 'pair', 'direction', 'amount', 'result', 'status']].style.apply(
            lambda x: ['background-color: #d4edda' if x['is_win'] else 'background-color: #f8d7da' 
                      for _, x in df.iterrows()], axis=1
        ),
        use_container_width=True,
        hide_index=True
    )

# Performance Chart
if st.session_state.trades:
    st.divider()
    st.subheader("Performance Overview")
    
    # Create simple chart data
    chart_data = []
    running_balance = 10000.0
    
    for trade in reversed(st.session_state.trades[-20:]):  # Last 20 trades
        running_balance += trade['profit']
        chart_data.append({
            'Trade': len(chart_data) + 1,
            'Balance': running_balance
        })
    
    if chart_data:
        chart_df = pd.DataFrame(chart_data)
        st.line_chart(chart_df.set_index('Trade')['Balance'])

# Footer
st.divider()
st.caption("🔒 Secure Trading Platform | Demo Mode Available | 24/7 Operation")

# Auto-refresh
st.experimental_rerun()
