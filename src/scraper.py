"""
Task 1: Web Scraping from Google Play Store
Collects reviews for CBE, Bank of Abyssinia, and Dashen Bank
"""

from google_play_scraper import reviews, Sort
import pandas as pd
import time
from datetime import datetime

def scrape_bank_reviews(app_id, bank_name, count=500, sleep_seconds=2):
    """
    Scrape reviews for a single bank
    
    Args:
        app_id: Google Play app ID
        bank_name: Name of the bank
        count: Number of reviews to scrape
        sleep_seconds: Delay to avoid rate limiting
    
    Returns:
        DataFrame with reviews
    """
    print(f"[{datetime.now().strftime('%H:%M:%S')}] Scraping {bank_name}...")
    
    try:
        # Scrape using google-play-scraper
        result, continuation_token = reviews(
            app_id,
            lang='en',
            country='us',
            sort=Sort.NEWEST,
            count=count,
            filter_score_with=None
        )
        
        if not result:
            print(f"⚠️ No reviews found for {bank_name}")
            return pd.DataFrame()
        
        # Convert to DataFrame
        df = pd.DataFrame(result)
        
        # Select and rename columns
        df = df[['content', 'score', 'at']]
        df.columns = ['review', 'rating', 'date']
        
        # Add metadata
        df['bank'] = bank_name
        df['source'] = 'Google Play'
        
        print(f"✅ Scraped {len(df)} reviews for {bank_name}")
        
        # Be respectful to the API
        time.sleep(sleep_seconds)
        
        return df
        
    except Exception as e:
        print(f"❌ Error scraping {bank_name}: {str(e)}")
        return pd.DataFrame()

def scrape_all_banks():
    """
    Scrape all three Ethiopian banks
    """
    # App IDs from Google Play Store (verified)
    apps = {
        'Commercial Bank of Ethiopia (CBE)': 'com.cbe.mobile',
        'Bank of Abyssinia (BOA)': 'com.bankofabyssinia.boa.mobile',
        'Dashen Bank': 'com.dashen.amole'
    }
    
    all_reviews = []
    
    print("="*50)
    print("STARTING WEB SCRAPING")
    print("="*50)
    
    for bank_name, app_id in apps.items():
        df = scrape_bank_reviews(app_id, bank_name, count=500)
        if not df.empty:
            all_reviews.append(df)
    
    if all_reviews:
        combined_df = pd.concat(all_reviews, ignore_index=True)
        print("\n" + "="*50)
        print("SCRAPING SUMMARY")
        print("="*50)
        print(f"Total reviews collected: {len(combined_df)}")
        print(f"\nPer bank breakdown:")
        print(combined_df['bank'].value_counts())
        return combined_df
    else:
        print("❌ Failed to scrape any reviews")
        return pd.DataFrame()

if __name__ == "__main__":
    df = scrape_all_banks()
    if not df.empty:
        df.to_csv('data/raw_reviews.csv', index=False)
        print("\n💾 Raw data saved to data/raw_reviews.csv")