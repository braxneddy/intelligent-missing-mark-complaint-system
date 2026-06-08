import pandas as pd
import numpy as np
import os
import joblib

from sklearn.ensemble import RandomForestClassifier
from django.conf import settings

from .models import PortalLog


# =========================
# MODEL PATH
# =========================
MODEL_PATH = os.path.join(settings.BASE_DIR, "portal_ml_model.pkl")


# =========================
# LOAD DATA
# =========================
def get_training_data():
    logs = PortalLog.objects.all().values(
        "active_users",
        "request_count",
        "response_time_ms",
        "error_count",
        "failed_login_count"
    )

    df = pd.DataFrame(list(logs))

    if df.empty:
        return None

    df["high_load"] = np.where(df["request_count"] > df["request_count"].median(), 1, 0)

    return df


# =========================
# TRAIN + SAVE MODEL (ONLY ONCE)
# =========================
def train_and_save_model():

    df = get_training_data()

    if df is None or len(df) < 10:
        return None

    X = df.drop("high_load", axis=1)
    y = df["high_load"]

    model = RandomForestClassifier(n_estimators=100, random_state=42)
    model.fit(X, y)

    joblib.dump(model, MODEL_PATH)

    return model


# =========================
# LOAD MODEL (FAST)
# =========================
def load_model():

    if os.path.exists(MODEL_PATH):
        return joblib.load(MODEL_PATH)

    return train_and_save_model()


# =========================
# PREDICTION FUNCTION
# =========================
def predict_system_load(current_data):

    model = load_model()

    if model is None:
        return "insufficient_data"

    prediction = model.predict([current_data])[0]

    return "HIGH" if prediction == 1 else "NORMAL"