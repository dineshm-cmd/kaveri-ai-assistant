
import os
import json
from pathlib import Path

import pandas as pd
from sqlalchemy import create_engine, text


# Project paths
BASE = Path(__file__).parent
RAW = BASE / "data" / "raw"

# Database connection
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///kaveri.db")
engine = create_engine(DATABASE_URL)

# CSV tables
TABLES = ["regions", "customers", "products", "orders", "order_items"]

# Date columns
DATE_COLUMNS = {
    "customers": "joined_on",
    "orders": "order_date"
}


# Convert dates into YYYY-MM-DD format
def parse_dates(col):
    col = col.str.strip()

    iso = pd.to_datetime(col, format="%Y-%m-%d", errors="coerce")
    dmy = pd.to_datetime(col, format="%d/%m/%Y", errors="coerce")

    dates = iso.fillna(dmy)

    bad = col[dates.isna() & col.notna()]

    if not bad.empty:
        raise ValueError(f"Unreadable dates: {bad.unique()[:5]}")

    return dates.dt.strftime("%Y-%m-%d")


# Read, clean and load CSV files
def load_table(name):

    df = pd.read_csv(RAW / f"{name}.csv")

    # Rule 1: Remove exact duplicate rows
    df = df.drop_duplicates()

    # Rule 2: Trim spaces around text
    for column in df.select_dtypes(include=["object", "string"]).columns:
        df[column] = df[column].str.strip()

    # Rule 3: Standardize date columns
    if name in DATE_COLUMNS:
        column = DATE_COLUMNS[name]
        df[column] = parse_dates(df[column])
        df = df.drop_duplicates()

    # Check duplicate primary keys
    key = df.columns[0]

    if df[key].duplicated().any():
        raise ValueError(f"{name}: conflicting rows share the same {key}")

    # Load into database using SQLAlchemy
    df.to_sql(name, engine, if_exists="replace", index=False)

    print(f"{name}: {len(df)} rows loaded")

    return len(df)


# Ten business questions
QUESTIONS = {

    "q1": """
        SELECT COUNT(*)
        FROM customers
    """,

    "q2": """
        SELECT ROUND(SUM(total_amount), 2)
        FROM orders
        WHERE order_date LIKE '2024-%'
    """,

    "q3": """
        SELECT c.country
        FROM orders o
        JOIN customers c ON o.customer_id = c.customer_id
        GROUP BY c.country
        ORDER BY COUNT(o.order_id) DESC, c.country
        LIMIT 1
    """,

    "q4": """
        SELECT ROUND(SUM(total_amount), 2)
        FROM orders
        WHERE order_date LIKE '2023-%'
    """,

    "q5": """
        SELECT COUNT(*)
        FROM orders
        WHERE LOWER(status) = 'cancelled'
    """,

    "q6": """
        SELECT p.product_name
        FROM order_items oi
        JOIN orders o ON oi.order_id = o.order_id
        JOIN products p ON oi.product_id = p.product_id
        WHERE o.order_date LIKE '2024-%'
          AND LOWER(o.status) != 'cancelled'
        GROUP BY p.product_id, p.product_name
        ORDER BY SUM(oi.line_total) DESC, p.product_name
        LIMIT 1
    """,

    "q7": """
        SELECT ROUND(AVG(total_amount), 2)
        FROM orders
        WHERE order_date LIKE '2024-%'
          AND LOWER(status) != 'cancelled'
    """,

    "q8": """
        SELECT r.region_name
        FROM orders o
        JOIN customers c ON o.customer_id = c.customer_id
        JOIN regions r ON c.region_id = r.region_id
        WHERE o.order_date LIKE '2024-%'
          AND LOWER(o.status) != 'cancelled'
        GROUP BY r.region_id, r.region_name
        ORDER BY SUM(o.total_amount) DESC, r.region_name
        LIMIT 1
    """,

    "q9": """
        SELECT strftime('%Y-%m', order_date)
        FROM orders
        WHERE order_date LIKE '2024-%'
        GROUP BY strftime('%Y-%m', order_date)
        ORDER BY SUM(total_amount) DESC
        LIMIT 1
    """,

    "q10": """
        SELECT COUNT(*)
        FROM customers c
        WHERE NOT EXISTS (
            SELECT 1
            FROM orders o
            WHERE o.customer_id = c.customer_id
              AND o.order_date LIKE '2025-%'
        )
    """
}


# Main program
def main():

    row_counts = {}

    # Load all CSV files
    for name in TABLES:
        row_counts[name] = load_table(name)

    answers = {}

    # Execute all ten SQL queries
    with engine.connect() as conn:

        for question_id, sql in QUESTIONS.items():

            result = conn.execute(text(sql))

            answers[question_id] = result.scalar()

            print(f"{question_id}: {answers[question_id]}")

    # Prepare JSON output
    output = {
        "register": "IN01_26_1027_GAT_001",
        "row_counts": row_counts,
        "answers": answers
    }

    # Save answers.json
    with open(BASE / "answers.json", "w") as file:
        json.dump(output, file, indent=2)

    print("\nAll answers saved successfully to answers.json")


if __name__ == "__main__":
    main()
