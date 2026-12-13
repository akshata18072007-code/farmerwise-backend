import os
import gzip
import requests
import joblib
import numpy as np

from flask import Flask, request, jsonify
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

MODEL_URL = os.environ.get("MODEL_URL")

MODEL_PATH = "/tmp/farmerwise_final_model.pkl.gz"

features = [
    "soil_ph_h2o_0_5cm",
    "soil_total_n_g_kg_0_5cm",
    "soil_soc_g_kg_0_5cm",
    "soil_clay_pct_0_5cm",
    "soil_sand_pct_0_5cm",
    "soil_silt_pct_0_5cm",
    "temp_mean_c",
    "temp_max_c",
    "temp_min_c",
    "humidity_pct",
    "rainfall_mm",
    "solar_mj_m2_day",
    "wind_m_s",
    "elevation_m"
]

model = None


def load_model():
    global model, features

    if not MODEL_URL:
        raise RuntimeError("MODEL_URL environment variable is missing")

    print("Downloading FarmerWise ML model...")

    response = requests.get(
        MODEL_URL,
        stream=True,
        timeout=180
    )
    response.raise_for_status()

    with open(MODEL_PATH, "wb") as file:
        for chunk in response.iter_content(chunk_size=1024 * 1024):
            if chunk:
                file.write(chunk)

    print("Model downloaded. Loading model...")

    with gzip.open(MODEL_PATH, "rb") as file:
        bundle = joblib.load(file)

    model = bundle["model"]
    features = bundle["features"]

    print("FarmerWise ML model loaded successfully!")


load_model()


@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "message": "FarmerWise Crop Recommendation API is running"
    })


@app.route("/health", methods=["GET"])
def health():
    return jsonify({
        "status": "healthy",
        "model_loaded": model is not None,
        "features": features,
        "number_of_features": len(features)
    })


@app.route("/predict", methods=["POST"])
def predict():
    try:
        if model is None:
            return jsonify({
                "error": "ML model is not loaded"
            }), 500

        data = request.get_json(silent=True)

        if not isinstance(data, dict):
            return jsonify({
                "error": "Please send input as JSON"
            }), 400

        missing = [
            feature for feature in features
            if feature not in data
        ]

        if missing:
            return jsonify({
                "error": "Missing required input features",
                "missing_features": missing
            }), 400

        values = []

        for feature in features:
            try:
                value = float(data[feature])
            except (TypeError, ValueError):
                return jsonify({
                    "error": f"Invalid numeric value for {feature}"
                }), 400

            if not np.isfinite(value):
                return jsonify({
                    "error": f"Invalid numeric value for {feature}"
                }), 400

            values.append(value)

        input_data = np.array([values])

        probabilities = model.predict_proba(input_data)[0]
        classes = model.classes_

        top_indices = np.argsort(probabilities)[::-1][:4]

        recommendations = []

        for index in top_indices:
            recommendations.append({
                "crop": str(classes[index]),
                "probability": round(float(probabilities[index]), 4),
                "score": round(float(probabilities[index]) * 100, 2)
            })

        return jsonify({
            "success": True,
            "recommendations": recommendations
        })

    except Exception as error:
        print("Prediction error:", str(error))

        return jsonify({
            "success": False,
            "error": "Could not generate crop recommendations"
        }), 500


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
