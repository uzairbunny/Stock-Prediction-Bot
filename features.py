# backend/features.py
import pandas as pd
import numpy as np

def add_basic_indicators(df):
    # df expected format: ['t','open','high','low','close','volume'] or ohlc columns
    d = df.copy().set_index('t')
    close = d['close']
    d['ret'] = close.pct_change().fillna(0)
    d['ma_5'] = close.rolling(5).mean()
    d['ma_10'] = close.rolling(10).mean()
    d['std_10'] = close.rolling(10).std()
    d['momentum_5'] = close - close.shift(5)
    d['rsi_14'] = _rsi(close, 14)
    d = d.dropna().reset_index()
    return d

def _rsi(series, period=14):
    delta = series.diff()
    up = delta.clip(lower=0).fillna(0)
    down = -1*delta.clip(upper=0).fillna(0)
    ma_up = up.rolling(period).mean()
    ma_down = down.rolling(period).mean()
    rs = ma_up / (ma_down + 1e-9)
    rsi = 100 - (100/(1+rs))
    return rsi
