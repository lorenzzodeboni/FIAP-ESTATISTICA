#!/usr/bin/env python
# coding: utf-8

# In[17]:


import os
import requests
import pandas as pd
from pandas import json_normalize
from google.cloud import bigquery
from datetime import datetime, timezone, timedelta
import config

API_BASE = "https://rest.coincap.io/v3"
API_KEY = config.API_KEY
PROJECT_ID = config.PROJECT_ID
DATASET = config.DATASET
CREDENTIALS_FILE = config.CREDENTIALS_FILE
TOP_N = config.TOP_N
DAYS_BACK = config.DAYS_BACK



ENDPOINTS = ["assets", "exchanges", "markets", "rates"]

client = bigquery.Client.from_service_account_json(CREDENTIALS_FILE, project=PROJECT_ID)

def fetch(endpoint, params=None):
    url = f"{API_BASE}/{endpoint}"
    headers = {"Authorization": f"Bearer {API_KEY}"}
    r = requests.get(url, headers=headers, params=params or {}, timeout=60)
    r.raise_for_status()
    return r.json().get("data", [])

def load_to_bq(df, table_name):
    df.columns = df.columns.str.replace(".", "_", regex=False)
    table_id = f"{PROJECT_ID}.{DATASET}.{table_name}"
    job = client.load_table_from_dataframe(
        df, table_id,
        job_config=bigquery.LoadJobConfig(write_disposition="WRITE_TRUNCATE")
    )
    job.result()
    print(f"{table_name}: {len(df)} linhas")

def run_snapshots():
    for ep in ENDPOINTS:
        data = fetch(ep)
        df = json_normalize(data)
        load_to_bq(df, f"{ep}_v3")
    print("snapshots ok")

def ms(dt_utc):
    return int(dt_utc.replace(tzinfo=timezone.utc).timestamp() * 1000)

def run_history():
    assets = fetch("assets", params={"limit": TOP_N})
    ids = [a["id"] for a in assets if "id" in a]

    end = datetime.now(timezone.utc)
    start = end - timedelta(days=DAYS_BACK)

    start_ms = ms(start)
    end_ms = ms(end)

    frames = []
    for aid in ids:
        data = fetch(f"assets/{aid}/history", params={"interval": "d1", "start": start_ms, "end": end_ms})
        if data:
            df = json_normalize(data)
            df["assetId"] = aid
            df["date_utc"] = pd.to_datetime(df["time"], unit="ms", utc=True).dt.strftime("%Y-%m-%d")
            frames.append(df[["assetId", "time", "priceUsd", "date_utc"]])

    if frames:
        df_all = pd.concat(frames, ignore_index=True)
        for col in df_all.columns:
            if col != "date_utc":
                df_all[col] = df_all[col].astype(str)
        load_to_bq(df_all, "asset_history_v3")
    else:
        load_to_bq(pd.DataFrame(columns=["assetId", "time", "priceUsd", "date_utc"]), "asset_history_v3")

    print("history ok")


if __name__ == "__main__":
    run_snapshots()
    run_history()

