"""Database connection, shared by load_data.py and app.py.

- DB_HOST is set (in .env on your PC)  -> connect to MySQL
- DB_HOST is not set (deployed app)    -> load the CSV files into SQLite, a
  small database built into Python, so the same SQL still runs for free
"""
import os
from pathlib import Path

import certifi
import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import URL, create_engine
from sqlalchemy.pool import StaticPool

BASE_DIR = Path(__file__).parent
TABLES = ["customers", "products", "orders", "order_items"]  # parents before children

load_dotenv(BASE_DIR / ".env")


def using_mysql():
    return bool(os.getenv("DB_HOST"))


def database_name():
    return os.getenv("DB_NAME", "sales_db")


def mysql_engine(database=None):
    url = URL.create(
        "mysql+pymysql",
        username=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD", ""),
        host=os.getenv("DB_HOST"),
        port=int(os.getenv("DB_PORT", "3306")),
        database=database,
    )
    # Cloud databases need an encrypted connection; MySQL on your own PC does not
    use_ssl = os.getenv("DB_SSL", "false").lower() == "true"
    connect_args = {"ssl": {"ca": certifi.where()}} if use_ssl else {}
    return create_engine(url, connect_args=connect_args, pool_pre_ping=True)


def sqlite_engine():
    engine = create_engine(
        "sqlite://", poolclass=StaticPool, connect_args={"check_same_thread": False}
    )
    for table in TABLES:
        pd.read_csv(BASE_DIR / "data" / f"{table}.csv").to_sql(table, engine, index=False)
    return engine


def get_engine():
    return mysql_engine(database_name()) if using_mysql() else sqlite_engine()
