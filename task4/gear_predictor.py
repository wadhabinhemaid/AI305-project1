"""Prediction helper for the Task 3 Gear_Type model (Automatic / Manual).

Usage:
    import joblib, pandas as pd
    from gear_predictor import predict_gear_type
    bundle = joblib.load('best_gear_type_model.joblib')
    gear = predict_gear_type(bundle, pd.DataFrame([{...raw car columns...}]))[0]

Required columns: Year, Engine_Size, Mileage, Price_numeric, Make, Type,
Origin, Color, Options, Fuel_Type, Region. Missing values (None/NaN) are allowed.
"""
import numpy as np
import pandas as pd


def predict_gear_type(bundle, cars):
    numerical = bundle['numerical']
    categorical = bundle['categorical']
    data = cars[numerical + categorical].copy()
    data['Engine_Size_missing'] = data['Engine_Size'].isnull().astype(int)
    data['Price_missing'] = data['Price_numeric'].isnull().astype(int)
    for col in numerical:
        data[col] = data[col].fillna(bundle['fill_values'][col])
    data['Mileage'] = np.minimum(data['Mileage'], 1_000_000)
    for col in categorical:
        known = set(bundle['encoders'][col].classes_)
        values = data[col].fillna(bundle['fill_values'][col])
        values = [v if v in known else 'Unknown' for v in values]
        data[col] = bundle['encoders'][col].transform(values)
    data = bundle['scaler'].transform(data[bundle['feature_names']])
    codes = bundle['model'].predict(data)
    return [bundle['classes'][c] for c in codes]
