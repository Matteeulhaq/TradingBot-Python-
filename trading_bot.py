"""
TradingView Webhook Server for Binance Testnet Trading Bot

This Flask server receives webhook alerts from TradingView and executes
market orders on Binance Spot Testnet.
"""

from flask import Flask, request, jsonify, render_template
from binance.client import Client
from binance.exceptions import BinanceAPIException
import json
import os
from datetime import datetime

# Try to load environment variables from .env file (optional)
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass  # python-dotenv not installed, use system environment variables

# Constants
TRADE_SIZE_QUOTE = 10  # USDT amount for quote order quantity
TRADE_HISTORY_FILE = 'trade_history.json'

# Initialize Flask app
app = Flask(__name__)

# Load API credentials from environment variables
API_KEY = os.getenv('BINANCE_TESTNET_API_KEY')
SECRET_KEY = os.getenv('BINANCE_TESTNET_SECRET_KEY')

# Validate API keys are set
if not API_KEY or not SECRET_KEY:
    raise ValueError(
        "BINANCE_TESTNET_API_KEY and BINANCE_TESTNET_SECRET_KEY must be set as environment variables"
    )

# Initialize Binance client with testnet base URL
client = Client(
    api_key=API_KEY,
    api_secret=SECRET_KEY,
    testnet=True  # This sets the base URL to https://testnet.binance.vision
)


def get_trade_history():
    """
    Read and return trade history from JSON file.
    
    Returns:
        list: List of trade records, or empty list if file doesn't exist or is invalid
    """
    if os.path.exists(TRADE_HISTORY_FILE):
        try:
            with open(TRADE_HISTORY_FILE, 'r') as f:
                trade_history = json.load(f)
                return trade_history if isinstance(trade_history, list) else []
        except (json.JSONDecodeError, IOError) as e:
            print(f"Error reading trade_history.json: {e}")
            return []
    return []


def log_trade(trade_data):
    """
    Append trade data to trade_history.json file.
    
    Args:
        trade_data (dict): Trade execution response data to log
    """
    # Read existing trade history or initialize empty list
    if os.path.exists(TRADE_HISTORY_FILE):
        try:
            with open(TRADE_HISTORY_FILE, 'r') as f:
                trade_history = json.load(f)
        except (json.JSONDecodeError, IOError):
            trade_history = []
    else:
        trade_history = []
    
    # Add timestamp to trade data
    trade_data['logged_at'] = datetime.now().isoformat()
    
    # Append new trade
    trade_history.append(trade_data)
    
    # Write back to file
    try:
        with open(TRADE_HISTORY_FILE, 'w') as f:
            json.dump(trade_history, f, indent=2)
    except IOError as e:
        print(f"Error writing to trade_history.json: {e}")


def execute_trade(signal, symbol, strategy_id):
    """
    Execute a market order on Binance Testnet.
    
    Args:
        signal (str): 'buy' or 'sell'
        symbol (str): Trading pair symbol (e.g., 'BTCUSDT')
        strategy_id (str): Strategy identifier from TradingView
        
    Returns:
        dict: Order response from Binance API
        
    Raises:
        BinanceAPIException: If order execution fails
        ValueError: If signal is invalid
    """
    signal = signal.lower()
    
    if signal == 'buy':
        # Use quoteOrderQty for market buy orders
        order = client.create_order(
            symbol=symbol,
            side=Client.SIDE_BUY,
            type=Client.ORDER_TYPE_MARKET,
            quoteOrderQty=TRADE_SIZE_QUOTE
        )
    elif signal == 'sell':
        # For sell orders, we need to use quantity (base asset)
        # Using a fixed small quantity suitable for testnet
        # Alternative: could calculate from quote amount, but using fixed for simplicity
        order = client.create_order(
            symbol=symbol,
            side=Client.SIDE_SELL,
            type=Client.ORDER_TYPE_MARKET,
            quantity=0.001  # Fixed small quantity for testnet
        )
    else:
        raise ValueError(f"Invalid signal: {signal}. Must be 'buy' or 'sell'")
    
    # Add strategy_id to order response for logging
    order['strategy_id'] = strategy_id
    order['signal'] = signal
    
    return order


