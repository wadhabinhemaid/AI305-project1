import math
from pathlib import Path

import joblib
import pandas as pd
from flask import Flask, abort, jsonify, request

from gear_predictor import predict_gear_type
from price_predictor import predict_price


app = Flask(__name__, static_folder=None)
directory = Path(__file__).resolve().parent
regression = joblib.load(directory / "best_regression_model.joblib")
classification = joblib.load(directory / "best_gear_type_model.joblib")


@app.errorhandler(400)
def bad_request(error):
    return jsonify(error=error.description), 400


def read_car(bundle):
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        abort(400, description="Send one car as a JSON object.")

    columns = bundle["numerical"] + bundle["categorical"]
    missing = [column for column in columns if column not in payload]
    if missing:
        abort(400, description=f"Missing fields: {', '.join(missing)}")

    for column in bundle["numerical"]:
        value = payload[column]
        if value is not None and (
            type(value) not in (int, float) or not math.isfinite(value)
        ):
            abort(400, description=f"{column} must be a finite number or null.")

    for column in bundle["categorical"]:
        value = payload[column]
        if value is not None and not isinstance(value, str):
            abort(400, description=f"{column} must be a string or null.")

    car = pd.DataFrame([payload], columns=columns)
    for column in bundle["numerical"]:
        car[column] = car[column].astype(float)
    return car


@app.post("/predict-price")
def price():
    prediction = predict_price(regression, read_car(regression))[0]
    return jsonify(price_sar=float(prediction))


@app.post("/predict-gear-type")
def gear_type():
    prediction = predict_gear_type(classification, read_car(classification))[0]
    return jsonify(gear_type=str(prediction))


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
