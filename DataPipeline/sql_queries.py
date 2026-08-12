import sqlite3
import pandas as pd
import os

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATABASE_FILE = BASE_DIR / "database" / "books.db"
OUTPUT_DIR = BASE_DIR / "outputs"

def execute_query(connection, query_number, description, query):
    print(f"\nQUERY {query_number}: {description}")


    # Execute query using pandas
    df = pd.read_sql(query, connection)

    output_file = os.path.join(OUTPUT_DIR, f"query_{query_number}_results.csv")
    df.to_csv(output_file, index=False)

    print(f"Saved to: {output_file}")
    return df

def main():
    print("=" * 66)
    print("SQL QUERY ANALYSIS")
    print("=" * 66)

    if not os.path.exists(DATABASE_FILE):
        raise FileNotFoundError(
            f"Database file not found: {DATABASE_FILE}\n"
            "Run create_database.py first."
        )
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    conn = sqlite3.connect(DATABASE_FILE)
    conn.execute("PRAGMA foreign_keys = ON;")


    query_1 = """
        SELECT title, price_gbp, rating, in_stock
        FROM books
        WHERE price_gbp > 30
        ORDER BY price_gbp DESC; """
    execute_query(
        conn, 1,
        "Books priced above £30",
        query_1
    )

    query_2 = """
        SELECT title, price_gbp, price_inr, rating
        FROM books
        ORDER BY rating DESC, price_gbp DESC
        LIMIT 10; """
    execute_query(
        conn, 2,
        "Top 10 highest-rated books",
        query_2
    )

    query_3 = """
        SELECT DISTINCT rating
        FROM books
        ORDER BY rating; """
    execute_query(
        conn, 3,
        "Distinct book ratings",
        query_3
    )

    query_4 = """
        SELECT title, price_gbp, price_inr, rating
        FROM books
        WHERE price_gbp BETWEEN 20 AND 40
        ORDER BY price_gbp; """
    execute_query(
        conn, 4,
        "Books priced between £20 and £40",
        query_4
    )

    query_5 = """
        SELECT title, rating, price_gbp, category_id
        FROM books
        WHERE rating IN (4, 5)
        ORDER BY rating DESC, title;
    """
    execute_query(
        conn, 5,
        "Books with ratings of 4 or 5",
        query_5
    )

    query_6 = """
        SELECT b.title, b.price_gbp, b.price_inr, b.rating, b.in_stock, c.category_name
        FROM books AS b
        JOIN categories AS c
            ON b.category_id = c.category_id
        ORDER BY b.rating DESC, b.title
        LIMIT 10; """
    join_df = execute_query(
        conn, 6,
        "Top 10 highest-rated books with their categories",
        query_6
    )


    join_output_file = os.path.join(
        OUTPUT_DIR,
        "sql_join_result.csv"
    )
    join_df.to_csv(
        join_output_file,
        index=False
    )
    print(
        f"\nJOIN result saved to: {join_output_file}"
    )

    conn.close()

    print("\n" + "=" * 70)
    print("SQL ANALYSIS COMPLETED")
    print("=" * 70)

    print("\nDemonstrated required SQL queries and saved their results in CSV files.")
    print("\nAll query results have been saved in:")
    print(f"  {OUTPUT_DIR}/")

if __name__ == "__main__":
    main()