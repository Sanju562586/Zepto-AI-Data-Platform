import subprocess
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

PIPELINE_STEPS = [
    ("1. Scraping books", "scrape_books.py"),
    ("2. Cleaning data", "clean_books.py"),
    ("3. Converting GBP to INR", "convert_currency.py"),
    ("4. Creating SQLite database", "create_database.py"),
    ("5. Inserting data into database", "insert_data.py"),
    ("6. Running SQL queries", "sql_queries.py"),
    ("7. Running pandas analysis", "pandas_analysis.py"),
]


def run_step(step_number, description, script_name):
    """Run one pipeline script and stop if it fails."""

    print("\n" + "=" * 70)
    print(f"STEP {step_number}: {description}")
    print("=" * 70)

    try:
        script_path = BASE_DIR / script_name
        subprocess.run(
            [sys.executable, str(script_path)],
            cwd=str(BASE_DIR),
            check=True
        )

        print(f"\n {description} completed successfully.")

    except subprocess.CalledProcessError as error:
        print(f"\n {description} failed")

        print(f"Script: {script_name}")

        print(f"Exit code: {error.returncode}")

        sys.exit(error.returncode)


def main():

    print("=" * 70)
    print("MODULE 1 — DATA PIPELINE")
    print("=" * 70)

    print("\nPipeline:")
    print("Scrape → Clean → Convert → Database → Insert → SQL → Pandas")

    for index, (description, script_name) in enumerate(PIPELINE_STEPS, start=1):
        run_step(index, description, script_name)

    print("MODULE 1 PIPELINE COMPLETED SUCCESSFULLY")
    print("\n All Module 1 tasks completed.")

if __name__ == "__main__":
    main()