import streamlit as st
import pandas as pd
from scraper import scrape_all
from sentiment import score_headlines

st.set_page_config(page_title="Indian Stock Sentiment Analyzer", layout="wide")

st.title("📈 Indian Stock Sentiment Analyzer")
st.caption("Live news sentiment vs NSE stock price movement — TCS, Infosys, Reliance")

st.sidebar.header("Controls")
if st.sidebar.button("🔄 Refresh Live Data"):
    with st.spinner("Scraping latest headlines..."):
        df = scrape_all()
        df = score_headlines(df)
    st.success(f"Fetched {len(df)} fresh headlines!")

try:
    df_news = pd.read_csv("data/scored_headlines.csv")
except FileNotFoundError:
    st.warning("No data yet — click 'Refresh Live Data' in the sidebar first.")
    st.stop()

# Top metrics row
col1, col2, col3 = st.columns(3)
for col, company in zip([col1, col2, col3], ["TCS", "Infosys", "Reliance"]):
    df_c = df_news[df_news['company'] == company]
    if len(df_c) > 0:
        avg   = df_c['sentiment_score'].mean()
        mood  = df_c['sentiment_label'].mode()[0]
        emoji = "🟢" if mood == "Positive" else "🔴" if mood == "Negative" else "🟡"
        col.metric(label=company, value=f"{avg:.3f}", delta=f"{emoji} {mood}")

st.divider()

# Headlines table
st.subheader("📰 Latest Headlines")
company_filter = st.selectbox("Filter by company", ["All", "TCS", "Infosys", "Reliance"])
df_display = df_news if company_filter == "All" else df_news[df_news['company'] == company_filter]

def color_sentiment(val):
    if val == "Positive": return "color: green"
    if val == "Negative": return "color: red"
    return "color: orange"

st.dataframe(
    df_display[['company', 'headline', 'sentiment_score', 'sentiment_label', 'date']]
    .style.map(color_sentiment, subset=['sentiment_label']),
    use_container_width=True
)

st.divider()

# Correlation chart
st.subheader("📊 Sentiment vs Price Correlation")
try:
    st.image("data/sentiment_vs_price.png", use_container_width=True)
except:
    st.info("Run correlation.py first to generate the chart — python correlation.py")