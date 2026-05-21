"""
Task 3: PostgreSQL Database - FIXED VERSION
"""

import pandas as pd
from sqlalchemy import create_engine, text

# Database connection settings
DB_NAME = "bank_reviews"
DB_USER = "postgres"
DB_PASSWORD = "1234567890"
DB_HOST = "localhost"
DB_PORT = "5432"

print("="*50)
print("TASK 3: POSTGRESQL DATABASE (FIXED)")
print("="*50)

# Load the correct file (your DistilBERT results)
df = pd.read_csv('data/reviews_with_sentiment_distilbert.csv')
print(f"✅ Loaded {len(df)} reviews from CSV")
print(f"   Columns: {list(df.columns)}")

# Connect to database
engine = create_engine(
    f'postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}')

# Clear existing tables (start fresh)
with engine.connect() as conn:
    conn.execute(text("DROP TABLE IF EXISTS reviews"))
    conn.execute(text("DROP TABLE IF EXISTS banks"))
    conn.commit()
print("✅ Cleared existing tables")

# Create tables
create_tables_sql = """
CREATE TABLE banks (
    bank_id SERIAL PRIMARY KEY,
    bank_name VARCHAR(100) NOT NULL UNIQUE,
    app_name VARCHAR(100)
);

CREATE TABLE reviews (
    review_id SERIAL PRIMARY KEY,
    bank_id INTEGER REFERENCES banks(bank_id),
    review_text TEXT NOT NULL,
    rating INTEGER CHECK (rating >= 1 AND rating <= 5),
    review_date DATE NOT NULL,
    sentiment_label VARCHAR(10),
    sentiment_score DECIMAL(4,3),
    source VARCHAR(50) DEFAULT 'Google Play'
);
"""

with engine.connect() as conn:
    for statement in create_tables_sql.split(';'):
        if statement.strip():
            conn.execute(text(statement))
    conn.commit()
print("✅ Tables created")

# Insert banks
banks = pd.DataFrame([
    {'bank_name': 'CBE', 'app_name': 'Commercial Bank of Ethiopia Mobile'},
    {'bank_name': 'BOA', 'app_name': 'Bank of Abyssinia Mobile'},
    {'bank_name': 'Dashen', 'app_name': 'Dashen Bank Mobile'}
])
banks.to_sql('banks', engine, if_exists='append', index=False)
print("✅ Banks inserted")

# Get bank IDs
bank_ids = pd.read_sql("SELECT bank_id, bank_name FROM banks", engine)

# Prepare reviews for insertion
df_with_id = df.merge(bank_ids, left_on='bank', right_on='bank_name')
df_with_id = df_with_id.rename(columns={
    'review': 'review_text',
    'date': 'review_date',
    'sentiment_label': 'sentiment_label'
})

# Insert reviews
reviews_to_insert = df_with_id[['bank_id', 'review_text', 'rating',
                                'review_date', 'sentiment_label', 'sentiment_score', 'source']]
reviews_to_insert.to_sql('reviews', engine, if_exists='append', index=False)
print(f"✅ Inserted {len(reviews_to_insert)} reviews")

# Verify
print("\n" + "="*50)
print("VERIFICATION")
print("="*50)

result = pd.read_sql("""
    SELECT b.bank_name, COUNT(r.review_id) as review_count
    FROM banks b
    LEFT JOIN reviews r ON b.bank_id = r.bank_id
    GROUP BY b.bank_name
""", engine)
print("\n📊 Reviews per bank:")
print(result)

result = pd.read_sql("SELECT COUNT(*) as total FROM reviews", engine)
print(f"\n✅ Total reviews in database: {result.iloc[0, 0]}")

print("\n✅ TASK 3 COMPLETE!")
