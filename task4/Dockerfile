FROM python:3.12-slim
WORKDIR /app

COPY requirements.txt .
RUN python -m pip install --no-cache-dir -r requirements.txt

COPY app.py price_predictor.py gear_predictor.py ./
COPY best_regression_model.joblib best_gear_type_model.joblib ./

EXPOSE 5000
CMD ["python", "-u", "app.py"]
