# Big Data Analytics Pipeline — Olist E-Commerce

A multi-source big data pipeline that distributes the Olist Brazilian
E-Commerce dataset across three platforms — Azure SQL, MongoDB Atlas, and
Hadoop HDFS — processes it with PySpark/SparkSQL, and generates business
insights with an LLM (GPT via the OpenAI API).

## Dataset

[Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce)
(Kaggle) — ~100,000 real orders placed on the Olist marketplace, 2016-2018.
Not included in this repo (large, public); download it from Kaggle and
place the CSVs in a local `dataset/` folder before running the scripts.

## Architecture

```
Azure SQL (relational)      customers, orders, order_items,
                             order_payments, sellers
MongoDB Atlas (semi-struct)  product reviews
Hadoop HDFS (high-volume)    geolocation
        │
        ▼
Jupyter Notebook (PySpark/SparkSQL)
  → connect, clean, join across all 3 sources, aggregate
        │
        ▼
Final flat dataset (CSV / Parquet)
        │
        ▼
Google Colab + GPT (OpenAI API)
  → generate insights, summaries, recommendations
```

## Why this data split

| Data | Shape | Platform |
|---|---|---|
| Customers, orders, order items, payments, sellers | Structured, relational | **Azure SQL** |
| Product reviews | Semi-structured (score + free text) | **MongoDB Atlas** |
| Geolocation | High-volume, flat (1M+ rows) | **Hadoop HDFS** |

## Repo structure

```
big-data-analytics-pipeline-olist/
├── README.md
├── requirements.txt
├── .gitignore
├── docker/
│   └── docker-compose-hadoop.yml   # single-node Hadoop cluster (Docker) for local HDFS
├── src/
│   ├── 01_load_azure_sql.py        # loads relational tables into Azure SQL
│   ├── 02_load_mongodb.py          # loads reviews into MongoDB Atlas
│   ├── 03_load_hdfs.sh             # uploads geolocation data into HDFS
│   └── test_connections.py         # verifies connectivity to all three data sources
├── notebooks/
│   ├── Olist_Pipeline_PySpark.ipynb      # Spark processing: connects to all 3 sources, joins, aggregates
│   └── Olist_LLM_Analysis_Colab.ipynb    # Colab notebook that prompts GPT for insights on the final dataset
├── docs/
│   ├── Olist_Big_Data_Pipeline.pptx      # project presentation
│   └── llm_insights.md                   # GPT's generated insights on the final dataset
└── data/
    └── final_summary_by_state.csv        # final aggregated output (orders, review score, order value by state)
```

Not tracked in git (see `.gitignore`): `dataset/` (raw Kaggle CSVs, download
separately), `output/` (generated run artifacts), `confidentials/` (local
credentials/config — never commit this), and `archive/` (old zips and demo
video, kept locally only).

## Setup

```bash
pip install -r requirements.txt
```

Fill in your own Azure SQL / MongoDB Atlas connection details as environment
variables (`AZURE_SQL_SERVER`, `AZURE_SQL_DB`, `AZURE_SQL_USER`,
`AZURE_SQL_PASSWORD`, `MONGODB_URI`) before running the loading scripts —
no credentials are stored in this repo.

Verify connectivity to all three sources:
```bash
python src/test_connections.py
```

For HDFS, start the local Hadoop cluster:
```bash
docker-compose -f docker/docker-compose-hadoop.yml up -d
```

## Running the pipeline

1. Load each source: `python src/01_load_azure_sql.py`, `python src/02_load_mongodb.py`, `bash src/03_load_hdfs.sh`
2. Open `notebooks/Olist_Pipeline_PySpark.ipynb` to join and aggregate across all three sources
3. Open `notebooks/Olist_LLM_Analysis_Colab.ipynb` to generate insights on the final dataset

## Key findings

GPT-generated analysis of the final dataset flagged **Bahia, Ceará, Alagoas,
and Pará** as states with high average order value but low customer
satisfaction — see `docs/llm_insights.md` for the full output.
