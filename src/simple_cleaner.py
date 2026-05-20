import pandas as pd
import re

print("Loading raw data...")
df = pd.read_csv('data/raw_reviews.csv')
print(f"Loaded {len(df)} reviews")

df_clean = df.copy()

# SKIP duplicate removal - keep all reviews
# Just remove COMPLETE duplicates (exact same everything)
before = len(df_clean)
df_clean = df_clean.drop_duplicates()  # This only removes exact duplicates
print(f"Removed {before - len(df_clean)} exact duplicates")

# Remove missing values
before = len(df_clean)
df_clean = df_clean.dropna(subset=['review', 'rating'])
print(f"Removed {before - len(df_clean)} missing values")

# Clean text
def clean_text(text):
    text = str(text).lower()
    text = re.sub(r'[^a-z\s]', ' ', text)
    text = re.sub(r'\s+', ' ', text)
    return text.strip()

df_clean['review'] = df_clean['review'].apply(clean_text)

# Fix dates
df_clean['date'] = pd.to_datetime(df_clean['date']).dt.strftime('%Y-%m-%d')

# Fix ratings
df_clean['rating'] = df_clean['rating'].astype(int)

# Save
df_clean.to_csv('data/cleaned_reviews.csv', index=False)

print(f"\n✅ DONE! Saved {len(df_clean)} reviews to data/cleaned_reviews.csv")
print(f"\nReviews per bank:")
print(df_clean['bank'].value_counts())