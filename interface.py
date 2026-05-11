import streamlit as st
import yfinance as yf
import plotly.graph_objects as go
import pandas as pd

# ==========================================
# 1. DESIGN & STYLE TRADEX PRO
# ==========================================
st.set_page_config(page_title="TRADEX | AI Advisor", layout="wide")

st.markdown("""
<style>
    .stApp { background-color: #0e1117; color: #fafafa; }
    .main-card {
        background-color: #1a1e26;
        padding: 15px 20px;
        border-radius: 12px;
        border: 1px solid #2d333b;
        margin-bottom: 10px;
    }
    .crypto-row {
        display: flex;
        justify-content: space-between;
        align-items: center;
        padding: 8px 0;
        border-bottom: 1px solid #2d333b;
    }
    .crypto-name { font-weight: bold; color: #ff4b4b; }
    .price-up { color: #22c55e; font-weight: bold; }
    .price-down { color: #ff4b4b; font-weight: bold; }
    .alert-box {
        background-color: rgba(255, 75, 75, 0.1);
        border: 1px solid #ff4b4b;
        padding: 10px;
        border-radius: 8px;
        margin-bottom: 20px;
        color: white;
    }
</style>
""", unsafe_allow_html=True)

# ==========================================
# 2. LOGIQUE DONNÉES
# ==========================================
@st.cache_data(ttl=300)
def get_exchange_rate():
    try:
        return yf.Ticker("EURUSD=X").history(period="1d")['Close'].iloc[-1]
    except: return 1.08 

@st.cache_data(ttl=300)
def get_top_assets(category):
    defaults = {
        "Actions US": ["NVDA", "TSLA", "AAPL", "AMZN", "MSFT", "AMD", "META", "GOOGL", "NFLX", "PLTR"],
        "Actions FR": ["MC.PA", "TTE.PA", "AIR.PA", "OR.PA", "RMS.PA", "SAN.PA", "BNP.PA", "ML.PA", "DG.PA", "AI.PA"],
        "Cryptos": ["BTC-USD", "ETH-USD", "SOL-USD", "BNB-USD", "XRP-USD", "ADA-USD", "DOGE-USD", "AVAX-USD", "SUI-USD", "LINK-USD"]
    }
    tickers = defaults.get(category, [])
    results = []
    for t in tickers:
        try:
            h = yf.Ticker(t).history(period="5d")
            if len(h) >= 2:
                p_actuel = h['Close'].iloc[-1]
                p_prec = h['Close'].iloc[-2]
                c = ((p_actuel - p_prec) / p_prec) * 100
                results.append({"n": t.replace("-USD","").replace(".PA",""), "p": p_actuel, "c": f"{'+' if c>=0 else ''}{c:.2f}%"})
        except: continue
    return results

# ==========================================
# 3. SIDEBAR
# ==========================================
st.sidebar.title("🛠️ Configuration")

st.sidebar.markdown('<div class="alert-box">🔔 <b>INFO :</b> Conversion auto activée</div>', unsafe_allow_html=True)

devise_pref = st.sidebar.selectbox("💰 Devise d'affichage :", ["USD ($)", "EUR (€)"])
symbole = "$" if "USD" in devise_pref else "€"
taux = get_exchange_rate()

# --- NOUVEAU : CHOIX DU STYLE DE GRAPHIQUE ---
style_graph = st.sidebar.radio("📈 Style du graphique :", ["Bougies", "Ligne"])

categorie = st.sidebar.radio("Marché :", ["Cryptos", "Actions US", "Actions FR"])
top_10_live = get_top_assets(categorie)
choix_nom = st.sidebar.selectbox("🎯 Actif :", [i['n'] for i in top_10_live])

actif_ticker = choix_nom + ("-USD" if categorie == "Cryptos" else ".PA" if categorie == "Actions FR" else "")
periode = st.sidebar.slider("Période (jours) :", 7, 365, 30)

