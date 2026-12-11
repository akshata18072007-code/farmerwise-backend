from flask import Flask, request, jsonify
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

CROPS = [
    {"name": "Rice 🌾", "desc": "Water-loving cereal ideal for warm, humid climates and heavy rainfall.", "N": (60, 120), "P": (35, 60), "K": (35, 60), "ph": (5.5, 7.0), "temperature": (20, 32), "humidity": (75, 95), "rainfall": (150, 300)},
    {"name": "Wheat 🌿", "desc": "Cool-season staple crop suited for moderate moisture and fertile soils.", "N": (50, 100), "P": (30, 60), "K": (30, 55), "ph": (6.0, 7.5), "temperature": (12, 24), "humidity": (45, 70), "rainfall": (50, 120)},
    {"name": "Maize 🌽", "desc": "Versatile grain crop thriving in warm weather with balanced nutrients.", "N": (60, 110), "P": (35, 60), "K": (20, 45), "ph": (5.8, 7.2), "temperature": (18, 30), "humidity": (55, 78), "rainfall": (70, 150)},
    {"name": "Cotton ☁️", "desc": "Warm-climate fiber crop suited for well-drained soils and moderate rainfall.", "N": (80, 130), "P": (35, 60), "K": (20, 45), "ph": (5.8, 7.5), "temperature": (22, 34), "humidity": (50, 75), "rainfall": (60, 130)},
    {"name": "Sugarcane 🎋", "desc": "High-biomass tropical crop needing abundant water and nutrients.", "N": (90, 140), "P": (40, 70), "K": (40, 70), "ph": (6.0, 7.5), "temperature": (22, 35), "humidity": (65, 90), "rainfall": (140, 260)},
    {"name": "Chickpea 🫘", "desc": "Drought-tolerant pulse crop needing low nitrogen and dry conditions.", "N": (20, 50), "P": (55, 85), "K": (60, 90), "ph": (6.0, 7.8), "temperature": (16, 26), "humidity": (15, 45), "rainfall": (35, 90)},
    {"name": "Lentil 🌱", "desc": "Cool-season legume well adapted to low rainfall and residual moisture.", "N": (15, 40), "P": (50, 80), "K": (15, 35), "ph": (6.0, 7.5), "temperature": (15, 25), "humidity": (30, 60), "rainfall": (35, 85)},
    {"name": "Coffee ☕", "desc": "Perennial plantation crop thriving in mild temperatures and high rainfall.", "N": (80, 120), "P": (20, 40), "K": (25, 45), "ph": (5.0, 6.5), "temperature": (18, 28), "humidity": (55, 80), "rainfall": (150, 260)},
    {"name": "Groundnut 🥜", "desc": "Oilseed legume suited for sandy-loam soils and moderate rainfall.", "N": (20, 50), "P": (40, 70), "K": (25, 50), "ph": (5.8, 7.0), "temperature": (22, 32), "humidity": (50, 75), "rainfall": (50, 110)},
    {"name": "Pigeon Pea 🌿", "desc": "Hardy pulse crop ideal for semi-arid regions and warm temperatures.", "N": (15, 45), "P": (50, 80), "K": (15, 35), "ph": (5.8, 7.5), "temperature": (22, 34), "humidity": (40, 68), "rainfall": (60, 130)},
    {"name": "Banana 🍌", "desc": "Tropical fruit crop requiring high potassium, warmth, and moisture.", "N": (80, 120), "P": (65, 95), "K": (45, 70), "ph": (5.5, 7.0), "temperature": (24, 34), "humidity": (70, 92), "rainfall": (140, 250)},
    {"name": "Mango 🥭", "desc": "Tropical orchard crop adapted to warm climates and distinct dry seasons.", "N": (15, 45), "P": (15, 40), "K": (25, 50), "ph": (5.5, 7.2), "temperature": (24, 36), "humidity": (45, 70), "rainfall": (80, 160)}
]

def score_crop(crop, inputs):
    keys = ["N", "P", "K", "ph", "temperature", "humidity", "rainfall"]
    total = 0
    for k in keys:
        low, high = crop[k]
        val = inputs[k]
        span = max(high - low, 1)
        if low <= val <= high:
            total += 100
        elif val < low:
            total += max(0, 100 - ((low - val) / span) * 100)
        else:
            total += max(0, 100 - ((val - high) / span) * 100)
    return round(total / len(keys))

@app.route('/')
def home():
    return "FarmerWise Backend is Running!"

@app.route('/predict', methods=['POST'])
def predict():
    data = request.get_json()
    inputs = {
        "N": float(data.get("N", 0)),
        "P": float(data.get("P", 0)),
        "K": float(data.get("K", 0)),
        "ph": float(data.get("ph", 7.0)),
        "temperature": float(data.get("temperature", 25.0)),
        "humidity": float(data.get("humidity", 60.0)),
        "rainfall": float(data.get("rainfall", 100.0))
    }

    ranked = []
    for crop in CROPS:
        s = score_crop(crop, inputs)
        ranked.append({
            "name": crop["name"],
            "desc": crop["desc"],
            "score": s
        })

    ranked.sort(key=lambda x: x["score"], reverse=True)
    return jsonify({"recommendations": ranked[:4]})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
