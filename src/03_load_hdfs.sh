#!/bin/bash
# 03_load_hdfs.sh
#
# Loads the HIGH-VOLUME, FLAT portion of the Olist dataset into Hadoop HDFS.
#
# WHY THIS FILE GOES HERE:
# Geolocation data is over 1 million simple, flat rows (zip code prefix,
# lat, lng, city, state) with no relationships to maintain. It doesn't need
# a schema or indexing -- it just needs cheap, distributed bulk storage that
# Spark can read directly. That's exactly what HDFS is for.
#
# FILE USED:
#   - olist_geolocation_dataset.csv
#
# SETUP BEFORE RUNNING:
#   1. Have a running Hadoop cluster (local single-node or cloud) with HDFS started.
#   2. Confirm `hdfs` CLI is on your PATH (part of $HADOOP_HOME/bin).
#   3. Place the raw CSV in ./data locally before running this script.

set -e

LOCAL_DATA_DIR="./dataset"
LOCAL_FILE="olist_geolocation_dataset.csv"
HDFS_DIR="/user/olist/geolocation"

echo "Creating HDFS directory: $HDFS_DIR"
hdfs dfs -mkdir -p "$HDFS_DIR"

echo "Uploading $LOCAL_FILE to HDFS ..."
hdfs dfs -put -f "${LOCAL_DATA_DIR}/${LOCAL_FILE}" "${HDFS_DIR}/"

echo "Verifying upload ..."
hdfs dfs -ls "$HDFS_DIR"

echo "Row count check (local vs HDFS should match):"
echo "Local:"
wc -l "${LOCAL_DATA_DIR}/${LOCAL_FILE}"
echo "HDFS:"
hdfs dfs -cat "${HDFS_DIR}/${LOCAL_FILE}" | wc -l

echo "Done. Geolocation data is now in HDFS at ${HDFS_DIR}"
