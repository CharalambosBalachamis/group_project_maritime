"""
load_data_to_postgres.py
------------------------
Loads the synthetic maritime CSV files from data/ into a local PostgreSQL
database using the star schema in sql/schema.sql and creates the reporting
view in sql/analytical_views.sql.

Usage:
    1. Copy .env.example to .env and set DATABASE_URL
    2. Run: python scripts/load_data_to_postgres.py
"""

import os
from pathlib import Path
import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine, text

# Resolve paths relative to the project root
PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"
SQL_DIR = PROJECT_ROOT / "sql"

# Load DATABASE_URL from .env (never hardcode passwords in code)
load_dotenv(PROJECT_ROOT / ".env")
database_url = os.environ.get("DATABASE_URL")
if not database_url:
    raise RuntimeError(
        "DATABASE_URL is not set. Copy .env.example to .env and add your Postgres credentials."
    )

engine = create_engine(database_url)

def run_sql_file(conn, sql_path: Path):
    """Execute a .sql file against the active PostgreSQL connection."""
    sql_text = sql_path.read_text(encoding="utf-8")
    conn.execute(text(sql_text))
    print(f"Executed SQL file: {sql_path.name}")

def main():
    # 1. Create tables (drop in reverse FK order so script is safely re-runnable)
    with engine.begin() as conn:
        conn.execute(text("DROP VIEW IF EXISTS vw_voyage_profitability;"))
        conn.execute(text("DROP TABLE IF EXISTS predicted_voyage_financials;"))
        conn.execute(text("DROP TABLE IF EXISTS fact_voyages;"))
        conn.execute(text("DROP TABLE IF EXISTS fact_market_data;"))
        conn.execute(text("DROP TABLE IF EXISTS dim_routes;"))
        conn.execute(text("DROP TABLE IF EXISTS dim_vessels;"))
        run_sql_file(conn, SQL_DIR / "schema.sql")

    # 2. Load dimensions first, then facts (respects foreign-key constraints)
    tables = [
        ("dim_vessels", DATA_DIR / "dim_vessels.csv"),
        ("dim_routes", DATA_DIR / "dim_routes.csv"),
        ("fact_market_data", DATA_DIR / "fact_market_data.csv"),
        ("fact_voyages", DATA_DIR / "fact_voyages.csv"),
    ]
    for table_name, csv_path in tables:
        df = pd.read_csv(csv_path)
        df.to_sql(table_name, engine, if_exists="append", index=False)
        print(f"Loaded {len(df):,} rows into '{table_name}'")

    # 3. Create the analytical reporting view used by the notebook and Power BI
    with engine.begin() as conn:
        run_sql_file(conn, SQL_DIR / "analytical_views.sql")

    print("\nSUCCESS: PostgreSQL database initialized and loaded from data/.")

if __name__ == "__main__":
    main()
