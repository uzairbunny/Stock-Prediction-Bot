"""
Quick test script for the stock prediction system
Run this to verify everything works before starting the web app
"""

import sys
import traceback
from stock_predictor import predictor

def test_predictor():
    print("🤖 Testing Advanced Stock Prediction System")
    print("=" * 50)
    
    # Test with Apple stock
    symbol = "AAPL"
    print(f"\n📊 Testing with {symbol}...")
    
    try:
        # Test data fetching
        print("1. Fetching stock data...")
        data = predictor.fetch_stock_data(symbol, period='1y')
        if data is not None and len(data) > 0:
            print(f"   ✅ Successfully fetched {len(data)} days of data")
            print(f"   📅 Date range: {data.index[0].date()} to {data.index[-1].date()}")
        else:
            print("   ❌ Failed to fetch data or empty dataset")
            print("   🔍 Trying different date range...")
            # Try with maximum period
            data = predictor.fetch_stock_data(symbol, period='max')
            if data is not None and len(data) > 100:
                print(f"   ✅ Got {len(data)} days with max period")
            else:
                print("   ❌ Still no data - checking internet connection...")
                # Try a simple test
                import requests
                try:
                    response = requests.get('https://finance.yahoo.com', timeout=10)
                    print("   🌐 Internet connection OK")
                    print("   ⚠️  Yahoo Finance may be having issues or symbol invalid")
                except:
                    print("   ❌ No internet connection")
                return False
        
        # Test feature preparation
        print("2. Preparing features...")
        X, y, df = predictor.prepare_features(data)
        if X is not None:
            print(f"   ✅ Prepared {len(X)} samples with {X.shape[1]} features")
        else:
            print("   ❌ Failed to prepare features")
            return False
        
        # Test model training
        print("3. Training models...")
        success, message = predictor.train_models(symbol, period='1y')
        if success:
            print(f"   ✅ {message}")
        else:
            print(f"   ❌ Training failed: {message}")
            return False
        
        # Test prediction
        print("4. Making prediction...")
        result, error = predictor.predict(symbol)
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
            return False
        
        # Test market overview
        print("5. Testing market overview...")
        overview = predictor.get_market_overview(['AAPL', 'GOOGL', 'MSFT'])
        if overview:
            print(f"   ✅ Retrieved data for {len(overview)} stocks")
            for stock in overview[:3]:
                print(f"      {stock['symbol']}: ${stock['price']:.2f} ({stock['change']:+.2f}%)")
        else:
            print("   ❌ Failed to get market overview")
            return False
        
        print("\n🎉 All tests passed! The system is ready to use.")
        print("\n🚀 Start the web application by running:")
        print("   python web_app.py")
        print("   Then open: http://localhost:5000")
        
        return True
        
    except Exception as e:
        print(f"\n❌ Error during testing: {str(e)}")
        print("\nFull traceback:")
        traceback.print_exc()
        return False

if __name__ == "__main__":
    test_predictor()
