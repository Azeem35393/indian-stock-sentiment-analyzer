import pandas as pd
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

analyzer = SentimentIntensityAnalyzer()

def get_sentiment(headline):
    scores = analyzer.polarity_scores(headline)
    compound = scores['compound']
    if compound >= 0.05:
        label = "Positive"
    elif compound <= -0.05:
        label = "Negative"
    else:
        label = "Neutral"
    return compound, label

def score_headlines(df):
    df['sentiment_score'], df['sentiment_label'] = zip(
        *df['headline'].apply(get_sentiment)
    )
    df.to_csv("data/scored_headlines.csv", index=False)
    print("Sentiment scoring complete!")
    print(df['sentiment_label'].value_counts())
    return df

if __name__ == "__main__":
    df = pd.read_csv("data/scraped_headlines.csv")
    df = score_headlines(df)
    print(df.head())