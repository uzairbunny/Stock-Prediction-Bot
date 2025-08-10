# train.py
import yfinance as yf
import pandas as pd
import numpy as np
from sklearn.model_selection import TimeSeriesSplit
import lightgbm as lgb
import joblib
from features import add_basic_indicators
import os

TIMEFRAMES = {
    "5s":5, "15s":15, "30s":30, "1m":60, "5m":300, "15m":900, "30m":1800, "1h":3600
}
SAVE_DIR = "backend/models"
os.makedirs(SAVE_DIR, exist_ok=True)

def download_symbol(symbol="BTC-USD", period="60d", interval="1m"):
    df = yf.download(symbol, period=period, interval=interval, progress=False)
    df = df.reset_index().rename(columns={"Datetime":"t", "Open":"open","High":"high","Low":"low","Close":"close","Volume":"volume"})
    df['t'] = pd.to_datetime(df['Datetime'] if 'Datetime' in df.columns else df['Date'])
    df = df[['t','Open','High','Low','Close','Volume']].rename(columns={'Open':'open','High':'high','Low':'low','Close':'close','Volume':'volume'})
    return df

def create_labels(df, shift_steps):
    df = df.copy()

    # Safety check: ensure 'close' column exists
    if 'close' not in df.columns:
        raise ValueError("'close' column is missing from DataFrame.")

    # Create the future close column
    df['future_close'] = df['close'].shift(-shift_steps)

    # Only drop rows where 'future_close' is NaN
    if 'future_close' in df.columns:
        df.dropna(subset=['future_close'], inplace=True)

    # Reset index for alignment
    df.reset_index(drop=True, inplace=True)

    # Create target label
    df['target'] = (df['future_close'] > df['close']).astype(int)

    return df

def train_for_timeframe(symbol="BTC-USD", tf_key="1m", base_df=None):
    print("Training", tf_key)
    # For demo we assume base_df is 1m data. For sub-minute you'd need tick data
    df = base_df.copy()
    df = df.rename(columns={'open':'open','high':'high','low':'low','close':'close','volume':'volume'})
    df_tf = df.copy()  # here skipping resampling for brevity
    df_labeled = create_labels(df_tf, TIMEFRAMES[tf_key])
    feat = add_basic_indicators(df_labeled.rename(columns={'Datetime':'t'}))
    feat = feat.dropna()
    X = feat.drop(columns=['t','open','high','low','close','volume','future_close','target'], errors='ignore')
    y = feat['target']
    tscv = TimeSeriesSplit(n_splits=5)
    params = {"objective":"binary", "metric":"binary_logloss", "verbosity": -1}
    dtrain = lgb.Dataset(X, label=y)
    model = lgb.train(params, dtrain, num_boost_round=100)
    joblib.dump(model, f"{SAVE_DIR}/lgbm_{tf_key}.joblib")
    print("Saved:", SAVE_DIR + f"/lgbm_{tf_key}.joblib")

if __name__ == "__main__":
    # demo: fetch 1m BTC data and train 1m model; for other timeframes you'd resample
    df = yf.download("BTC-USD", period="30d", interval="1m", progress=False)
    df = df.reset_index().rename(columns={'Datetime':'t','Open':'open','High':'high','Low':'low','Close':'close','Volume':'volume'})
    # train 1m only for demo
    train_for_timeframe(symbol="BTC-USD", tf_key="1m", base_df=df)
