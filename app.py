# backend/app.py
import os
import asyncio
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from adapters import simulator, binance_adapter, twelvedata_adapter
from aggregator import Aggregator
from model_api import ModelAPI
from dotenv import load_dotenv

load_dotenv()
API_MODE = os.getenv("API_MODE", "SIMULATOR")  # SIMULATOR | BINANCE | TWELVEDATA

app = FastAPI(title="Realtime Stock Predictor")

# global aggregator and model
AGG = Aggregator()           # holds tick buffers per symbol
MODEL_API = ModelAPI(models_dir="backend/models")

class PredictRequest(BaseModel):
    symbol: str
    timeframe: str   # e.g., "5s", "15s", "30s", "1m", "5m", "15m", "1h"
    provider: str = None  # optional override

@app.on_event("startup")
async def startup_event():
    # choose adapter
    loop = asyncio.get_event_loop()
    if API_MODE.upper() == "SIMULATOR":
        loop.create_task(simulator.run_simulator(AGG))
    elif API_MODE.upper() == "BINANCE":
        loop.create_task(binance_adapter.run(AGG))
    elif API_MODE.upper() == "TWELVEDATA":
        loop.create_task(twelvedata_adapter.run(AGG))
    else:
        loop.create_task(simulator.run_simulator(AGG))

@app.post("/predict")
async def predict(req: PredictRequest):
    # get aggregated candles for requested timeframe
    try:
        df = AGG.get_aggregated(symbol=req.symbol, timeframe=req.timeframe, length=200)
        if df is None or df.shape[0] < 20:
            raise HTTPException(status_code=400, detail="Not enough data to predict")
        pred = MODEL_API.predict_from_df(df, timeframe=req.timeframe)
        return {"symbol": req.symbol, "timeframe": req.timeframe, "prediction": pred}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/health")
def health():
    return {"status":"ok", "api_mode": API_MODE}
