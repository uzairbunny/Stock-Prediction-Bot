# backend/aggregator.py
import pandas as pd
import time
from collections import deque
import threading

# store raw ticks/trades per symbol in a deque with timestamps
class Aggregator:
    def __init__(self, max_ticks=20000):
        self.buffers = {}  # symbol -> deque of dict(t, price, qty)
        self.lock = threading.Lock()

    def push_tick(self, symbol, price, quantity, ts=None):
        if ts is None: ts = time.time()
        with self.lock:
            dq = self.buffers.setdefault(symbol, deque(maxlen=20000))
            dq.append({"t": ts, "price": price, "qty": quantity})

    def get_df_seconds(self, symbol, seconds):
        with self.lock:
            dq = self.buffers.get(symbol)
            if not dq:
                return None
            arr = list(dq)
        df = pd.DataFrame(arr)
        df['t'] = pd.to_datetime(df['t'], unit='s')
        df = df.set_index('t').sort_index()
        # resample to second bars
        bars = df['price'].resample(f'{seconds}S').ohlc()
        bars['volume'] = df['qty'].resample(f'{seconds}S').sum()
        bars = bars.dropna().reset_index()
        return bars

    def aggregate_to_timeframe(self, symbol, timeframe_seconds, length=200):
        # returns dataframe of last `length` candles aggregated to timeframe_seconds
        bars = self.get_df_seconds(symbol, 1)
        if bars is None or bars.empty:
            return None
        bars = bars.set_index('t')
        res = bars['price'].resample(f'{timeframe_seconds}S').ohlc()
        res['volume'] = bars['volume'].resample(f'{timeframe_seconds}S').sum()
        res = res.dropna().tail(length).reset_index()
        return res

    def get_aggregated(self, symbol, timeframe="5s", length=200):
        tf_map = {
            "5s": 5, "15s":15, "30s":30, "1m":60, "5m":300,
            "15m":900, "30m":1800, "1h":3600
        }
        if timeframe not in tf_map:
            raise ValueError("unknown timeframe")
        return self.aggregate_to_timeframe(symbol, tf_map[timeframe], length)
