# TradingView Webhook Server for Binance Testnet

A Flask-based webhook server that receives trading signals from TradingView and executes market orders on Binance Spot Testnet.

## Features

- Receives POST webhook requests from TradingView
- Executes market BUY/SELL orders on Binance Testnet
- Logs all webhook requests to console
- Saves successful trade executions to `trade_history.json`
- Comprehensive error handling with appropriate HTTP status codes
- Uses quote order quantity for market buys (10 USDT by default)

## Prerequisites

- Python 3.7 or higher
- Binance Testnet account and API keys
- TradingView account with webhook alerts configured

## Installation

1. **Clone or download this repository**

2. **Install required dependencies:**
   ```bash
   pip install flask python-binance python-dotenv
   ```

3. **Get Binance Testnet API Keys:**
   - Visit https://testnet.binance.vision/
   - Create an account or log in
   - Generate API key and secret key
   - Make sure to enable Spot & Margin Trading permissions

4. **Set up environment variables:**

   **Option A: Using .env file (Recommended)**
   - Copy `.env.example` to `.env`:
     ```bash
     copy .env.example .env
     ```
   - Edit `.env` and add your API keys:
     ```
     BINANCE_TESTNET_API_KEY=your_actual_api_key
     BINANCE_TESTNET_SECRET_KEY=your_actual_secret_key
     ```
   - Install `python-dotenv` if using this method:
     ```bash
     pip install python-dotenv
     ```
   - Modify `trading_bot.py` to load from .env (add at top):
     ```python
     from dotenv import load_dotenv
     load_dotenv()
     ```

   **Option B: Set environment variables directly**
   
   **Windows (CMD):**
   ```cmd
   set BINANCE_TESTNET_API_KEY=your_api_key_here
   set BINANCE_TESTNET_SECRET_KEY=your_secret_key_here
   ```
   
   **Windows (PowerShell):**
   ```powershell
   $env:BINANCE_TESTNET_API_KEY="your_api_key_here"
   $env:BINANCE_TESTNET_SECRET_KEY="your_secret_key_here"
   ```
   
   **Linux/Mac:**
   ```bash
   export BINANCE_TESTNET_API_KEY=your_api_key_here
   export BINANCE_TESTNET_SECRET_KEY=your_secret_key_here
   ```

## Running the Server

1. **Start the Flask server:**
   ```bash
   python trading_bot.py
   ```

2. **The server will start on:**
   - URL: `http://localhost:5000`
   - Webhook endpoint: `http://localhost:5000/webhook`

3. **For production use, consider using a WSGI server like Gunicorn:**
   ```bash
   pip install gunicorn
   gunicorn -w 4 -b 0.0.0.0:5000 trading_bot:app
   ```

## TradingView Webhook Configuration

In your TradingView alert, use the following webhook URL:
```
http://your-server-ip:5000/webhook
```

For local testing with ngrok (to expose localhost):
```bash
ngrok http 5000
```
Then use the ngrok URL in TradingView.

### Expected JSON Payload Format

Your TradingView alert should send a JSON payload in this format:

```json
{
  "signal": "buy",
  "symbol": "BTCUSDT",
  "exchange": "BINANCE",
  "price": 60000.0,
  "strategy_id": "LongEntry_1"
}
```

**Field Descriptions:**
- `signal`: Must be `"buy"` or `"sell"` (case-insensitive)
- `symbol`: Trading pair symbol (e.g., `"BTCUSDT"`, `"ETHUSDT"`)
- `exchange`: Exchange name (informational, not used in execution)
- `price`: Current price (informational, not used in execution)
- `strategy_id`: Unique identifier for the trading strategy

### TradingView Alert Message Template

Use this in your TradingView alert message:
```json
{
  "signal": "{{strategy.order.action}}",
  "symbol": "{{ticker}}",
  "exchange": "BINANCE",
  "price": {{close}},
  "strategy_id": "{{strategy.order.contract_name}}_{{strategy.order.id}}"
}
```

