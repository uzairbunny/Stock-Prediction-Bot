"""
Demo mode with simulated stock data for testing when Yahoo Finance is unavailable
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from stock_predictor import predictor

def generate_mock_stock_data(symbol='AAPL', days=365):
    """Generate realistic mock stock data for testing"""
    
    # Starting values
    start_date = datetime.now() - timedelta(days=days)
    dates = pd.date_range(start=start_date, periods=days, freq='D')
    
    # Simulate realistic stock price movement
    np.random.seed(42)  # For reproducible results
    
    initial_price = 150.0
    prices = [initial_price]
    volumes = []
    
    for i in range(1, days):
        # Random walk with slight upward trend
        change = np.random.normal(0.001, 0.02)  # Small daily changes
        new_price = prices[-1] * (1 + change)
        prices.append(max(new_price, 1.0))  # Prevent negative prices
        
        # Volume (random but realistic)
        volume = np.random.randint(50000000, 150000000)
        volumes.append(volume)
    
    volumes.append(np.random.randint(50000000, 150000000))  # For the first day
    
    # Create DataFrame
    data = pd.DataFrame({
        'Open': [p * np.random.uniform(0.995, 1.005) for p in prices],
        'High': [p * np.random.uniform(1.001, 1.02) for p in prices],
        'Low': [p * np.random.uniform(0.98, 0.999) for p in prices],
        'Close': prices,
        'Volume': volumes
    }, index=dates)
    
    return data

def test_demo_mode():
    """Test the system with mock data"""
    print("🎭 Running Demo Mode with Simulated Data")
    print("=" * 50)
    
    # Generate mock data
    print("\n📊 Generating mock stock data...")
    mock_data = generate_mock_stock_data('DEMO', 500)
    print(f"   ✅ Generated {len(mock_data)} days of data")
    print(f"   📅 Date range: {mock_data.index[0].date()} to {mock_data.index[-1].date()}")
    print(f"   💰 Price range: ${mock_data['Close'].min():.2f} - ${mock_data['Close'].max():.2f}")
    
    try:
        # Test feature preparation
        print("\n2. Preparing features...")
        X, y, df = predictor.prepare_features(mock_data)
        if X is not None:
            print(f"   ✅ Prepared {len(X)} samples with {X.shape[1]} features")
            print(f"   📈 Positive days: {sum(y)} ({sum(y)/len(y)*100:.1f}%)")
            print(f"   📉 Negative days: {len(y)-sum(y)} ({(len(y)-sum(y))/len(y)*100:.1f}%)")
        else:
            print("   ❌ Failed to prepare features")
            return False
        
        # Test model training
        print("\n3. Training models on mock data...")
        
        # Override the fetch_stock_data method temporarily for demo
        original_fetch = predictor.fetch_stock_data
        predictor.fetch_stock_data = lambda symbol, period: mock_data
        
        success, message = predictor.train_models('DEMO', period='2y')
        if success:
            print(f"   ✅ {message}")
        else:
            print(f"   ❌ Training failed: {message}")
            return False
        
        # Test prediction
        print("\n4. Making prediction on mock data...")
        result, error = predictor.predict('DEMO')
        if error is None:
            print(f"   ✅ Prediction: {result['prediction']}")
            print(f"   📈 Current Price: ${result['current_price']:.2f}")
            print(f"   🎯 Confidence: {result['confidence']*100:.1f}%")
            print(f"   📊 Probability UP: {result['probability_up']*100:.1f}%")
            print(f"   📉 24h Change: {result['price_change_24h']:.2f}%")
            
            # Technical indicators
            tech = result['technical_summary']
            print(f"   🔍 Technical Analysis:")
            print(f"      RSI: {tech['RSI']}")
            print(f"      MACD: {tech['MACD']}")
            print(f"      Bollinger Bands: {tech['BB']}")
            
        else:
            print(f"   ❌ Prediction failed: {error}")
            predictor.fetch_stock_data = original_fetch
            return False
        
        # Restore original method
        predictor.fetch_stock_data = original_fetch
        
        print("\n🎉 Demo mode completed successfully!")
        print("\n📝 Note: This was using simulated data.")
        print("   For real predictions, ensure Yahoo Finance is accessible.")
        print("\n🚀 The web application should work properly now.")
        print("   Run: python web_app.py")
        print("   Then open: http://localhost:5000")
        
        return True
        
    except Exception as e:
        print(f"\n❌ Error during demo: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    test_demo_mode()
