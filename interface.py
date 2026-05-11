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
        padding: 20px;
        border-radius: 15px;
        border: 1px solid #2d333b;
        margin-bottom: 20px;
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
    }
</style>
""", unsafe_allow_html=True)

# ==========================================
# 2. LOGIQUE CONVERSION & DONNÉES
# ==========================================
@st.cache_data(ttl=300)
def get_exchange_rate():
    try:
        # Récupère le taux EUR/USD actuel
        rate = yf.Ticker("EURUSD=X").history(period="1d")['Close'].iloc[-1]
        return rate
    except:
        return 1.08 # Taux de secours si l'API échoue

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
            tick = yf.Ticker(t)
            h = tick.history(period="2d")
            if not h.empty:
                price = h['Close'].iloc[-1]
                change = ((price - h['Close'].iloc[0]) / h['Close'].iloc[0]) * 100 if len(h) > 1 else 0
                results.append({
                    "n": t.replace("-USD", "").replace(".PA", ""),
                    "p": price,
                    "c": f"{'+' if change >= 0 else ''}{change:.2f}%"
                })
        except:
            results.append({"n": t.split('-')[0].split('.')[0], "p": 0, "c": "0.00%"})
    return results

# ==========================================
# 3. SIDEBAR & DEVISE
# ==========================================
st.sidebar.title("🛠️ Configuration")
st.sidebar.markdown('<div class="alert-box">🔔 <b>INFO :</b> Conversion auto activée</div>', unsafe_allow_html=True)

# --- CHOIX DE LA DEVISE ---
devise_pref = st.sidebar.selectbox("💰 Devise d'affichage :", ["USD ($)", "EUR (€)"])
symbole = "$" if "USD" in devise_pref else "€"
taux_eur_usd = get_exchange_rate()

categorie = st.sidebar.radio("Marché :", ["Cryptos", "Actions US", "Actions FR"])
top_10_live = get_top_assets(categorie)
liste_noms = [item['n'] for item in top_10_live]
choix_nom = st.sidebar.selectbox("🎯 Actifs :", liste_noms if liste_noms else ["Chargement..."])

# Formatage Ticker
actif_ticker = choix_nom
if categorie == "Cryptos": actif_ticker += "-USD"
elif categorie == "Actions FR": actif_ticker += ".PA"

periode = st.sidebar.slider("Période (jours) :", 7, 365, 30)

# ==========================================
# 4. ZONE PRINCIPALE
# ==========================================
st.markdown('<div style="text-align: center; margin-top: -50px;"><h1 style="font-size: 60px; font-weight: 900; color: #ff4b4b; margin: 0;">TRADEX</h1></div>', unsafe_allow_html=True)

if choix_nom != "Chargement...":
    try:
        data = yf.Ticker(actif_ticker).history(period=f"{periode}d")
        if not data.empty:
            
            # --- LOGIQUE DE CONVERSION ---
            # Si on veut de l'EURO mais que l'actif est en USD
            if symbole == "€" and (categorie == "Cryptos" or categorie == "Actions US"):
                data[['Open', 'High', 'Low', 'Close']] = data[['Open', 'High', 'Low', 'Close']] / taux_eur_usd
            # Si on veut du USD mais que l'actif est en EURO (Actions FR)
            elif symbole == "$" and categorie == "Actions FR":
                data[['Open', 'High', 'Low', 'Close']] = data[['Open', 'High', 'Low', 'Close']] * taux_eur_usd

            col1, col2 = st.columns([2, 1])
            with col1:
                # Titre Nom
                st.markdown(f"""
                    <div style="text-align: center; margin-bottom: 15px; border-bottom: 2px solid #ff4b4b;">
                        <h1 style="color: #ff4b4b; margin: 0; font-size: 50px; font-weight: 900;">{choix_nom}</h1>
                        <p style="color: #fafafa; opacity: 0.6; font-size: 14px;">{categorie.upper()} | AFFICHAGE EN {symbole}</p>
                    </div>
                """, unsafe_allow_html=True)

                # Graphique
                st.markdown('<div class="main-card">', unsafe_allow_html=True)
                fig = go.Figure(data=[go.Candlestick(x=data.index, open=data['Open'], high=data['High'], low=data['Low'], close=data['Close'])])
                fig.update_layout(template="plotly_dark", xaxis_rangeslider_visible=False, height=400, margin=dict(l=0,r=0,b=0,t=0))
                st.plotly_chart(fig, use_container_width=True)
                st.markdown('</div>', unsafe_allow_html=True)

            with col2:
                # Prix Métrique
                st.markdown('<div class="main-card">', unsafe_allow_html=True)
                dernier_prix = data['Close'].iloc[-1]
                variation = ((dernier_prix - data['Close'].iloc[0]) / data['Close'].iloc[0]) * 100
                st.metric(label=f"Prix ({symbole})", value=f"{dernier_prix:.2f} {symbole}", delta=f"{variation:.2f} %")
                st.markdown('</div>', unsafe_allow_html=True)

                # Top 10 avec conversion
                st.markdown('<div class="main-card">', unsafe_allow_html=True)
                st.subheader(f"🔥 Top 10 {categorie}")
                for item in top_10_live:
                    p_val = float(item['p'])
                    # Conversion du prix dans la liste
                    if symbole == "€" and (categorie == "Cryptos" or categorie == "Actions US"): p_val /= taux_eur_usd
                    elif symbole == "$" and categorie == "Actions FR": p_val *= taux_eur_usd
                    
                    style_pct = "price-up" if "+" in item['c'] else "price-down"
                    st.markdown(f'<div class="crypto-row"><span class="crypto-name">{item["n"]}</span><span>{symbole}{p_val:.2f}</span><span class="{style_pct}">{item["c"]}</span></div>', unsafe_allow_html=True)
                st.markdown('</div>', unsafe_allow_html=True)
        else:
            st.warning("Données indisponibles.")
    except Exception as e:
        st.error(f"Erreur : {e}")
