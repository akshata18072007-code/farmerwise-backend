from flask import Flask, request, jsonify
from flask_cors import CORS

app = Flask(__name__)
CORS(app)  # Allows your GitHub Pages frontend to talk to this backend

@app.route('/')
def home():
    return "FarmerWise Backend is Running!"

@app.route('/predict', methods=['POST'])
def predict():
    data = request.get_json()
    
    # Get values sent from frontend
    n = float(data.get('N', 0))
    p = float(data.get('P', 0))
    k = float(data.get('K', 0))
    ph = float(data.get('ph', 7.0))

    # Example crop logic (you can expand this with all your crop ranges)
    if n > 80 and p > 40 and k > 40:
        crop = "Rice"
    elif n > 60 and p > 35 and ph >= 6.0:
        crop = "Maize"
    elif n < 40 and p > 50:
        crop = "Chickpea"
    else:
        crop = "Cotton"

    return jsonify({"recommended_crop": crop})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
