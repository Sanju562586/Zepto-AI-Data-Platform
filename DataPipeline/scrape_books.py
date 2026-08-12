import requests
# pyrefly: ignore [missing-import]
from bs4 import BeautifulSoup
import csv
import os
from urllib.parse import urljoin

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
BASE_URL = "https://books.toscrape.com/"
OUTPUT_FILE = BASE_DIR / "data" / "raw_books.csv"

CATEGORY_URLS = {
    "Travel": "https://books.toscrape.com/catalogue/category/books/travel_2/index.html",
    "Mystery": "https://books.toscrape.com/catalogue/category/books/mystery_3/index.html",
    "Historical Fiction": "https://books.toscrape.com/catalogue/category/books/historical-fiction_4/index.html",
    "Sequential Art": "https://books.toscrape.com/catalogue/category/books/sequential-art_5/index.html",
    "Food & Drink" : "https://books.toscrape.com/catalogue/category/books/food-and-drink_33/index.html"
}

def get_page(url):
    response = requests.get(url, timeout=15)   
    response.raise_for_status()

    return BeautifulSoup(response.text, "html.parser")

def scrape_category(category_name, category_url):
    books = []
    page_url = category_url
    page_number = 1

    while page_url:
        print(f"Scraping {category_name} - Page {page_number}: {page_url}")
        soup = get_page(page_url)

        book_items = soup.select("article.product_pod")

        for book in book_items:
            title_tag = book.select_one("h3 a")
            title = title_tag.get("title", "").strip() if title_tag else ""

            price_tag = book.select_one(".price_color")
            price = price_tag.get_text(strip=True) if price_tag else ""

            rating_tag = book.select_one(".star-rating")
            star_rating = ""

            if rating_tag:
                rating_classes = rating_tag.get("class", [])

                if len(rating_classes) > 1:
                    star_rating = rating_classes[1]

            availability_tag = book.select_one(".availability")
            availability = (
                availability_tag.get_text(" ", strip=True)
                if availability_tag
                else ""
            )

            books.append(
                {
                    "title": title,
                    "price": price,
                    "star_rating": star_rating,
                    "availability": availability,
                    "category": category_name,
                }
            )

        next_button = soup.select_one("li.next a")
        if next_button:
            next_page = next_button.get("href")
            page_url = urljoin(page_url, next_page)
            page_number += 1
        else:
            page_url = None

    return books

def remove_duplicates(books):
    unique_books = []
    seen_titles = set()

    for book in books:
        key = (book["title"], book["category"])

        if key not in seen_titles:
            seen_titles.add(key)
            unique_books.append(book)

    return unique_books

def save_to_csv(books, output_file):
    os.makedirs(os.path.dirname(output_file), exist_ok=True)

    fieldnames = [
        "title",
        "price",
        "star_rating",
        "availability",
        "category",
    ]

    with open(output_file, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)

        writer.writeheader()
        writer.writerows(books)

def main():
    all_books = []

    for category_name, category_url in CATEGORY_URLS.items():
        category_books = scrape_category(
            category_name, category_url
        )

        print(
            f"{category_name}: "
            f"{len(category_books)} book scraped"
        )
        all_books.extend(category_books)

    all_books = remove_duplicates(all_books)
    save_to_csv(all_books, OUTPUT_FILE)

    categories = sorted(
        set(book["category"] for book in all_books)
    )

    print("\n" + "=" * 50) 
    print("SCRAPING COMPLETED") 
    print("=" * 50) 
    print(f"Total books scraped : {len(all_books)}") 
    print(f"Categories : {len(categories)}") 
    print(f"Output file : {OUTPUT_FILE}") 
    print("\nCategories:") 

    for category in categories: 
        count = sum( 1 for book in all_books if book["category"] == category ) 
        print(f" {category}: {count} books") 

    if len(all_books) < 70: 
        raise ValueError( f"Only {len(all_books)} books were scraped. " "At least 70 books are required." ) 

    print(f"\nScraped {len(all_books)} books")

if __name__ == "__main__":
    main()
