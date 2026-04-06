"""
deploy.py — Model Deployment
Serves the model as a simple REST API using Flask.
Loads the model by alias from MLflow Registry.
"""
import os
import mlflow
import mlflow.sklearn
from flask import Flask, request, jsonify

MLFLOW_URI  = os.getenv("MLFLOW_TRACKING_URI", "http://localhost:5000")
MODEL_NAME  = os.getenv("MODEL_NAME", "iris-random-forest")
ALIAS       = os.getenv("MODEL_ALIAS", "Challenger")
PORT        = int(os.getenv("DEPLOY_PORT", "8080"))

mlflow.set_tracking_uri(MLFLOW_URI)
model_uri = f"models:/{MODEL_NAME}@{ALIAS}"
print(f"[deploy] Loading model: {model_uri}")
model = mlflow.sklearn.load_model(model_uri)

app = Flask(__name__)

@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok", "model": MODEL_NAME, "alias": ALIAS})

@app.route("/predict", methods=["POST"])
def predict():
    """
    POST /predict
    Body: {"features": [[5.1, 3.5, 1.4, 0.2]]}
    """
    data = request.get_json()
    features = data.get("features", [])
    if not features:
        return jsonify({"error": "No features provided"}), 400
    preds = model.predict(features).tolist()
    labels = ["setosa", "versicolor", "virginica"]
    named = [labels[p] for p in preds]
    return jsonify({"predictions": preds, "labels": named})

if __name__ == "__main__":
    print(f"[deploy] Starting API on port {PORT} with alias '{ALIAS}'")
    app.run(host="0.0.0.0", port=PORT)
