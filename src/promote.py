"""
promote.py — Model Promotion between aliases
Used in pre-prod and prod pipelines to update aliases.
"""
import os
import sys
import mlflow

MLFLOW_URI  = os.getenv("MLFLOW_TRACKING_URI", "http://localhost:5000")
MODEL_NAME  = os.getenv("MODEL_NAME", "iris-random-forest")
FROM_ALIAS  = os.getenv("FROM_ALIAS", "Challenger")
TO_ALIAS    = os.getenv("TO_ALIAS", "Challenger-pre-test")

def promote():
    mlflow.set_tracking_uri(MLFLOW_URI)
    client = mlflow.MlflowClient()

    # Get model version pointed to by FROM_ALIAS
    mv = client.get_model_version_by_alias(MODEL_NAME, FROM_ALIAS)
    version = mv.version
    print(f"[promote] Model version: {version} | {FROM_ALIAS} → {TO_ALIAS}")

    client.set_registered_model_alias(MODEL_NAME, TO_ALIAS, version)
    print(f"[promote] ✅ Alias '{TO_ALIAS}' now points to version {version}")

if __name__ == "__main__":
    promote()
