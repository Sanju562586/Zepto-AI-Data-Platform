# Module 1 — Data Pipeline

## Overview

This module implements an end-to-end data pipeline using book data from [books.toscrape.com](https://books.toscrape.com/).

The pipeline follows:

```text
Web Scraping
     ↓
Data Cleaning
     ↓
GBP → INR Conversion
     ↓
SQLite Database
     ↓
SQL Queries
     ↓
Pandas Analysis
```

The purpose of this module is to demonstrate a typical raw-to-relational data pipeline.

---

# 1. Data Source

The data is collected from:

**Website:** https://books.toscrape.com/

BooksToScrape is a public website specifically created for practicing web scraping.

No login, API key, or paid service is required.

### Scraping scope

This project scrapes all available books from at least three book categories:

* Travel
* Mystery
* Historical Fiction

Pagination is followed automatically for each category.

The script validates that the final scraped dataset contains **more than 70 books**.

---

# 2. Technologies Used

* Python
* Requests
* BeautifulSoup
* Pandas
* SQLite
* Python `sqlite3`
* CSV

---

# 3. Project Structure

```text
data_pipeline/
│
├── scrape_books.py
├── clean_books.py
├── convert_currency.py
├── create_database.py
├── insert_data.py
├── sql_queries.py
├── pandas_analysis.py
├── README.md
│
├── data/
│   ├── raw_books.csv
│   ├── cleaned_books.csv
│   └── books_converted.csv
│
├── outputs/
│   ├── query_1_result.csv
│   ├── query_2_result.csv
│   ├── query_3_result.csv
│   ├── query_4_result.csv
│   ├── query_5_result.csv
│   ├── query_6_result.csv
│   ├── sql_join_result.csv
│   ├── pandas_read_sql_query_1.csv
│   ├── pandas_read_sql_query_2.csv
│   ├── pandas_merge_join_result.csv
│   └── sql_vs_pandas_join_comparison.csv
│
└── database/
    └── books.db
```

---

# 4. Installation

Make sure Python 3 is installed.

Install the required Python packages:

```bash
pip install requests beautifulsoup4 pandas
```

SQLite is included with Python through the built-in `sqlite3` module, so no separate SQLite Python package is required.

---

# 5. Running the Pipeline

Run the files in the following order.

## Step 1 — Scrape the books

```bash
python scrape_books.py
```

This creates:

```text
data/raw_books.csv
```

The raw dataset contains:

* `title`
* `price`
* `star_rating`
* `availability`
* `category`

The scraper follows pagination automatically and verifies that more than 70 books have been collected.

---

## Step 2 — Clean the data

```bash
python clean_books.py
```

This creates:

```text
data/cleaned_books.csv
```

The following transformations are performed:

### Price

The `£` currency symbol is removed.

Example:

```text
£45.17 → 45.17
```

The resulting column is:

```text
price_gbp
```

and is stored as a floating-point value.

### Rating

The website provides ratings as text:

```text
One
Two
Three
Four
Five
```

These are converted to:

```text
1
2
3
4
5
```

and stored in:

```text
rating
```

### Availability

Availability text is converted to Boolean:

```text
In stock → True
```

The resulting column is:

```text
in_stock
```

SQLite later stores these Boolean values as:

```text
True  → 1
False → 0
```

### Handling parsing failures

For numeric parsing failures such as an invalid price:

1. The invalid value is converted to `NaN`.
2. The median of the valid values is calculated.
3. The missing value is replaced with the median.

For an invalid/unrecognized rating, the value cannot be reliably inferred, so the affected row is dropped.

Essential fields such as title and category are also required.

---

# 6. Currency Conversion

Run:

```bash
python convert_currency.py
```

This creates:

```text
data/books_converted.csv
```

The project uses the required fixed conversion rate:

> **1 GBP = 105.50 INR**

This is an artificial, project-defined baseline.

It is **not a live market exchange rate** and no currency API is used.

The conversion is:

```text
price_inr = price_gbp × 105.50
```

Example:

```text
£20.00 × 105.50 = ₹2110.00
```

The resulting column is:

```text
price_inr
```

Values are rounded to two decimal places.

---

# 7. Database Creation

Run:

```bash
python create_database.py
```

This creates:

```text
database/books.db
```

The database uses a normalized two-table relational schema.

## Categories table

```text
categories
-------------------------
category_id      INTEGER PRIMARY KEY
category_name    TEXT UNIQUE
```

## Books table

```text
books
-------------------------
book_id          INTEGER PRIMARY KEY
title            TEXT
price_gbp        REAL
price_inr        REAL
rating           INTEGER
in_stock         INTEGER
category_id      INTEGER FOREIGN KEY
```

The relationship is:

```text
categories
    │
    │ category_id
    ▼
 books.category_id
```

This avoids repeatedly storing the category name for every book.

The `books` table also contains constraints:

```text
rating must be between 1 and 5
in_stock must be 0 or 1
category_id must reference an existing category
```

---

# 8. Insert Data

Run:

```bash
python insert_data.py
```

This reads:

```text
data/books_converted.csv
```

and inserts the data into:

```text
database/books.db
```

The process is:

```text
CSV
 ↓
Extract unique categories
 ↓
Insert categories
 ↓
Get category IDs
 ↓
Map category names to IDs
 ↓
Insert books
```

The script also performs a foreign-key integrity check.

---

# 9. SQL Queries

Run:

```bash
python sql_queries.py
```

Six SQL queries are implemented.

### Query 1 — SELECT + WHERE

Find books priced above £30.

```sql
SELECT
    title,
    price_gbp,
    rating,
    in_stock
FROM books
WHERE price_gbp > 30
ORDER BY price_gbp DESC;
```

### Query 2 — ORDER BY + LIMIT

Find the 10 highest-rated books.

```sql
SELECT
    title,
    price_gbp,
    price_inr,
    rating
FROM books
ORDER BY rating DESC, price_gbp DESC
LIMIT 10;
```

### Query 3 — DISTINCT

Find all distinct ratings.

```sql
SELECT DISTINCT
    rating
FROM books
ORDER BY rating;
```

### Query 4 — BETWEEN

Find books priced between £20 and £40.

```sql
SELECT
    title,
    price_gbp,
    price_inr,
    rating
FROM books
WHERE price_gbp BETWEEN 20 AND 40
ORDER BY price_gbp;
```

### Query 5 — IN

Find books with ratings of 4 or 5.

```sql
SELECT
    title,
    rating,
    price_gbp,
    category_id
FROM books
WHERE rating IN (4, 5)
ORDER BY rating DESC, title;
```

### Query 6 — JOIN

Combine books with their category names.

```sql
SELECT
    b.title,
    b.price_gbp,
    b.price_inr,
    b.rating,
    b.in_stock,
    c.category_name
FROM books AS b
JOIN categories AS c
    ON b.category_id = c.category_id
ORDER BY b.rating DESC, b.title
LIMIT 10;
```

The SQL requirements demonstrated are:

* `SELECT`
* `WHERE`
* `ORDER BY`
* `LIMIT`
* `DISTINCT`
* `BETWEEN`
* `IN`
* `JOIN`

All query outputs are saved in the `outputs/` directory.

---

# 10. Pandas Analysis

Run:

```bash
python pandas_analysis.py
```

This demonstrates the integration between SQLite and pandas.

## `pd.read_sql()`

Two SQL query results are loaded directly into pandas using:

```python
pd.read_sql()
```

The results are saved as:

```text
outputs/pandas_read_sql_query_1.csv
outputs/pandas_read_sql_query_2.csv
```

---

# 11. Reproducing JOIN Using Pandas

The database tables are loaded into separate DataFrames:

```text
books_df
categories_df
```

The SQL JOIN is reproduced using:

```python
pd.merge(
    books_df,
    categories_df,
    on="category_id",
    how="inner"
)
```

The pandas result is then sorted and limited in the same way as the SQL query.

The pandas JOIN result is saved as:

```text
outputs/pandas_merge_join_result.csv
```

---

# 12. SQL JOIN vs Pandas JOIN

The SQL JOIN result is compared with the result generated using:

```python
pd.merge()
```

The comparison verifies that both approaches produce equivalent results.

The comparison output is saved as:

```text
outputs/sql_vs_pandas_join_comparison.csv
```

The script prints:

```text
YES - SQL JOIN and pandas.merge() produce identical results.
```

when the results match.

---

# 13. Complete Execution Order

Run the scripts in this order:

```bash
python scrape_books.py
python clean_books.py
python convert_currency.py
python create_database.py
python insert_data.py
python sql_queries.py
python pandas_analysis.py
```

The complete pipeline is:

```text
books.toscrape.com
        │
        ▼
scrape_books.py
        │
        ▼
raw_books.csv
        │
        ▼
clean_books.py
        │
        ▼
cleaned_books.csv
        │
        ▼
convert_currency.py
        │
        ▼
books_converted.csv
        │
        ▼
create_database.py
        │
        ▼
books.db
        │
        ▼
insert_data.py
        │
        ▼
Populated SQLite Database
        │
        ├───────────────┐
        ▼               ▼
sql_queries.py    pandas_analysis.py
        │               │
        ▼               ▼
SQL Results       Pandas Results
        │               │
        └───────┬───────┘
                ▼
        JOIN Comparison
```

---

# 14. Key Acceptance Criteria

This module satisfies the following requirements:

* [x] Uses `requests` for web scraping
* [x] Uses `BeautifulSoup` for HTML parsing
* [x] Scrapes at least 3 book categories
* [x] Scrapes more than 70 books
* [x] Captures title
* [x] Captures price
* [x] Captures star rating
* [x] Captures availability
* [x] Captures category
* [x] Converts GBP price to `float`
* [x] Converts text ratings to integers 1–5
* [x] Converts availability to Boolean
* [x] Handles numeric parsing failures using median imputation
* [x] Drops unrecoverable invalid rating rows
* [x] Uses fixed rate **1 GBP = 105.50 INR**
* [x] Creates normalized SQLite schema
* [x] Uses two related tables
* [x] Uses primary key and foreign key
* [x] Inserts cleaned data into SQLite
* [x] Executes at least 5 SQL queries
* [x] Demonstrates `SELECT`
* [x] Demonstrates `WHERE`
* [x] Demonstrates `ORDER BY`
* [x] Demonstrates `LIMIT`
* [x] Demonstrates `DISTINCT`
* [x] Demonstrates `BETWEEN`
* [x] Demonstrates `IN`
* [x] Demonstrates `JOIN`
* [x] Uses `pd.read_sql()`
* [x] Uses `pd.merge()`
* [x] Compares SQL JOIN and pandas JOIN results

---

# 15. Notes

The data is scraped directly from the public BooksToScrape practice website.

The currency conversion is intentionally **not dynamic**. The required project-defined rate of **1 GBP = 105.50 INR** is used for every record.

No API key or external currency service is required.

The database can be regenerated from scratch by running the Python scripts in the documented order.