# ==========================================
# 4. HEADER & ZONE PRINCIPALE
# ==========================================
st.markdown('<div style="text-align: center; margin-top: -50px;"><h1 style="color: #ff4b4b; font-size: 60px; font-weight: 900; letter-spacing: 5px;">TRADEX</h1></div>', unsafe_allow_html=True)

try:
    data = yf.Ticker(actif_ticker).history(period=f"{periode}d")
    if not data.empty:
        # Conversion
        if symbole == "€" and categorie != "Actions FR": data[['Open','High','Low','Close']] /= taux
        elif symbole == "$" and categorie == "Actions FR": data[['Open','High','Low','Close']] *= taux

        col_left, col_right = st.columns([2, 1])

        with col_left:
            # Bulle Titre Actif
            st.markdown(f'<div class="main-card" style="text-align:center;"><h2 style="margin:0; color:#ff4b4b;">{choix_nom}</h2></div>', unsafe_allow_html=True)
            
            # Bulle Graphique
            st.markdown('<div class="main-card">', unsafe_allow_html=True)
            
            fig = go.Figure()
            
            if style_graph == "Bougies":
                fig.add_trace(go.Candlestick(
                    x=data.index, open=data['Open'], high=data['High'], 
                    low=data['Low'], close=data['Close'], name="Marché"
                ))
            else:
                fig.add_trace(go.Scatter(
                    x=data.index, y=data['Close'], mode='lines', 
                    line=dict(color='#ff4b4b', width=3), name="Prix"
                ))
                
            fig.update_layout(
                template="plotly_dark", 
                xaxis_rangeslider_visible=False, 
                height=400, 
                margin=dict(l=0,r=0,b=0,t=0),
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)'
            )
            st.plotly_chart(fig, use_container_width=True)
            st.markdown('</div>', unsafe_allow_html=True)

            # Bulle Historique
            st.markdown('<div class="main-card" style="text-align:center;"><h3 style="margin:0; color:#ff4b4b;">HISTORIQUE</h3></div>', unsafe_allow_html=True)
            st.markdown('<div class="main-card">', unsafe_allow_html=True)
            recent = data[['Open', 'High', 'Low', 'Close']].tail(5).copy()
            recent.index = pd.to_datetime(recent.index).strftime('%d/%m/%Y')
            st.table(recent.style.format("{:.2f}"))
            st.markdown('</div>', unsafe_allow_html=True)

        with col_right:
            # Bulle Prix
            st.markdown(f'<div class="main-card" style="text-align:center;"><h3 style="margin:0; color:#ff4b4b;">PRIX</h3></div>', unsafe_allow_html=True)
            st.markdown('<div class="main-card">', unsafe_allow_html=True)
            p_actuel = data['Close'].iloc[-1]
            var = ((p_actuel - data['Close'].iloc[0]) / data['Close'].iloc[0]) * 100
            st.metric(label="", value=f"{p_actuel:.2f} {symbole}", delta=f"{var:.2f} %")
            st.markdown('</div>', unsafe_allow_html=True)

            # Bulle Top 10
            st.markdown(f'<div class="main-card" style="text-align:center;"><h3 style="margin:0; color:#ff4b4b;">TOP 10 {categorie.upper()}</h3></div>', unsafe_allow_html=True)
            st.markdown('<div class="main-card">', unsafe_allow_html=True)
            for item in top_10_live:
                v = float(item['p'])
                if symbole == "€" and categorie != "Actions FR": v /= taux
                elif symbole == "$" and categorie == "Actions FR": v *= taux
                style = "price-up" if "+" in item['c'] else "price-down"
                st.markdown(f'<div class="crypto-row"><span class="crypto-name">{item["n"]}</span><span>{symbole}{v:.2f}</span><span class="{style}">{item["c"]}</span></div>', unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)
            
except Exception as e:
    st.error(f"Erreur : {e}")
