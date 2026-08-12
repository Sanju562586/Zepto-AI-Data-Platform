import sqlite3 
import pandas as pd 
import os 

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
INPUT_FILE = BASE_DIR / "data" / "books_converted.csv" 
DATABASE_FILE = BASE_DIR / "database" / "books.db"

def insert_data():
    print("=" * 60) 
    print("INSERTING DATA INTO SQLITE DATABASE") 
    print("=" * 60)

    if not os.path.exists(INPUT_FILE):
        raise FileNotFoundError(
            f"Input file not found: {INPUT_FILE}\n"
            "Run convert_currency.py first."
        )

    if not os.path.exists(DATABASE_FILE):
        raise FileNotFoundError(
            f"Database file not found: {DATABASE_FILE}\n"
            "Run create_database.py first."
        )

    df = pd.read_csv(INPUT_FILE)
    print(f"\nRows loaded from CSV: {len(df)}")

    conn = sqlite3.connect(DATABASE_FILE)
    cursor = conn.cursor()

    cursor.execute("PRAGMA foreign_keys = ON;")

    categories = (
        df["category"]
        .drop_duplicates()
        .sort_values()
        .tolist()
    )

    for category in categories:

        query = """INSERT OR IGNORE INTO categories (category_name) VALUES (?);""", (category,)
        cursor.execute(*query)
        conn.commit()

    print(f"Unique categories found: {len(categories)}")

    cursor.execute(
        """
        SELECT category_id, category_name
        FROM categories;
        """
    )

    category_mapping = {
        category_name : category_id
        for category_id, category_name in cursor.fetchall()
    }
    print("\nCategory mapping:")
    for category_name, category_id in category_mapping.items():
        print(f"{category_name} -> {category_id}")

    df['category_id'] = df['category'].map(category_mapping)

    if df['category_id'].isnull().any():
        invalid_categories = (df.loc[
            df['category_id'].isnull(), 'category'
        ].unique().tolist())

        conn.close()

        raise ValueError(
            "Some categories could not be mapped"
            f"to category_id: {invalid_categories}"
        )

    df['category_id'] = df['category_id'].astype(int)

    book_records = df[
        [
            "title",
            "price_gbp",
            "price_inr",
            "rating",
            "in_stock",
            "category_id"
        ]
    ].copy()

    book_records['in_stock'] = book_records['in_stock'].astype(int)

    records = list(
        book_records.itertuples
        (index = False,
         name = None)
    )

    cursor.executemany(
        """
        INSERT INTO books (
            title,
            price_gbp,
            price_inr,
            rating,
            in_stock,
            category_id
        ) VALUES (?, ?, ?, ?, ?, ?);
        """, records
    )

    conn.commit()

    cursor.execute(
        "SELECT COUNT(*) FROM categories;"
    )

    category_count = cursor.fetchone()[0]

    cursor.execute( "SELECT COUNT(*) FROM books;" )

    book_count = cursor.fetchone()[0]

    print("\n" + "=" * 60) 
    print("DATA INSERTION COMPLETED") 
    print("=" * 60) 
    print(f"Categories inserted : {category_count}") 
    print(f"Books inserted : {book_count}")

    print("\nSample records from books table:") 
    cursor.execute( """ SELECT book_id, title, price_gbp, price_inr, rating, in_stock, category_id FROM books LIMIT 5; """ )

    sample_records = cursor.fetchall() 
    for record in sample_records: 
        print(record)

    cursor.execute( "PRAGMA foreign_key_check;" ) 
    foreign_key_errors = cursor.fetchall() 

    if foreign_key_errors: 
        print("\nWARNING: Foreign-key errors found:") 
        for error in foreign_key_errors: 
            print(error) 
    else: 
        print("\nForeign-key integrity check: PASSED")

    conn.close() 
    print("\nDatabase connection closed.") 
    print("Data insertion completed successfully.")

if __name__ == "__main__": 
    insert_data()