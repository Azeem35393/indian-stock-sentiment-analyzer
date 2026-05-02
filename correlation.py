import pandas as pd
import yfinance as yf
import matplotlib.pyplot as plt
import numpy as np
from scipy.stats import pearsonr

TICKERS = {
    "TCS":      "TCS.NS",
    "Infosys":  "INFY.NS",
    "Reliance": "RELIANCE.NS"
}

def fetch_prices(company, period="1mo"):
    ticker = TICKERS[company]
    df = yf.Ticker(ticker).history(period=period)
    df = df[['Close']].copy()
    df['pct_change'] = df['Close'].pct_change() * 100
    df['date'] = pd.to_datetime(df.index).strftime("%Y-%m-%d")
    return df.reset_index(drop=True)

def run_correlation():
    df_news = pd.read_csv("data/scored_headlines.csv")

    df_daily = df_news.groupby(['company', 'date'])['sentiment_score'].mean().reset_index()
    df_daily.columns = ['company', 'date', 'avg_sentiment']

    results = []
    colors = {"TCS": "#0077B6", "Infosys": "#2D6A4F", "Reliance": "#D62828"}

    fig, axes = plt.subplots(1, 3, figsize=(18, 5))
    fig.suptitle("News Sentiment vs Stock Price Change — Indian Markets", fontsize=14, fontweight='bold')

    for i, company in enumerate(["TCS", "Infosys", "Reliance"]):
        print(f"Fetching prices for {company}...")
        df_price = fetch_prices(company).dropna()
        df_sent  = df_daily[df_daily['company'] == company]

        merged = pd.merge(df_price, df_sent, on='date', how='inner')
        ax = axes[i]

        if len(merged) >= 3:
            corr, pvalue = pearsonr(merged['avg_sentiment'], merged['pct_change'])
            print(f"{company}: correlation = {corr:.3f}")

            ax.scatter(merged['avg_sentiment'], merged['pct_change'],
                      color=colors[company], alpha=0.7, s=80)

            z = np.polyfit(merged['avg_sentiment'], merged['pct_change'], 1)
            p = np.poly1d(z)
            x_line = np.linspace(merged['avg_sentiment'].min(), merged['avg_sentiment'].max(), 100)
            ax.plot(x_line, p(x_line), color=colors[company], linestyle='--', alpha=0.5)

            ax.set_title(f"{company}\nCorrelation: {corr:.3f}", fontsize=11)
            results.append({"company": company, "correlation": round(corr, 3)})
        else:
            ax.set_title(f"{company}\nNot enough data", fontsize=11)
            results.append({"company": company, "correlation": "N/A"})

        ax.set_xlabel("Avg Sentiment Score")
        ax.set_ylabel("Price Change (%)")
        ax.axhline(0, color='gray', linewidth=0.5, linestyle=':')
        ax.axvline(0, color='gray', linewidth=0.5, linestyle=':')

    plt.tight_layout()
    plt.savefig("data/sentiment_vs_price.png", dpi=150, bbox_inches='tight')
    plt.show()
    print("\nChart saved to data/sentiment_vs_price.png")
    return results

if __name__ == "__main__":
    results = run_correlation()
    print(results)