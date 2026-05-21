"""
Task 3: PostgreSQL Database Setup and Data Loading
"""

import pandas as pd
from sqlalchemy import create_engine, text

# Database connection settings
DB_NAME = "bank_reviews"
DB_USER = "postgres"
DB_PASSWORD = "1234567890"  # Change this to your PostgreSQL password
DB_HOST = "localhost"
DB_PORT = "5432"

print("="*50)
print("TASK 3: POSTGRESQL DATABASE")
print("="*50)

# Step 1: Create connection
try:
    # Connect to default postgres database first
    engine_default = create_engine(f'postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/postgres')
    
    # Create database if it doesn't exist
    with engine_default.connect() as conn:
        conn.execute(text("COMMIT"))
        result = conn.execute(text(f"SELECT 1 FROM pg_database WHERE datname = '{DB_NAME}'"))
        exists = result.fetchone()
        
        if not exists:
            conn.execute(text(f"CREATE DATABASE {DB_NAME}"))
            print(f"✅ Database '{DB_NAME}' created")
        else:
            print(f"✅ Database '{DB_NAME}' already exists")
    
    engine_default.dispose()
    
except Exception as e:
    print(f"⚠️ Could not create database: {e}")
    print("Assuming database already exists...")

# Step 2: Connect to the database
engine = create_engine(f'postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}')

# Step 3: Create tables
create_tables_sql = """
-- Banks table
CREATE TABLE IF NOT EXISTS banks (
    bank_id SERIAL PRIMARY KEY,
    bank_name VARCHAR(100) NOT NULL UNIQUE,
    app_name VARCHAR(100)
);

-- Reviews table  
CREATE TABLE IF NOT EXISTS reviews (
    review_id SERIAL PRIMARY KEY,
    bank_id INTEGER REFERENCES banks(bank_id),
    review_text TEXT NOT NULL,
    rating INTEGER CHECK (rating >= 1 AND rating <= 5),
    review_date DATE NOT NULL,
    sentiment_label VARCHAR(10),
    sentiment_score DECIMAL(4,3),
    source VARCHAR(50) DEFAULT 'Google Play',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
"""

with engine.connect() as conn:
    for statement in create_tables_sql.split(';'):
        if statement.strip():
            conn.execute(text(statement))
    conn.commit()
    print("✅ Tables created successfully")

# Step 4: Load data from CSV
df = pd.read_csv('data/reviews_with_sentiment.csv')
print(f"📊 Loaded {len(df)} reviews from CSV")

# Step 5: Insert banks first
banks = pd.DataFrame([
    {'bank_name': 'CBE', 'app_name': 'Commercial Bank of Ethiopia Mobile'},
    {'bank_name': 'BOA', 'app_name': 'Bank of Abyssinia Mobile'},
    {'bank_name': 'Dashen', 'app_name': 'Dashen Bank Mobile'}
])

banks.to_sql('banks', engine, if_exists='replace', index=False)
print("✅ Banks table populated")

# Step 6: Get bank_id mapping
bank_ids = pd.read_sql("SELECT bank_id, bank_name FROM banks", engine)

# Step 7: Add bank_id to reviews
df_with_id = df.merge(bank_ids, left_on='bank', right_on='bank_name')
df_with_id = df_with_id.rename(columns={
    'review': 'review_text',
    'date': 'review_date',
    'sentiment': 'sentiment_label'
})

# Step 8: Insert reviews
reviews_to_insert = df_with_id[['bank_id', 'review_text', 'rating', 'review_date', 'sentiment_label', 'sentiment_score', 'source']]
reviews_to_insert.to_sql('reviews', engine, if_exists='replace', index=False)
print(f"✅ Inserted {len(reviews_to_insert)} reviews")

# Step 9: Verification queries
print("\n" + "="*50)
print("VERIFICATION QUERIES")
print("="*50)

with engine.connect() as conn:
    # Count reviews per bank
    result = conn.execute(text("""
        SELECT b.bank_name, COUNT(r.review_id) as review_count
        FROM banks b
        LEFT JOIN reviews r ON b.bank_id = r.bank_id
        GROUP BY b.bank_name
    """))
    print("\n📊 Reviews per bank:")
    for row in result:
        print(f"   {row[0]}: {row[1]} reviews")
    
    # Average rating per bank
    result = conn.execute(text("""
        SELECT b.bank_name, AVG(r.rating) as avg_rating
        FROM banks b
        LEFT JOIN reviews r ON b.bank_id = r.bank_id
        GROUP BY b.bank_name
    """))
    print("\n⭐ Average rating per bank:")
    for row in result:
        print(f"   {row[0]}: {float(row[1]):.2f}")
    
    # Check for nulls
    result = conn.execute(text("""
        SELECT 
            COUNT(*) as total,
            SUM(CASE WHEN review_text IS NULL THEN 1 ELSE 0 END) as null_reviews,
            SUM(CASE WHEN rating IS NULL THEN 1 ELSE 0 END) as null_ratings
        FROM reviews
    """))
    row = result.fetchone()
    print(f"\n✅ Data integrity:")
    print(f"   Total reviews: {row[0]}")
    print(f"   Null reviews: {row[1]}")
    print(f"   Null ratings: {row[2]}")

print("\n✅ Task 3 Complete! Database is ready.")