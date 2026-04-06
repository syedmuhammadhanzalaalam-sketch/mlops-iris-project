"""
test.py — Model Testing
Loads model by alias, runs tests, returns pass/fail.
Used in both dev and pre-prod pipelines.
"""
import os
import sys
import mlflow
import mlflow.sklearn
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score

MLFLOW_URI  = os.getenv("MLFLOW_TRACKING_URI", "http://localhost:5000")
MODEL_NAME  = os.getenv("MODEL_NAME", "iris-random-forest")
ALIAS       = os.getenv("MODEL_ALIAS", "Challenger")       # override per pipeline
THRESHOLD   = float(os.getenv("ACCURACY_THRESHOLD", "0.90"))

def test_model():
    mlflow.set_tracking_uri(MLFLOW_URI)
    client = mlflow.MlflowClient()

    # Load model by alias
    model_uri = f"models:/{MODEL_NAME}@{ALIAS}"
    print(f"[test] Loading model from: {model_uri}")
    model = mlflow.sklearn.load_model(model_uri)

    # Load data
    df = pd.read_csv("data/iris.csv")
    X = df.drop("target", axis=1)
    y = df["target"]
    _, X_test, _, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    preds = model.predict(X_test)
    acc = accuracy_score(y_test, preds)
    print(f"[test] Accuracy: {acc:.4f} | Threshold: {THRESHOLD}")

    if acc >= THRESHOLD:
        print("[test] PASSED ✅")
        return True, acc
    else:
        print("[test] FAILED ❌")
        return False, acc

if __name__ == "__main__":
    passed, acc = test_model()
    sys.exit(0 if passed else 1)
