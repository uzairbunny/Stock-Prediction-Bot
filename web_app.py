from flask import Flask, render_template, request, jsonify
from flask_socketio import SocketIO, emit
import json
import threading
import time
from stock_predictor import predictor

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-here'
socketio = SocketIO(app, cors_allowed_origins="*")

# Popular stocks for quick access
POPULAR_STOCKS = [
    'AAPL', 'GOOGL', 'MSFT', 'AMZN', 'TSLA', 
    'NVDA', 'META', 'NFLX', 'AMD', 'INTC'
]

# Store active predictions
active_predictions = {}

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/predict', methods=['POST'])
def predict_stock():
    try:
        data = request.get_json()
        symbol = data.get('symbol', '').upper()
        
        if not symbol:
            return jsonify({'error': 'Stock symbol is required'}), 400
        
        # Train model if not already trained
        if not predictor.is_trained:
            success, message = predictor.train_models(symbol)
            if not success:
                return jsonify({'error': message}), 500
        
        # Make prediction
        result, error = predictor.predict(symbol)
        if error:
            return jsonify({'error': error}), 500
        
        return jsonify(result)
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/train', methods=['POST'])
def train_model():
    try:
        data = request.get_json()
        symbol = data.get('symbol', '').upper()
        period = data.get('period', '2y')
        
        if not symbol:
            return jsonify({'error': 'Stock symbol is required'}), 400
        
        success, message = predictor.train_models(symbol, period)
        
        return jsonify({
            'success': success,
            'message': message
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/market-overview')
def market_overview():
    try:
        overview = predictor.get_market_overview(POPULAR_STOCKS)
        return jsonify(overview)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/stock-info/<symbol>')
def stock_info(symbol):
    try:
        import yfinance as yf
        stock = yf.Ticker(symbol.upper())
        info = stock.info
        hist = stock.history(period='1mo')
        
        # Basic info
        stock_data = {
            'symbol': symbol.upper(),
            'name': info.get('longName', symbol),
            'sector': info.get('sector', 'N/A'),
            'industry': info.get('industry', 'N/A'),
            'marketCap': info.get('marketCap', 0),
            'peRatio': info.get('trailingPE', 0),
            'dividend': info.get('dividendYield', 0),
            'price_history': []
        }
        
        # Price history for chart
        for date, row in hist.iterrows():
            stock_data['price_history'].append({
                'date': date.strftime('%Y-%m-%d'),
                'price': float(row['Close']),
                'volume': int(row['Volume']) if 'Volume' in row else 0
            })
        
        return jsonify(stock_data)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@socketio.on('connect')
def handle_connect():
    print('Client connected')
    emit('connected', {'message': 'Connected to Stock Prediction Bot'})

@socketio.on('disconnect')
def handle_disconnect():
    print('Client disconnected')

@socketio.on('start_live_updates')
def handle_live_updates(data):
    symbol = data.get('symbol', '').upper()
    if symbol:
        # Start a background thread for live updates
        def live_update_worker():
            while True:
                try:
                    if predictor.is_trained:
                        result, error = predictor.predict(symbol)
                        if not error:
                            socketio.emit('live_prediction', result)
                    time.sleep(30)  # Update every 30 seconds
                except Exception as e:
                    print(f"Error in live updates: {e}")
                    break
        
        thread = threading.Thread(target=live_update_worker)
        thread.daemon = True
        thread.start()

if __name__ == '__main__':
    print("🚀 Starting Advanced Stock Prediction Bot...")
    print("📊 ML Models: Random Forest, Gradient Boosting, SVM")
    print("🔗 Access at: http://localhost:5000")
    print("💡 Features: Real-time predictions, Technical analysis, Market overview")
    socketio.run(app, debug=True, host='0.0.0.0', port=5000)
