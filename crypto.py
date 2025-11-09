import streamlit as st
import yfinance as yf
import pandas as pd

# Configuração da página
st.set_page_config(page_title="Calculadora de Portfólio Cripto", layout="wide")

st.title("📈 Calculadora de Alocação de Criptomoedas")
st.markdown("Use esta ferramenta para calcular sua alocação com base nas cotações atuais.")

# --- DEFINIÇÃO DO PORTFÓLIO ---

# 50% Bitcoin, 30% Solana, 20% Ethereum
portfolio = {
    'BTC-USD': {'name': 'Bitcoin', 'allocation': 0.50},
    'SOL-USD': {'name': 'Solana', 'allocation': 0.30},
    'ETH-USD': {'name': 'Ethereum', 'allocation': 0.20}
}
tickers = list(portfolio.keys())

# --- BUSCA DE DADOS ---
# Usamos cache para não sobrecarregar a API a cada recarga
@st.cache_data(ttl=300) # Cache de 5 minutos
def get_crypto_data(tickers):
    data = {}
    st.write("Buscando cotações...")
    for ticker in tickers:
        try:
            stock = yf.Ticker(ticker)
            # 'regularMarketPrice' é mais rápido e atualizado que 'history'
            price = stock.info.get('regularMarketPrice')
            if price:
                data[ticker] = price
            else:
                # Plano B: usar o fechamento anterior se o preço regular falhar
                data[ticker] = stock.info.get('previousClose', 0)
        except Exception as e:
            st.error(f"Erro ao buscar {ticker}: {e}")
            data[ticker] = 0
    return data

# --- EXIBIÇÃO DAS COTAÇÕES ---
st.header("Cotações Atuais (USD)")
prices = get_crypto_data(tickers)

cols = st.columns(len(tickers))
idx = 0
for ticker, info in portfolio.items():
    price = prices.get(ticker, 0)
    portfolio[ticker]['price'] = price # Salva o preço para cálculos futuros
    with cols[idx]:
        st.metric(label=f"{info['name']} ({ticker})", value=f"${price:,.2f}")
    idx += 1

st.markdown("---")

# --- CALCULADORA DE ALOCAÇÃO ---
st.header("Calculadora de Alocação")
total_investment = st.number_input(
    "Quanto você deseja investir no total (em USD)?",
    min_value=0.0,
    value=1000.0,
    step=100.0,
    format="%.2f"
)

if total_investment > 0:
    results = []
    for ticker, info in portfolio.items():
        target_usd = total_investment * info['allocation']
        current_price = info.get('price', 0)
        
        if current_price > 0:
            amount_of_coin = target_usd / current_price
        else:
            amount_of_coin = 0

        results.append({
            "Cripto": info['name'],
            "Alocação (%)": f"{info['allocation'] * 100:.0f}%",
            "Valor a Alocar (USD)": target_usd,
            "Preço Atual (USD)": current_price,
            "Quantidade de Moeda a Comprar": amount_of_coin
        })

    st.subheader("Seu Plano de Alocação")
    
    # Converte para DataFrame para melhor formatação
    df = pd.DataFrame(results)
    
    # Formatando o DataFrame para exibição
    st.dataframe(df.style.format({
        "Valor a Alocar (USD)": "${:,.2f}",
        "Preço Atual (USD)": "${:,.2f}",
        "Quantidade de Moeda a Comprar": "{:.8f}" # Criptos precisam de 8 casas decimais
    }), use_container_width=True)

st.markdown("---")

# --- AVISO IMPORTANTE ---
st.warning(
    """
    **Aviso de Risco:** Esta ferramenta é apenas para fins educacionais e de cálculo. 
    Ela **não** constitui recomendação de investimento. Criptomoedas são ativos voláteis 
    e de alto risco. Faça sua própria pesquisa (DYOR) antes de investir.
    """
)