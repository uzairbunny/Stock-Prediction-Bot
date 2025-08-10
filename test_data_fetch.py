#!/usr/bin/env python3
"""
Test script to debug yfinance data fetching issues
"""

import yfinance as yf
import pandas as pd
import requests
import time

def test_basic_fetch():
    """Test basic yfinance functionality"""
    print("=== Testing Basic yfinance Fetch ===")
    
    # Popular symbols to test
    test_symbols = ['AAPL', 'GOOGL', 'MSFT', 'AMZN', 'TSLA']
    
    for symbol in test_symbols:
        print(f"\nTesting {symbol}:")
        
        try:
            # Simple fetch
            ticker = yf.Ticker(symbol)
            data = ticker.history(period="1mo")
            
            if data is not None and len(data) > 0:
                print(f"  ✓ Success: {len(data)} rows")
                print(f"  Latest price: ${data['Close'].iloc[-1]:.2f}")
                return True  # If any symbol works, we're good
            else:
                print(f"  ✗ No data returned")
                
        except Exception as e:
            print(f"  ✗ Error: {e}")
    
    return False

def test_with_session():
    """Test with custom session headers"""
    print("\n=== Testing with Custom Session ===")
    
    session = requests.Session()
    session.headers.update({
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
    })
    
    try:
        ticker = yf.Ticker('AAPL', session=session)
        data = ticker.history(period="1mo")
        
        if data is not None and len(data) > 0:
            print(f"✓ Session method works: {len(data)} rows")
            return True
        else:
            print("✗ Session method failed")
            
    except Exception as e:
        print(f"✗ Session method error: {e}")
    
    return False

def test_alternative_periods():
    """Test different time periods"""
    print("\n=== Testing Different Periods ===")
    
    periods = ['5d', '1mo', '3mo', '6mo', '1y', '2y']
    
    for period in periods:
        try:
            ticker = yf.Ticker('AAPL')
            data = ticker.history(period=period)
            
            if data is not None and len(data) > 0:
                print(f"✓ Period {period}: {len(data)} rows")
                return True
            else:
                print(f"✗ Period {period}: No data")
                
        except Exception as e:
            print(f"✗ Period {period}: {e}")
    
    return False

def test_manual_download():
    """Test downloading data directly"""
    print("\n=== Testing Manual Download ===")
    
    try:
        # Use yfinance download function
        data = yf.download('AAPL', period='1mo', progress=False)
        
        if data is not None and len(data) > 0:
            print(f"✓ Manual download works: {len(data)} rows")
            return True
        else:
            print("✗ Manual download failed")
            
    except Exception as e:
        print(f"✗ Manual download error: {e}")
    
    return False

def fix_yfinance_cache():
    """Try to fix yfinance cache issues"""
    print("\n=== Attempting to fix yfinance cache ===")
    
    try:
        import yfinance.utils
        yfinance.utils.clear_cache()
        print("✓ Cache cleared")
        return True
    except:
        print("✗ Could not clear cache")
        return False

if __name__ == "__main__":
    print("Stock Data Fetching Debug Tool")
    print("=" * 40)
    
    # Test methods
    methods = [
        test_basic_fetch,
        test_with_session, 
        test_alternative_periods,
        test_manual_download,
    ]
    
    working_methods = []
    
    for method in methods:
        if method():
            working_methods.append(method.__name__)
            
    print(f"\n=== RESULTS ===")
    if working_methods:
        print("✓ Working methods:")
        for method in working_methods:
            print(f"  - {method}")
    else:
        print("✗ No methods worked - trying cache fix...")
        fix_yfinance_cache()
        
        # Retry basic fetch after cache clear
        print("\nRetrying after cache clear...")
        if test_basic_fetch():
            print("✓ Cache fix worked!")
        else:
            print("✗ Still having issues - network/yfinance problem")
