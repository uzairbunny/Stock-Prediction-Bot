# backend/model_api.py
import joblib
import os
import numpy as np
from features import add_basic_indicators

class ModelAPI:
    def __init__(self, models_dir="backend/models"):
        self.models_dir = models_dir
        self.models = {}  # cache models by timeframe
    def load_model(self, timeframe):
        path = os.path.join(self.models_dir, f"lgbm_{timeframe}.joblib")
        if not os.path.exists(path):
            raise FileNotFoundError(f"Model for {timeframe} not found. Train models using train.py")
        self.models[timeframe] = joblib.load(path)
        return self.models[timeframe]
    def predict_from_df(self, df, timeframe="5s"):
        # df format: t, open, high, low, close, volume
        feat = add_basic_indicators(df)
        X = feat.drop(columns=['t','open','high','low','close','volume'], errors='ignore').tail(1)
        if timeframe not in self.models:
            self.load_model(timeframe)
        model = self.models[timeframe]
        prob = model.predict_proba(X.values)[0].tolist()
        pred_class = int(np.argmax(prob))
        return {"class": int(pred_class), "prob": prob, "features": X.iloc[0].to_dict()}
