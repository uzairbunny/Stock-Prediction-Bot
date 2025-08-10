
import os
import argparse
import numpy as np
import pandas as pd
import yfinance as yf
from datetime import timedelta
from sklearn.model_selection import TimeSeriesSplit
import lightgbm as lgb
import joblib

from utils import features_from_candles

TF_MAP = {'5s':5,'15s':15,'30s':30,'1m':60,'5m':300,'15m':900,'30m':1800,'1h':3600}


def download_history(symbol, period='60d', interval='1m'):
    """Download OHLCV history via yfinance and normalize columns.

    Returns dataframe with columns: timestamp, open, high, low, close, volume
    """
    print(f"Downloading {symbol} history period={period} interval={interval} ...")
    df = yf.download(symbol, period=period, interval=interval, progress=False)
    if df.empty:
        raise ValueError("No data downloaded. Check symbol or yfinance limits.")

    df = df.reset_index()
    # find first datetime-like column and rename to 'timestamp'
    dt_col = None
    for col in df.columns:
        if np.issubdtype(df[col].dtype, np.datetime64):
            dt_col = col
            break
    if dt_col is None:
        # fallback: assume first column is timestamp
        dt_col = df.columns[0]

    df = df.rename(columns={dt_col: 'timestamp'})

    # normalize column names
    rename_map = {}
    if 'Open' in df.columns:
        rename_map['Open'] = 'open'
    if 'High' in df.columns:
        rename_map['High'] = 'high'
    if 'Low' in df.columns:
        rename_map['Low'] = 'low'
    if 'Close' in df.columns:
        rename_map['Close'] = 'close'
    if 'Volume' in df.columns:
        rename_map['Volume'] = 'volume'

    df = df.rename(columns=rename_map)

    # keep only required cols
    required = ['timestamp','open','high','low','close','volume']
    missing = [c for c in required if c not in df.columns]
    if missing:
        raise ValueError(f"Missing required columns after download: {missing}")

    df = df[required].dropna()
    df = df.sort_values('timestamp').reset_index(drop=True)
    return df


def build_labels(df, horizon_seconds, orig_interval_seconds):
    """Build binary label: 1 if price at horizon > current close, else 0.

    horizon_seconds: how far ahead to look (seconds)
    orig_interval_seconds: seconds between rows in df
    """
    df = df.copy()
    shift_steps = int(round(horizon_seconds / orig_interval_seconds))
    if shift_steps < 1:
        # Cannot label if horizon is smaller than original sampling interval
        return None
    df['future_close'] = df['close'].shift(-shift_steps)
    df['label'] = (df['future_close'] > df['close']).astype(int)
    return df


def train_for_tf(symbol, tf_seconds, df):
    """Train model for a single timeframe (tf_seconds) using dataframe `df`.

    `df` must contain columns timestamp, open, high, low, close, volume
    Returns trained LightGBM Booster or None if skipped.
    """
    if len(df) < 50:
        print("Not enough rows to train")
        return None

    # infer original interval in seconds
    df = df.copy()
    df['timestamp'] = pd.to_datetime(df['timestamp'])
    orig_interval = df['timestamp'].diff().median().total_seconds()
    if np.isnan(orig_interval) or orig_interval <= 0:
        raise ValueError('Could not infer original data interval')

    print(f"Original data interval: {orig_interval}s")

    if tf_seconds < orig_interval:
        print(f"Skipping tf={tf_seconds}s: target tf is finer than source interval ({orig_interval}s). Provide higher-res data to train sub-minute models.")
        return None

    # resample to target timeframe if necessary
    if tf_seconds != orig_interval:
        rule = f"{int(tf_seconds)}S"  # seconds-based rule
        df2 = df.set_index('timestamp').resample(rule).agg({'open':'first','high':'max','low':'min','close':'last','volume':'sum'})
        df2 = df2.dropna().reset_index()
    else:
        df2 = df

    # build labels based on target horizon (we use horizon equal to tf_seconds)
    labeled = build_labels(df2, tf_seconds, tf_seconds)
    if labeled is None:
        print(f"Could not build labels for tf={tf_seconds}s")
        return None

    # feature engineering
    feats = features_from_candles(labeled.set_index('timestamp')[['open','high','low','close','volume']])
    if feats is None or feats.empty:
        print('No features generated (not enough data after rolling windows)')
        return None

    # align labels with features
    labeled_idxed = labeled.set_index('timestamp')
    combined = feats.join(labeled_idxed[['label']], how='inner')
    combined = combined.dropna()
    if combined.empty or combined['label'].nunique() < 2:
        print('Insufficient labeled data/classes to train')
        return None

    feature_cols = ['return','rsi_14','ma_5','ma_20','vol_mean_10']
    X = combined[feature_cols].values
    y = combined['label'].values

    # simple time-series cross-validation and training
    tscv = TimeSeriesSplit(n_splits=3)
    models = []
    for train_idx, test_idx in tscv.split(X):
        X_train, X_test = X[train_idx], X[test_idx]
        y_train, y_test = y[train_idx], y[test_idx]
        dtrain = lgb.Dataset(X_train, label=y_train)
        params = {'objective':'binary','metric':'binary_logloss','verbosity':-1}
        bst = lgb.train(params, dtrain, num_boost_round=200)
        models.append(bst)

    final_model = models[-1]
    return final_model


def main(symbol='AAPL', period='60d', interval='1m', outdir='models'):
    os.makedirs(outdir, exist_ok=True)
    df = download_history(symbol, period=period, interval=interval)

    for tf, seconds in TF_MAP.items():
        print('\n' + '='*40)
        print(f"Training for timeframe {tf} ({seconds}s) ...")
        try:
            model = train_for_tf(symbol, seconds, df)
            if model is not None:
                out_path = os.path.join(outdir, f'model_{tf}.joblib')
                joblib.dump(model, out_path)
                print(f"Saved model -> {out_path}")
            else:
                print(f"Model for {tf} skipped (see logs above)")
        except Exception as e:
            print(f"Error while training {tf}: {e}")


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--symbol', default='AAPL')
    parser.add_argument('--period', default='60d')
    parser.add_argument('--interval', default='1m')
    parser.add_argument('--outdir', default='models')
    args = parser.parse_args()

    main(symbol=args.symbol, period=args.period, interval=args.interval, outdir=args.outdir)
