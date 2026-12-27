"""Create the MySQL database and fill it from the CSV files.

Run once after creating your .env file:  python load_data.py
"""
import sys

import pandas as pd
from sqlalchemy import text
from sqlalchemy.exc import OperationalError

from db import BASE_DIR, TABLES, database_name, mysql_engine, using_mysql


def read_statements(path):
    """Split a .sql file into single statements, ignoring -- comments."""
    lines = [line.split("--")[0] for line in path.read_text(encoding="utf-8").splitlines()]
    return [s.strip() for s in "\n".join(lines).split(";") if s.strip()]


def main():
    if not using_mysql():
        sys.exit("DB_HOST is not set. Copy .env.example to .env and fill in your MySQL password.")

    try:
        with mysql_engine().begin() as conn:
            conn.execute(text(f"CREATE DATABASE IF NOT EXISTS `{database_name()}`"))
    except OperationalError as error:
        sys.exit(f"Could not connect to MySQL. Is it running, and is the password in .env right?\n{error.orig}")

    engine = mysql_engine(database_name())
    with engine.begin() as conn:
        for statement in read_statements(BASE_DIR / "sql" / "01_schema.sql"):
            conn.execute(text(statement))
    print("Tables created")

    for table in TABLES:
        data = pd.read_csv(BASE_DIR / "data" / f"{table}.csv")
        data.to_sql(table, engine, if_exists="append", index=False, chunksize=1000, method="multi")
        print(f"{table}: {len(data)} rows loaded")

    print("Done! Your data is in MySQL. Next: start the dashboard.")


if __name__ == "__main__":
    main()
