import pandas as pd
import matplotlib.pyplot as plt

# Load your DistilBERT results
df = pd.read_csv('data/reviews_with_sentiment_distilbert.csv')

print("Creating all 3 required plots...")

# PLOT 1: Sentiment Distribution by Bank (Stacked Bar Chart)
plt.figure(figsize=(10, 6))
sentiment_by_bank = pd.crosstab(df['bank'], df['sentiment_label'])
sentiment_by_bank.plot(kind='bar', stacked=True, color=['red', 'green'])
plt.title('Sentiment Distribution by Bank (DistilBERT)', fontsize=14)
plt.xlabel('Bank')
plt.ylabel('Number of Reviews')
plt.legend(title='Sentiment')
plt.tight_layout()
plt.savefig('plot1_sentiment_by_bank.png', dpi=150)
print("✅ Plot 1 saved: plot1_sentiment_by_bank.png")

# PLOT 2: Rating Distribution (Histogram)
plt.figure(figsize=(10, 6))
for bank in df['bank'].unique():
    bank_data = df[df['bank'] == bank]['rating']
    plt.hist(bank_data, alpha=0.5, label=bank, bins=5)
plt.title('Rating Distribution by Bank', fontsize=14)
plt.xlabel('Rating (1-5 Stars)')
plt.ylabel('Number of Reviews')
plt.legend()
plt.tight_layout()
plt.savefig('plot2_rating_distribution.png', dpi=150)
print("✅ Plot 2 saved: plot2_rating_distribution.png")

# PLOT 3: Sentiment Comparison (Pie Chart or Bar)
plt.figure(figsize=(8, 8))
df['sentiment_label'].value_counts().plot(
    kind='pie', autopct='%1.1f%%', colors=['red', 'green'])
plt.title('Overall Sentiment Distribution (DistilBERT)', fontsize=14)
plt.ylabel('')
plt.tight_layout()
plt.savefig('plot3_sentiment_pie.png', dpi=150)
print("✅ Plot 3 saved: plot3_sentiment_pie.png")

print("\n✅ ALL 3 PLOTS SAVED!")
print("   - plot1_sentiment_by_bank.png")
print("   - plot2_rating_distribution.png")
print("   - plot3_sentiment_pie.png")
