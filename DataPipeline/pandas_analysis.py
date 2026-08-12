import sqlite3
import pandas as pd
import os

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATABASE_FILE = BASE_DIR / "database" / "books.db"
OUTPUT_DIR = BASE_DIR / "outputs"

def main():
    print("=" * 70)
    print("PANDAS SQL ANALYSIS")
    print("=" * 70)

    if not os.path.exists(DATABASE_FILE):
        raise FileNotFoundError(
            f"Database not found: {DATABASE_FILE}\n"
            "Run create_database.py first."
        )

    os.makedirs(OUTPUT_DIR, exist_ok=True)

    conn = sqlite3.connect(DATABASE_FILE)

    query_1 = """
        SELECT title, price_gbp, price_inr, rating
        FROM books
        WHERE price_gbp > 30
        ORDER BY price_gbp DESC
        LIMIT 10; """
    df_query1 = pd.read_sql(query_1, conn)

    print("Pandas result: ")
    print(f"Query: {query_1}")
    print(f"Result: {df_query1.to_string(index=False)}")

    df_query1.to_csv(
        os.path.join(OUTPUT_DIR, "pandas_query1_results.csv"),
        index=False
    )

    query_2 = """
        SELECT title, rating, in_stock
        FROM books
        WHERE rating IN (4, 5)
        ORDER BY rating DESC, title
        LIMIT 10; """
    df_query2 = pd.read_sql(query_2, conn)

    print("Pandas result: ")
    print(f"Query: {query_2}")
    print(f"Result: {df_query2.to_string(index=False)}")

    df_query2.to_csv(
        os.path.join(OUTPUT_DIR, "pandas_query2_results.csv"),
        index=False
    )


    books_df = pd.read_sql(
        """
        SELECT book_id, title, price_gbp, price_inr, rating, in_stock, category_id
        FROM books;
        """,
        conn
    )

    categories_df = pd.read_sql(
        """
        SELECT category_id, category_name
        FROM categories;
        """,
        conn
    )

    print(f"\nBooks DataFrame shape      : {books_df.shape}")
    print(f"Categories DataFrame shape: {categories_df.shape}")

    pandas_join_df = pd.merge(
        books_df, categories_df,
        on='category_id', how='inner'
    )

    pandas_join_df = pandas_join_df.sort_values(
        by=['rating', 'title'],
        ascending=[False, True]
    ).head(10).reset_index(drop=True)

    pandas_join_df = pandas_join_df[
        [
            "title",
            "price_gbp",
            "price_inr",
            "rating",
            "in_stock",
            "category_name"
        ]
    ]

    print(pandas_join_df.to_string(index=False))

    pandas_join_df.to_csv(
        os.path.join(
            OUTPUT_DIR,
            "pandas_merge_join_result.csv"
        ),
        index=False
    )



    sql_join_query = """
        SELECT b.title, b.price_gbp, b.price_inr, b.rating, b.in_stock, c.category_name
        FROM books AS b
        JOIN categories AS c
            ON b.category_id = c.category_id
        ORDER BY b.rating DESC, b.title
        LIMIT 10; """

    sql_join_df = pd.read_sql(
        sql_join_query, conn
    )

    # Reset index for comparison
    sql_join_df = sql_join_df.reset_index(drop=True)

    sql_join_df = sql_join_df[
        [
            "title",
            "price_gbp",
            "price_inr",
            "rating",
            "in_stock",
            "category_name"
        ]
    ]

    pandas_join_df = pandas_join_df[
        [
            "title",
            "price_gbp",
            "price_inr",
            "rating",
            "in_stock",
            "category_name"
        ]
    ]

    joins_are_equal = sql_join_df.equals(
        pandas_join_df
    )

    print("\nSQL JOIN result:")
    print(sql_join_df.to_string(index=False))

    print("\nPandas pd.merge() result:")
    print(pandas_join_df.to_string(index=False))

    if joins_are_equal:
        print("YES - SQL JOIN and pandas.merge() produce identical results.")
    else:
        print("NO - The results are different.")

    comparison_df = pd.DataFrame(
        {
            "sql_join_result": [
                sql_join_df.to_string(index=False)
            ],
            "pandas_merge_result": [
                pandas_join_df.to_string(index=False)
            ]
        }
    )

    comparison_df.to_csv(
        os.path.join(
            OUTPUT_DIR,
            "sql_vs_pandas_join_comparison.csv"
        ),
        index=False
    )

    conn.close()

    print("\n" + "=" * 70)
    print("PANDAS ANALYSIS COMPLETED")
    print("=" * 70)


if __name__ == "__main__":
    main()