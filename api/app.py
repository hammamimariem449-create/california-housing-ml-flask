"""API Flask et serveur d'application web pour la prédiction immobilière."""

import json
import math
from pathlib import Path

import joblib
import pandas as pd
from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS

BASE_DIR = Path(__file__).resolve().parent.parent
MODEL_PATH = BASE_DIR / "model" / "model.joblib"
METRICS_PATH = BASE_DIR / "model" / "metrics.json"
STATIC_DIR = BASE_DIR / "static"

FEATURES = [
    "MedInc",
    "HouseAge",
    "AveRooms",
    "AveBedrms",
    "Population",
    "AveOccup",
    "Latitude",
    "Longitude",
]

VALIDATION_RULES = {
    "MedInc": (0.1, 20.0, "Revenu médian (entre 0.1 et 20.0, en x10 000 $)"),
    "HouseAge": (1.0, 100.0, "Âge médian du logement (entre 1 et 100 ans)"),
    "AveRooms": (1.0, 50.0, "Nombre moyen de pièces (entre 1.0 et 50.0)"),
    "AveBedrms": (0.5, 20.0, "Nombre moyen de chambres (entre 0.5 et 20.0)"),
    "Population": (1.0, 50000.0, "Population du secteur (entre 1 et 50 000)"),
    "AveOccup": (0.5, 50.0, "Occupants moyens par logement (entre 0.5 et 50.0)"),
    "Latitude": (32.0, 42.5, "Latitude en Californie (entre 32.0 et 42.5)"),
    "Longitude": (-125.0, -113.5, "Longitude en Californie (entre -125.0 et -113.5)"),
}


def load_artifacts():
    """Charge le modèle entraîné et ses métadonnées."""
    if not MODEL_PATH.exists():
        raise FileNotFoundError(
            f"Modèle introuvable : {MODEL_PATH}. Exécutez src/train_and_evaluate.py."
        )
    model = joblib.load(MODEL_PATH)
    metrics = {}
    if METRICS_PATH.exists():
        with open(METRICS_PATH, "r", encoding="utf-8") as f:
            metrics = json.load(f)
    return model, metrics


def create_app() -> Flask:
    """Crée et configure l'application Flask."""
    app = Flask(__name__, static_folder=str(STATIC_DIR), static_url_path="/static")
    CORS(app)

    model, metrics = load_artifacts()
    app.config["ML_MODEL"] = model
    app.config["ML_METRICS"] = metrics

    @app.get("/")
    def index():
        return send_from_directory(STATIC_DIR, "index.html")

    @app.get("/api/health")
    def health():
        return jsonify(
            {
                "status": "ok",
                "model_loaded": app.config["ML_MODEL"] is not None,
                "model_name": app.config["ML_METRICS"].get(
                    "selected_model", type(app.config["ML_MODEL"]).__name__
                ),
            }
        )

    @app.get("/api/model-info")
    def model_info():
        info = app.config["ML_METRICS"]
        return jsonify(
            {
                "dataset": info.get("dataset", "California Housing"),
                "target": info.get("target", "MedHouseVal"),
                "target_unit": info.get("target_unit", "100 000 USD"),
                "selected_model": info.get("selected_model"),
                "metrics": info.get("selected_model_metrics", {}),
                "features": FEATURES,
                "feature_ranges": info.get("feature_ranges", {}),
                "feature_importances": info.get("feature_importances", {}),
            }
        )

    @app.post("/api/predict")
    def predict():
        payload = request.get_json(silent=True)
        if not isinstance(payload, dict):
            return (
                jsonify(
                    {
                        "error": "Corps de requête invalide. Un objet JSON est attendu.",
                        "expected_fields": FEATURES,
                    }
                ),
                400,
            )

        missing = [field for field in FEATURES if field not in payload]
        if missing:
            return (
                jsonify(
                    {
                        "error": f"Champs manquants : {', '.join(missing)}",
                        "missing_fields": missing,
                    }
                ),
                400,
            )

        parsed = {}
        errors = []
        for field in FEATURES:
            raw_val = payload[field]
            if isinstance(raw_val, bool):
                errors.append(f"{field} doit être un nombre.")
                continue
            try:
                val = float(raw_val)
            except (TypeError, ValueError):
                errors.append(f"{field} doit être un nombre valide.")
                continue

            if not math.isfinite(val):
                errors.append(f"{field} doit être un nombre fini.")
                continue

            min_val, max_val, desc = VALIDATION_RULES[field]
            if val < min_val or val > max_val:
                errors.append(f"{field} hors plage autorisée ({desc}).")
                continue

            parsed[field] = val

        if errors:
            return jsonify({"error": "Validation échouée.", "details": errors}), 400

        input_df = pd.DataFrame([parsed], columns=FEATURES)
        raw_pred = float(app.config["ML_MODEL"].predict(input_df)[0])
        pred_value = round(max(0.0, raw_pred), 4)
        pred_usd = int(round(pred_value * 100_000))

        return jsonify(
            {
                "prediction": pred_value,
                "predicted_price_usd": pred_usd,
                "formatted_price_usd": f"${pred_usd:,}",
                "unit": "100 000 USD",
                "model": app.config["ML_METRICS"].get(
                    "selected_model", type(app.config["ML_MODEL"]).__name__
                ),
                "inputs": parsed,
            }
        )

    return app


if __name__ == "__main__":
    application = create_app()
    application.run(host="127.0.0.1", port=5000, debug=False)
