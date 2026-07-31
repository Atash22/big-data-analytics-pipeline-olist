"""
02_load_mongodb.py

Loads the SEMI-STRUCTURED portion of the Olist dataset into MongoDB Atlas.

WHY THIS FILE GOES HERE:
Customer reviews mix structured fields (score, timestamps) with free-text
fields (title, message) that vary in length and are sometimes missing.
That flexible, document-shaped data is a natural fit for a NoSQL store
like MongoDB rather than a rigid relational schema.

FILE USED:
  - olist_order_reviews_dataset.csv

SETUP BEFORE RUNNING:
  1. Create a free MongoDB Atlas cluster (atlas.mongodb.com).
  2. Add your IP to the Atlas Network Access list.
  3. Create a database user and copy your connection string.
  4. pip install -r requirements.txt
"""

import os
import pandas as pd
from pymongo import MongoClient

# ---- CONNECTION CONFIG ----
MONGO_URI = os.getenv(
    "MONGODB_URI",
    "mongodb+srv://<username>:<password>@<cluster-name>.mongodb.net/?retryWrites=true&w=majority",
)
DB_NAME = "olist_db"
COLLECTION_NAME = "reviews"

DATA_DIR = "./dataset"
REVIEWS_CSV = os.path.join(DATA_DIR, "olist_order_reviews_dataset.csv")


def main():
    print("Connecting to MongoDB Atlas ...")
    client = MongoClient(MONGO_URI)
    db = client[DB_NAME]
    collection = db[COLLECTION_NAME]

    print(f"Reading {REVIEWS_CSV} ...")
    df = pd.read_csv(REVIEWS_CSV)
    df.columns = [c.strip() for c in df.columns]

    # Convert NaNs to None so Mongo stores them as null, not "NaN" strings
    df = df.where(pd.notnull(df), None)

    records = df.to_dict(orient="records")

    print(f"Inserting {len(records):,} review documents into '{COLLECTION_NAME}' ...")
    # Clear existing data for a clean re-run, then bulk insert
    collection.delete_many({})
    if records:
        collection.insert_many(records)

    print("Creating index on review_id and order_id for faster joins/lookups ...")
    collection.create_index("review_id")
    collection.create_index("order_id")

    print(f"Done. {collection.count_documents({}):,} documents now in Atlas.")


if __name__ == "__main__":
    main()
