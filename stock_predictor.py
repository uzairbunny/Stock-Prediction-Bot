import yfinance as yf
import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.svm import SVC
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report
import ta
import warnings
warnings.filterwarnings('ignore')

class AdvancedStockPredictor:
    def __init__(self):
        self.models = {
            'rf': RandomForestClassifier(n_estimators=100, random_state=42),
            'gb': GradientBoostingClassifier(n_estimators=100, random_state=42),
            'svm': SVC(probability=True, random_state=42)
        }
        self.scaler = StandardScaler()
        self.is_trained = False
        
    def fetch_stock_data(self, symbol, period='1y'):
        """Fetch stock data using yfinance with improved error handling"""
        try:
            # Create ticker (newer yfinance handles sessions automatically)
            stock = yf.Ticker(symbol)
            
            # Fetch historical data with auto_adjust explicitly set
            data = stock.history(period=period, auto_adjust=True)
            
            # Check if data is empty or None
            if data is None or len(data) == 0:
                print(f"No data returned for {symbol} with period {period}")
                
                # Try different periods if the requested one fails
                fallback_periods = ['2y', '1y', '6mo', '3mo', '1mo', '5d']
                for fallback_period in fallback_periods:
                    if fallback_period != period:
                        print(f"Trying fallback period: {fallback_period}")
                        try:
                            data = stock.history(period=fallback_period, auto_adjust=True)
                            if data is not None and len(data) > 20:
                                print(f"Successfully got data with period {fallback_period} ({len(data)} rows)")
                                return data
                        except Exception as inner_e:
                            print(f"Failed with period {fallback_period}: {inner_e}")
                            continue
                
                # If all periods fail, try using download function
                print("Trying download function...")
                try:
                    data = yf.download(symbol, period='1mo', progress=False)
                    if data is not None and len(data) > 0:
                        print(f"Download function successful: {len(data)} rows")
                        return data
                except Exception as download_e:
                    print(f"Download function failed: {download_e}")
                
                return None
            
            print(f"Successfully fetched {len(data)} rows for {symbol}")
            return data
            
        except Exception as e:
            print(f"Error fetching data for {symbol}: {e}")
            # Try alternative approach with download function
            try:
                print("Trying download function as backup...")
                data = yf.download(symbol, period='1mo', progress=False)
                if data is not None and len(data) > 0:
                    print(f"Download backup successful: {len(data)} rows")
                    return data
            except Exception as alt_e:
                print(f"Download backup also failed: {alt_e}")
            
            return None
    
    def calculate_technical_indicators(self, data):
        """Calculate comprehensive technical indicators"""
        df = data.copy()
        
        # Price-based indicators
        df['SMA_10'] = ta.trend.sma_indicator(df['Close'], window=10)
        df['SMA_20'] = ta.trend.sma_indicator(df['Close'], window=20)
        df['EMA_12'] = ta.trend.ema_indicator(df['Close'], window=12)
        df['EMA_26'] = ta.trend.ema_indicator(df['Close'], window=26)
        
        # MACD
        df['MACD'] = ta.trend.macd_diff(df['Close'])
        df['MACD_signal'] = ta.trend.macd_signal(df['Close'])
        
        # RSI
        df['RSI'] = ta.momentum.rsi(df['Close'])
        
        # Bollinger Bands
        bb_high = ta.volatility.bollinger_hband(df['Close'])
        bb_low = ta.volatility.bollinger_lband(df['Close'])
        df['BB_width'] = (bb_high - bb_low) / df['Close']
        df['BB_position'] = (df['Close'] - bb_low) / (bb_high - bb_low)
        
        # Stochastic
        df['Stoch_k'] = ta.momentum.stoch(df['High'], df['Low'], df['Close'])
        df['Stoch_d'] = ta.momentum.stoch_signal(df['High'], df['Low'], df['Close'])
        
        # Volume indicators
        df['Volume_SMA'] = df['Volume'].rolling(window=20).mean()
        df['OBV'] = ta.volume.on_balance_volume(df['Close'], df['Volume'])
        
        # Volatility
        df['ATR'] = ta.volatility.average_true_range(df['High'], df['Low'], df['Close'])
        
        # Price action
        df['Price_change'] = df['Close'].pct_change()
        df['High_Low_ratio'] = df['High'] / df['Low']
        df['Close_Open_ratio'] = df['Close'] / df['Open']
        
        return df
    
    def prepare_features(self, data):
        """Prepare features for machine learning"""
        df = self.calculate_technical_indicators(data)
        
        # Create target variable (1 if next day price is higher, 0 otherwise)
        df['Target'] = (df['Close'].shift(-1) > df['Close']).astype(int)
        
        # Select features
        feature_columns = [
            'SMA_10', 'SMA_20', 'EMA_12', 'EMA_26',
            'MACD', 'MACD_signal', 'RSI',
            'BB_width', 'BB_position',
            'Stoch_k', 'Stoch_d',
            'Volume_SMA', 'ATR',
            'Price_change', 'High_Low_ratio', 'Close_Open_ratio'
        ]
        
        # Drop NaN values
        df = df.dropna()
        
        if len(df) == 0:
            return None, None, None
        
        X = df[feature_columns]
        y = df['Target']
        
        return X, y, df
    
    def train_models(self, symbol, period='2y'):
        """Train all models on historical data"""
        data = self.fetch_stock_data(symbol, period)
        if data is None:
            return False, "Failed to fetch data"
        
        X, y, df = self.prepare_features(data)
        if X is None:
            return False, "Failed to prepare features"
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42, stratify=y
        )
        
        # Scale features
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)
        
        # Train models
        results = {}
        for name, model in self.models.items():
            model.fit(X_train_scaled, y_train)
            y_pred = model.predict(X_test_scaled)
            accuracy = accuracy_score(y_test, y_pred)
            results[name] = accuracy
            print(f"{name.upper()} Accuracy: {accuracy:.4f}")
        
        self.is_trained = True
        self.last_data = df
        return True, f"Models trained successfully. Best accuracy: {max(results.values()):.4f}"
    
    def predict(self, symbol, timeframes=['1d', '1w']):
        """Make predictions for different timeframes"""
        if not self.is_trained:
            return None, "Models not trained yet"
        
        # Get recent data
        data = self.fetch_stock_data(symbol, period='3mo')
        if data is None:
            return None, "Failed to fetch recent data"
        
        X, _, df = self.prepare_features(data)
        if X is None:
            return None, "Failed to prepare features"
        
        # Get the most recent features
        latest_features = X.iloc[-1:].values
        latest_features_scaled = self.scaler.transform(latest_features)
        
        # Get predictions from all models
        predictions = {}
        probabilities = {}
        
        for name, model in self.models.items():
            pred = model.predict(latest_features_scaled)[0]
            prob = model.predict_proba(latest_features_scaled)[0]
            predictions[name] = pred
            probabilities[name] = prob[1]  # Probability of price going up
        
        # Ensemble prediction (majority vote with confidence weighting)
        ensemble_prob = np.mean(list(probabilities.values()))
        ensemble_pred = 1 if ensemble_prob > 0.5 else 0
        confidence = abs(ensemble_prob - 0.5) * 2  # Convert to 0-1 scale
        
        # Current price info
        current_price = data['Close'].iloc[-1]
        price_change_24h = ((current_price - data['Close'].iloc[-2]) / data['Close'].iloc[-2]) * 100
        
        result = {
            'symbol': symbol,
            'current_price': current_price,
            'price_change_24h': price_change_24h,
            'prediction': 'UP' if ensemble_pred == 1 else 'DOWN',
            'confidence': confidence,
            'probability_up': ensemble_prob,
            'individual_predictions': predictions,
            'individual_probabilities': probabilities,
            'technical_summary': self.get_technical_summary(df.iloc[-1])
        }
        
        return result, None
    
    def get_technical_summary(self, latest_data):
        """Generate technical analysis summary"""
        summary = {}
        
        # RSI analysis
        rsi = latest_data['RSI']
        if rsi > 70:
            summary['RSI'] = 'Overbought'
        elif rsi < 30:
            summary['RSI'] = 'Oversold'
        else:
            summary['RSI'] = 'Neutral'
        
        # MACD analysis
        macd = latest_data['MACD']
        macd_signal = latest_data['MACD_signal']
        summary['MACD'] = 'Bullish' if macd > macd_signal else 'Bearish'
        
        # Bollinger Bands analysis
        bb_pos = latest_data['BB_position']
        if bb_pos > 0.8:
            summary['BB'] = 'Near Upper Band'
        elif bb_pos < 0.2:
            summary['BB'] = 'Near Lower Band'
        else:
            summary['BB'] = 'Middle Range'
        
        return summary
    
    def get_market_overview(self, symbols):
        """Get overview of multiple stocks"""
        overview = []
        for symbol in symbols:
            try:
                stock = yf.Ticker(symbol)
                info = stock.info
                hist = stock.history(period='2d')
                
                if len(hist) >= 2:
                    current_price = hist['Close'].iloc[-1]
                    prev_price = hist['Close'].iloc[-2]
                    change_pct = ((current_price - prev_price) / prev_price) * 100
                    
                    overview.append({
                        'symbol': symbol,
                        'name': info.get('longName', symbol),
                        'price': current_price,
                        'change': change_pct,
                        'volume': hist['Volume'].iloc[-1] if 'Volume' in hist else 0
                    })
            except Exception as e:
                print(f"Error getting overview for {symbol}: {e}")
                continue
        
        return overview

# Global predictor instance
predictor = AdvancedStockPredictor()
