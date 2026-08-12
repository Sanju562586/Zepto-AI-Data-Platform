import pandas as pd
import os

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
INPUT_FILE = BASE_DIR / "data" / "cleaned_books.csv" 
OUTPUT_FILE = BASE_DIR / "data" / "books_converted.csv"

GBP_TO_INR_RATE = 105.50

def main():
    print("="*55)
    print("GBP TO INR CURRENCY CONVERSION")
    print("="*55)

    if not os.path.exists(INPUT_FILE):
        raise FileNotFoundError(
            f"Input file not found: {INPUT_FILE}\n"
            "Please run the previous steps to produce the required data."
        )

    df = pd.read_csv(INPUT_FILE)

    print(f"\nRows loaded: {len(df)}")

    df['price_gbp'] = pd.to_numeric(
        df['price_gbp'],
        errors = 'coerce'
    )

    df['price_inr'] = (
        df['price_gbp'] * GBP_TO_INR_RATE
    )

    df["price_inr"] = df["price_inr"].round(2)

    os.makedirs(
        os.path.dirname(OUTPUT_FILE),
        exist_ok = True
    )

    df.to_csv(OUTPUT_FILE, index=False)

    print("\nConversion completed successfully.") 
    print(f"Fixed conversion rate : 1 GBP = {GBP_TO_INR_RATE} INR") 
    print(f"Rows converted : {len(df)}") 
    print(f"Output file : {OUTPUT_FILE}") 

    print("\nSample converted data:") 
    print( df[["title", "price_gbp", "price_inr"]].head(10) ) 

    print("\nFinal columns:") 
    print(df.columns.tolist()) 

if __name__ == "__main__":
    main()