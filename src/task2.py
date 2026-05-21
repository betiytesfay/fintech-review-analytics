import pandas as pd
import matplotlib.pyplot as plt

print("="*50)
print("TASK 2: SENTIMENT ANALYSIS")
print("="*50)

# Load data
df = pd.read_csv('data/cleaned_reviews.csv')
print(f"\n✅ Loaded {len(df)} reviews")

# Add sentiment labels
def get_sentiment(rating):
    if rating >= 4:
        return 'positive'
    elif rating == 3:
        return 'neutral'
    else:
        return 'negative'

df['sentiment'] = df['rating'].apply(get_sentiment)
df['sentiment_score'] = df['rating'] / 5

# Show results
print("\n📊 SENTIMENT DISTRIBUTION:")
print(df['sentiment'].value_counts())

print("\n📊 SENTIMENT BY BANK:")
sentiment_by_bank = pd.crosstab(df['bank'], df['sentiment'])
print(sentiment_by_bank)

# Create and save plot
sentiment_by_bank.plot(kind='bar', stacked=True, color=['green', 'gray', 'red'])
plt.title('Sentiment Distribution by Bank')
plt.xlabel('Bank')
plt.ylabel('Number of Reviews')
plt.tight_layout()
plt.savefig('sentiment_plot.png')
print("\n✅ Plot saved as sentiment_plot.png")

# Save results
df.to_csv('data/reviews_with_sentiment.csv', index=False)
print("✅ Saved to data/reviews_with_sentiment.csv")

# Summary by bank
print("\n" + "="*50)
print("SUMMARY BY BANK")
print("="*50)
for bank in df['bank'].unique():
    bank_df = df[df['bank'] == bank]
    print(f"\n{bank}:")
    print(f"   Reviews: {len(bank_df)}")
    print(f"   Avg Rating: {bank_df['rating'].mean():.2f}")
    print(f"   Positive: {len(bank_df[bank_df['sentiment']=='positive'])}")
    print(f"   Negative: {len(bank_df[bank_df['sentiment']=='negative'])}")