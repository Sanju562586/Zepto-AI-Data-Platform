import sqlite3
import os

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATABASE_FILE = BASE_DIR / 'database' / 'books.db'

def create_database():
    print("=" * 60) 
    print("CREATING SQLITE DATABASE") 
    print("=" * 60)

    os.makedirs(
        os.path.dirname(DATABASE_FILE),
        exist_ok = True
    )

    conn = sqlite3.connect(DATABASE_FILE)
    cursor = conn.cursor()

    cursor.execute("PRAGMA foreign_keys = ON;")

    cursor.execute(
        '''CREATE TABLE IF NOT EXISTS categories (
            category_id INTEGER PRIMARY KEY AUTOINCREMENT,
            category_name TEXT NOT NULL UNIQUE
        );
        '''
    )

    cursor.execute( 
        """ 
        CREATE TABLE IF NOT EXISTS books (
            book_id INTEGER PRIMARY KEY AUTOINCREMENT, 
            title TEXT NOT NULL, 
            price_gbp REAL NOT NULL, 
            price_inr REAL NOT NULL, 
            rating INTEGER NOT NULL, 
            in_stock INTEGER NOT NULL, 
            category_id INTEGER NOT NULL, 
            FOREIGN KEY (category_id) 
                REFERENCES categories(category_id), 
            
            CHECK (rating BETWEEN 1 AND 5), 
            CHECK (in_stock IN (0, 1)) );
        """ 
    )

    conn.commit()

    print("\nDatabase created successfully.") 
    print(f"Database file: {DATABASE_FILE}") 
    print("\nTables created:")

    cursor.execute(
        """
        SELECT name
        FROM sqlite_master
        WHERE type = 'table'
        ORDER BY name;
        """
    )

    tables = cursor.fetchall()

    for table in tables:
        print(f"- {table[0]}")

    print("\nCategories table:") 
    cursor.execute("PRAGMA table_info(categories);") 
    for column in cursor.fetchall(): 
        print( f" {column[1]} | " f"{column[2]} | " f"Primary Key: {bool(column[5])}" )

    print("\nBooks table:")
    cursor.execute("PRAGMA table_info(books);")

    for column in cursor.fetchall():
        print( f" {column[1]} | " f"{column[2]} | " f"Primary Key: {bool(column[5])}" )

    conn.close()
    print("\nDatabase connection closed.")

if __name__ == "__main__":
    create_database()