@app.route('/webhook', methods=['POST'])
def webhook():
    """
    Handle incoming webhook requests from TradingView.
    
    Expected JSON payload:
    {
        "signal": "buy" or "sell",
        "symbol": "BTCUSDT",
        "exchange": "BINANCE",
        "price": 60000.0,
        "strategy_id": "LongEntry_1"
    }
    """
    try:
        # Parse JSON payload
        payload = request.get_json()
        
        if not payload:
            return jsonify({'error': 'No JSON payload received'}), 400
        
        # Extract required fields
        signal = payload.get('signal')
        symbol = payload.get('symbol')
        exchange = payload.get('exchange')
        price = payload.get('price')
        strategy_id = payload.get('strategy_id')
        
        # Validate required fields
        if not all([signal, symbol, strategy_id]):
            return jsonify({
                'error': 'Missing required fields: signal, symbol, and strategy_id are required'
            }), 400
        
        # Log incoming webhook to console
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        print(f"[{timestamp}] Webhook received - Signal: {signal}, Symbol: {symbol}, "
              f"Exchange: {exchange}, Price: {price}, Strategy: {strategy_id}")
        
        # Execute trade
        try:
            order_response = execute_trade(signal, symbol, strategy_id)
            
            # Log successful trade to file
            log_trade(order_response)
            
            # Log success to console
            print(f"[{timestamp}] Trade executed successfully - Order ID: {order_response.get('orderId')}")
            
            return jsonify({
                'status': 'success',
                'message': 'Trade executed successfully',
                'order_id': order_response.get('orderId'),
                'symbol': symbol,
                'signal': signal
            }), 200
            
        except BinanceAPIException as e:
            # Handle Binance API errors
            error_msg = f"Binance API Error: {e.message} (Code: {e.code})"
            print(f"[{timestamp}] Trade execution failed - {error_msg}")
            
            return jsonify({
                'status': 'error',
                'message': error_msg,
                'symbol': symbol,
                'signal': signal
            }), 500
            
        except ValueError as e:
            # Handle invalid signal errors
            error_msg = f"Invalid request: {str(e)}"
            print(f"[{timestamp}] Trade execution failed - {error_msg}")
            
            return jsonify({
                'status': 'error',
                'message': error_msg,
                'symbol': symbol,
                'signal': signal
            }), 500
            
    except Exception as e:
        # Handle any other unexpected errors
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        error_msg = f"Unexpected error: {str(e)}"
        print(f"[{timestamp}] Webhook processing failed - {error_msg}")
        
        return jsonify({
            'status': 'error',
            'message': error_msg
        }), 500


@app.route('/')
def index():
    """Homepage dashboard."""
    return render_template('index.html')


@app.route('/trades')
def trades():
    """Trade history page."""
    trade_history = get_trade_history()
    return render_template('trades.html', trades=trade_history)


@app.route('/api/trades', methods=['GET'])
def api_trades():
    """API endpoint to get trade history as JSON."""
    trade_history = get_trade_history()
    return jsonify({'trades': trade_history}), 200


@app.route('/api/status', methods=['GET'])
def api_status():
    """API endpoint to get server status."""
    return jsonify({
        'status': 'healthy',
        'service': 'TradingView Webhook Bot',
        'trade_size_quote': TRADE_SIZE_QUOTE
    }), 200


@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint."""
    return jsonify({'status': 'healthy', 'service': 'TradingView Webhook Bot'}), 200


if __name__ == '__main__':
    print("Starting TradingView Webhook Server...")
    print(f"Trade size (quote): {TRADE_SIZE_QUOTE} USDT")
    print("Server running on http://localhost:5000")
    print("Webhook endpoint: http://localhost:5000/webhook")
    print("Dashboard: http://localhost:5000/")
    print("Trade History: http://localhost:5000/trades")
    app.run(host='0.0.0.0', port=5000, debug=True)

