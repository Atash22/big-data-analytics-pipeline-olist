"""
01_load_azure_sql.py

Loads the RELATIONAL portion of the Olist e-commerce dataset into Azure SQL Database.

WHY THESE FILES GO HERE:
Customers, Orders, Order Items, Payments, and Sellers are structured, tabular,
and connected by foreign keys (customer_id, order_id, seller_id). This is a
textbook fit for a relational database -> Azure SQL.

FILES USED (from the Kaggle "Brazilian E-Commerce Public Dataset by Olist"):
  - olist_customers_dataset.csv
  - olist_orders_dataset.csv
  - olist_order_items_dataset.csv
  - olist_order_payments_dataset.csv
  - olist_sellers_dataset.csv

SETUP BEFORE RUNNING:
  1. Create an Azure SQL Database + server in the Azure Portal.
  2. Add your client IP to the server firewall rules.
  3. Fill in the connection details below (or use a .env file).
  4. pip install -r requirements.txt
  5. Install the ODBC Driver 18 for SQL Server on your machine.
"""

import os
import pandas as pd
from sqlalchemy import create_engine

# ---- CONNECTION CONFIG (replace with your Azure SQL values) ----
SERVER   = os.getenv("AZURE_SQL_SERVER")
DATABASE = os.getenv("AZURE_SQL_DB", "olist_db")
USERNAME = os.getenv("AZURE_SQL_USER")
PASSWORD = os.getenv("AZURE_SQL_PASSWORD")

if not all([SERVER, USERNAME, PASSWORD]):
    raise ValueError("AZURE_SQL_SERVER, AZURE_SQL_USER, and AZURE_SQL_PASSWORD must be set as environment variables.")
DRIVER   = "ODBC Driver 18 for SQL Server"

CONN_STR = (
    f"mssql+pyodbc://{USERNAME}:{PASSWORD}@{SERVER}:1433/{DATABASE}"
    f"?driver={DRIVER.replace(' ', '+')}&Encrypt=yes&TrustServerCertificate=no"
)

DATA_DIR = "./dataset"  # folder where the raw Olist CSVs live

# table_name -> (csv filename, primary key hint for reference)
TABLES = {
    "customers":     "olist_customers_dataset.csv",
    "orders":        "olist_orders_dataset.csv",
    "order_items":   "olist_order_items_dataset.csv",
    "order_payments":"olist_order_payments_dataset.csv",
    "sellers":       "olist_sellers_dataset.csv",
}


def load_table(engine, table_name, csv_file):
    path = os.path.join(DATA_DIR, csv_file)
    print(f"Reading {path} ...")
    df = pd.read_csv(path)

    # basic cleaning: strip whitespace from column names
    df.columns = [c.strip() for c in df.columns]

    print(f"Writing {len(df):,} rows to Azure SQL table '{table_name}' ...")
    df.to_sql(table_name, con=engine, if_exists="replace", index=False, chunksize=1000)
    print(f"Done: {table_name}\n")


def main():
    engine = create_engine(CONN_STR, fast_executemany=True)

    with engine.connect() as conn:
        print("Connected to Azure SQL successfully.\n")

    for table_name, csv_file in TABLES.items():
        load_table(engine, table_name, csv_file)

    print("All relational tables loaded into Azure SQL.")


if __name__ == "__main__":
    main()
