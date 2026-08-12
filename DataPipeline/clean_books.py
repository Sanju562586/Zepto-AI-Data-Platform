import pandas as pd
import os

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
INPUT_FILE = BASE_DIR / "data" / "raw_books.csv" 
OUTPUT_FILE = BASE_DIR / "data" / "cleaned_books.csv"

RATING_MAP = {
    "One": 1,
    "Two": 2,
    "Three": 3,
    "Four": 4,
    "Five": 5
}

def clean_price(df):
    if not os.path.exists(INPUT_FILE):
        raise FileNotFoundError(f"Input file '{INPUT_FILE}' not found.")

    df["price_gbp"] = (
        df['price'].astype(str).str.replace(r"[^\d.]", "", regex=True).str.strip()
    )
    
    df['price_gbp'] = pd.to_numeric(
        df['price_gbp'], errors='coerce'
    )

    median_price = df['price_gbp'].median()

    df['price_gbp'] = df['price_gbp'].fillna(median_price)

    return df

def clean_rating(df):
    df['rating'] = df['star_rating'].map(RATING_MAP)
    return df

def clean_availability(df):
    df['in_stock'] = (
        df['availability'].astype(str).str.strip().str.lower().str.contains('in stock', na=False)
    )

    return df

def handle_invalid_rows(df):
    before = len(df)

    df = df.dropna(
        subset = ['title', 'category', 'rating']
    )

    after = len(df)

    dropped = before - after

    print(f"Rows before validation; {before}")
    print(f"Rows dropped : {dropped}")
    print(f"Rows after validation: {after}")

    return df

def main():
    print("=" * 60) 
    print("BOOK DATA CLEANING") 
    print("=" * 60) 

    # Check that the input file exists 
    if not os.path.exists(INPUT_FILE): 
        raise FileNotFoundError( f"Input file not found: {INPUT_FILE}\n" "Run scrape_books.py first." ) 

    # Load raw scraped data 
    df = pd.read_csv(INPUT_FILE) 
    print(f"\nRaw rows loaded: {len(df)}") 

    # Keep a copy so we can compare before/after cleaning 
    original_columns = df.columns.tolist() 
    print("\nOriginal columns:") 
    print(original_columns)

    df = clean_price(df)
    df = clean_rating(df)
    df = clean_availability(df)
    df = handle_invalid_rows(df)

    df = df[
        [
            "title",
            "price_gbp",
            "rating",
            "in_stock",
            "category"
        ]
    ]

    df["price_gbp"] = df["price_gbp"].astype(float) 
    df["rating"] = df["rating"].astype(int) 
    df["in_stock"] = df["in_stock"].astype(bool)

    os.makedirs(
        os.path.dirname(OUTPUT_FILE),
        exist_ok = True
    )

    df.to_csv(
        OUTPUT_FILE,
        index = False
    )

    print("\n" + "=" * 60) 
    print("CLEANING COMPLETED") 
    print("=" * 60) 

    print(f"Cleaned rows : {len(df)}") 
    print(f"Output file : {OUTPUT_FILE}") 

    print("\nFinal columns:") 
    print(df.columns.tolist()) 

    print("\nData types:") 
    print(df.dtypes) 

    print("\nMissing values:") 
    print(df.isnull().sum()) 

    print("\nFirst 5 cleaned rows:") 
    print(df.head()) 

    print("\nRating distribution:") 
    print(df["rating"].value_counts().sort_index())

    print("\nStock distribution:") 
    print(df["in_stock"].value_counts()) 
    print("\nCleaning requirement satisfied.")

if __name__ == "__main__":
    main()