**Note:** For `signal`, you may need to map TradingView's action:
- `"{{strategy.order.action}}"` returns "buy" or "sell"
- If it returns "entry" or "exit", you'll need to map accordingly

## Trade Execution Details

- **BUY Orders:** Uses `quoteOrderQty` of 10 USDT (configurable via `TRADE_SIZE_QUOTE` constant)
- **SELL Orders:** Uses a fixed quantity of 0.001 base asset (suitable for testnet)
- **Order Type:** MARKET orders only
- **Exchange:** Binance Spot Testnet (`https://testnet.binance.vision`)

## Logging

### Console Logging
All incoming webhook requests are logged to the console with:
- Timestamp
- Signal type
- Symbol
- Exchange
- Price
- Strategy ID

### Trade History File
Successful trade executions are logged to `trade_history.json` with:
- Order ID
- Symbol
- Side (BUY/SELL)
- Order status
- Fills information
- Strategy ID
- Timestamp

## Error Handling

The server handles various error scenarios:

- **400 Bad Request:** Missing or invalid JSON payload
- **500 Internal Server Error:** 
  - Binance API errors (invalid symbol, insufficient balance, etc.)
  - Invalid signal type
  - Network errors
  - Other unexpected errors

All errors are logged to the console with detailed messages.

## Testing

### Test with curl

**Test BUY order:**
```bash
curl -X POST http://localhost:5000/webhook \
  -H "Content-Type: application/json" \
  -d '{
    "signal": "buy",
    "symbol": "BTCUSDT",
    "exchange": "BINANCE",
    "price": 60000.0,
    "strategy_id": "test_buy_1"
  }'
```

**Test SELL order:**
```bash
curl -X POST http://localhost:5000/webhook \
  -H "Content-Type: application/json" \
  -d '{
    "signal": "sell",
    "symbol": "BTCUSDT",
    "exchange": "BINANCE",
    "price": 60000.0,
    "strategy_id": "test_sell_1"
  }'
```

**Health check:**
```bash
curl http://localhost:5000/health
```

## Configuration

You can modify the following constants in `trading_bot.py`:

- `TRADE_SIZE_QUOTE`: Quote order quantity for BUY orders (default: 10 USDT)
- `TRADE_HISTORY_FILE`: Name of the trade history JSON file (default: `trade_history.json`)

## Security Notes

⚠️ **Important Security Considerations:**

1. **Never commit `.env` file** to version control
2. **Use Testnet API keys only** - This bot is designed for testing
3. **For production use:**
   - Use HTTPS (not HTTP)
   - Implement authentication/authorization
   - Use proper secret management
   - Add rate limiting
   - Validate webhook signatures if TradingView supports it
4. **Test thoroughly** on Testnet before considering any production deployment

## Troubleshooting

### "API keys not set" error
- Ensure environment variables are set correctly
- Check that variable names match exactly: `BINANCE_TESTNET_API_KEY` and `BINANCE_TESTNET_SECRET_KEY`

### "Invalid symbol" error
- Verify the symbol format (e.g., `BTCUSDT` not `BTC/USDT`)
- Check that the symbol is available on Binance Spot Testnet

### "Insufficient balance" error
- Deposit testnet funds to your Binance Testnet account
- Visit https://testnet.binance.vision/faucet/binance to get testnet funds

### Webhook not receiving requests
- Check firewall settings
- Verify the server is running and accessible
- For local testing, use ngrok or similar tunneling service
- Check TradingView alert logs for delivery status

## License

This project is provided as-is for educational and testing purposes.

## Support

For issues related to:
- **Binance API:** Check [Binance API Documentation](https://binance-docs.github.io/apidocs/spot/en/)
- **Flask:** Check [Flask Documentation](https://flask.palletsprojects.com/)
- **TradingView:** Check [TradingView Webhooks](https://www.tradingview.com/support/solutions/43000529348-webhooks/)

