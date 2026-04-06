"""
ingest.py — Data Ingestion
Loads the Iris dataset and saves it as CSV for downstream steps.
"""
import os
import pandas as pd
from sklearn.datasets import load_iris

def ingest():
    iris = load_iris(as_frame=True)
    df = iris.frame
    df.columns = [col.replace(" (cm)", "").replace(" ", "_") for col in df.columns]
    
    os.makedirs("data", exist_ok=True)
    df.to_csv("data/iris.csv", index=False)
    print(f"[ingest] Saved {len(df)} rows to data/iris.csv")
    return "data/iris.csv"

if __name__ == "__main__":
    ingest()
