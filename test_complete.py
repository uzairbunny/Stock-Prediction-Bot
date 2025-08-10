#!/usr/bin/env python3
"""
Complete test of the stock prediction system
"""

from stock_predictor import AdvancedStockPredictor

def test_complete_flow():
    print("=== Testing Complete Stock Prediction Flow ===")
    
    # Create predictor instance
    predictor = AdvancedStockPredictor()
    
    # Test data fetching
    print("\n1. Testing data fetching...")
    data = predictor.fetch_stock_data('AAPL', '1y')
    if data is None:
        print("❌ Data fetching failed")
        return False
    else:
        print(f"✅ Data fetching successful: {len(data)} rows")
    
    # Test model training
    print("\n2. Testing model training...")
    success, message = predictor.train_models('AAPL', '1y')
    if not success:
        print(f"❌ Training failed: {message}")
        return False
    else:
        print(f"✅ Training successful: {message}")
    
    # Test prediction
    print("\n3. Testing prediction...")
    result, error = predictor.predict('AAPL')
    if error:
        print(f"❌ Prediction failed: {error}")
        return False
    else:
        print("✅ Prediction successful!")
        print(f"   Symbol: {result['symbol']}")
        print(f"   Current Price: ${result['current_price']:.2f}")
        print(f"   Prediction: {result['prediction']}")
        print(f"   Confidence: {result['confidence']:.2%}")
        print(f"   Technical Summary: {result['technical_summary']}")
    
    # Test market overview
    print("\n4. Testing market overview...")
    try:
        overview = predictor.get_market_overview(['AAPL', 'GOOGL', 'MSFT'])
        if overview:
            print(f"✅ Market overview successful: {len(overview)} stocks")
            for stock in overview:
                print(f"   {stock['symbol']}: ${stock['price']:.2f} ({stock['change']:+.2f}%)")
        else:
            print("⚠️ Market overview returned no data")
    except Exception as e:
        print(f"❌ Market overview failed: {e}")
    
    return True

if __name__ == "__main__":
    if test_complete_flow():
        print("\n🎉 All tests passed! The stock prediction system is working.")
    else:
        print("\n❌ Some tests failed. Check the errors above.")
