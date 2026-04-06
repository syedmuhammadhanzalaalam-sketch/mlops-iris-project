"""
train.py — Model Training
Trains a Random Forest Classifier on Iris data,
logs to MLflow, registers model, assigns 'Challenger' alias.
"""
import os
import mlflow
import mlflow.sklearn
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score

MLFLOW_URI      = os.getenv("MLFLOW_TRACKING_URI", "http://localhost:5000")
MODEL_NAME      = os.getenv("MODEL_NAME", "iris-random-forest")

def train():
    mlflow.set_tracking_uri(MLFLOW_URI)
    mlflow.set_experiment("iris-dev")

    # Load data
    df = pd.read_csv("data/iris.csv")
    X = df.drop("target", axis=1)
    y = df["target"]
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    with mlflow.start_run() as run:
        # Train
        model = RandomForestClassifier(n_estimators=100, random_state=42)
        model.fit(X_train, y_train)
        preds = model.predict(X_test)
        acc = accuracy_score(y_test, preds)

        # Log params & metrics
        mlflow.log_param("n_estimators", 100)
        mlflow.log_metric("accuracy", acc)
        print(f"[train] Accuracy: {acc:.4f}")

        # Log and register model
        mlflow.sklearn.log_model(
            model,
            artifact_path="model",
            registered_model_name=MODEL_NAME
        )

        run_id = run.info.run_id

    # Assign 'Challenger' alias to the latest version
    client = mlflow.MlflowClient()
    latest = client.get_latest_versions(MODEL_NAME)[0]
    client.set_registered_model_alias(MODEL_NAME, "Challenger", latest.version)
    print(f"[train] Model v{latest.version} registered with alias 'Challenger'")

    return acc

if __name__ == "__main__":
    train()
