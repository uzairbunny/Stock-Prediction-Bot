# utils.py
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

# Simple OHLC aggregator from ticks/trades into a candle

def aggregate_ticks_to_candle(ticks):
    # ticks: list of (timestamp, price, volume)
    if not ticks:
        return None
    prices = [t[1] for t in ticks]
    vols = [t[2] for t in ticks]
    ts0 = ticks[0][0]
    return {
        'timestamp': ts0,
        'open': prices[0],
        'high': max(prices),
        'low': min(prices),
        'close': prices[-1],
        'volume': sum(vols)
    }

# feature engineering for a pandas dataframe of candles

def features_from_candles(df):
    df = df.copy()
    df['return'] = df['close'].pct_change()
    df['rsi_14'] = compute_rsi(df['close'], 14)
    df['ma_5'] = df['close'].rolling(5).mean()
    df['ma_20'] = df['close'].rolling(20).mean()
    df['vol_mean_10'] = df['volume'].rolling(10).mean()
    df = df.dropna()
    return df


def compute_rsi(series, period=14):
    delta = series.diff()
    up = delta.clip(lower=0)
    down = -1 * delta.clip(upper=0)
    ma_up = up.rolling(window=period).mean()
    ma_down = down.rolling(window=period).mean()
    rs = ma_up / ma_down
    rsi = 100 - (100 / (1 + rs))
    return rsi