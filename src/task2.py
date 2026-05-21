import pandas as pd
import matplotlib.pyplot as plt
from transformers import pipeline

print("="*50)
print("TASK 2: SENTIMENT ANALYSIS WITH DISTILBERT")
print("="*50)

# Load data
df = pd.read_csv('data/cleaned_reviews.csv')
print(f"\n✅ Loaded {len(df)} reviews")

# Load DistilBERT (REQUIRED by assignment)
print("\nLoading DistilBERT model...")
classifier = pipeline("sentiment-analysis",
                      model="distilbert-base-uncased-finetuned-sst-2-english")
print("✅ Model loaded")

# Analyze sentiment with DistilBERT


def get_sentiment_distilbert(text):
    try:
        result = classifier(text[:512])[0]
        label = result['label'].lower()
        score = result['score']
        return label, score
    except:
        return 'neutral', 0.5


print("\nAnalyzing reviews with DistilBERT...")
df['sentiment_label'], df['sentiment_score'] = zip(
    *df['review'].apply(get_sentiment_distilbert))

# Show results
print("\n📊 SENTIMENT DISTRIBUTION (DistilBERT):")
print(df['sentiment_label'].value_counts())

print("\n📊 SENTIMENT BY BANK (DistilBERT):")
sentiment_by_bank = pd.crosstab(df['bank'], df['sentiment_label'])
print(sentiment_by_bank)

# Create and save plot
sentiment_by_bank.plot(kind='bar', stacked=True,
                       color=['green', 'gray', 'red'])
plt.title('Sentiment Distribution by Bank (DistilBERT)')
plt.xlabel('Bank')
plt.ylabel('Number of Reviews')
plt.tight_layout()
plt.savefig('sentiment_plot_distilbert.png')
print("\n✅ Plot saved as sentiment_plot_distilbert.png")

# Save results
df.to_csv('data/reviews_with_sentiment_distilbert.csv', index=False)
print("✅ Saved to data/reviews_with_sentiment_distilbert.csv")

# Summary by bank
print("\n" + "="*50)
print("SUMMARY BY BANK")
print("="*50)
for bank in df['bank'].unique():
    bank_df = df[df['bank'] == bank]
    print(f"\n{bank}:")
    print(f"   Reviews: {len(bank_df)}")
    print(
        f"   Positive (DistilBERT): {len(bank_df[bank_df['sentiment_label'] == 'positive'])}")
    print(
        f"   Negative (DistilBERT): {len(bank_df[bank_df['sentiment_label'] == 'negative'])}")
