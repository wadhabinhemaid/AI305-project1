import numpy as np
import pandas as pd


def predict_price(bundle, cars):
    numerical = bundle['numerical']
    categorical = bundle['categorical']
    data = cars[numerical + categorical].copy()
    data['Engine_Size_missing'] = data['Engine_Size'].isna().astype(int)
    for col in numerical + categorical:
        data[col] = data[col].fillna(bundle['fill_values'][col])
    data['Mileage'] = data['Mileage'].clip(upper=1_000_000)
    for col in categorical:
        data[col] = data[col].where(data[col].isin(bundle['keep_categories'][col]), 'Rare')
    data = pd.get_dummies(data, columns=categorical, dtype=int)
    data = data.reindex(columns=bundle['train_columns'], fill_value=0)
    data[numerical] = bundle['scaler'].transform(data[numerical])
    pred = bundle['model'].predict(data)
    return np.expm1(pred) if bundle['use_log'] else pred
