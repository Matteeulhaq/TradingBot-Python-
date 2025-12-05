# How to Get Binance Testnet API Keys

This guide will walk you through the process of obtaining API keys from Binance Testnet for use with the TradingView webhook trading bot.

## Prerequisites

- A web browser
- An email address (for account creation)

## Step-by-Step Instructions

### Step 1: Access Binance Testnet

1. Open your web browser and navigate to:
   ```
   https://testnet.binance.vision/
   ```

2. You will see the Binance Testnet homepage with options to access Spot Testnet, Futures Testnet, etc.

### Step 2: Create or Log In to Your Account

1. **If you don't have an account:**
   - Click on **"Spot Testnet"** or navigate directly to:
     ```
     https://testnet.binance.vision/
     ```
   - Click on **"Register"** or **"Sign Up"**
   - Enter your email address
   - Complete the registration process
   - Verify your email if required

2. **If you already have an account:**
   - Click on **"Login"**
   - Enter your email and password

### Step 3: Access API Management

1. After logging in, look for the **"API Management"** section in the navigation menu
   - This is typically found in the user menu (top right corner) or in the account settings
   - Alternatively, navigate directly to:
     ```
     https://testnet.binance.vision/en/my/api
     ```

2. You may be prompted to verify your identity or set up 2FA (Two-Factor Authentication) - follow the prompts if needed

### Step 4: Create a New API Key

1. In the API Management page, click on **"Create API"** or **"Generate API Key"** button

2. You will be asked to:
   - **Label/Name your API key** (e.g., "TradingView Bot", "Webhook Server")
   - **Set API restrictions** (optional, but recommended for security):
     - IP address restrictions
     - API permissions

3. **Important: Enable the following permissions:**
   - ✅ **Enable Spot & Margin Trading** (REQUIRED)
   - ❌ You can leave other permissions disabled for security

4. Click **"Create"** or **"Generate"**

### Step 5: Save Your API Keys

⚠️ **CRITICAL: Save your keys immediately!**

After creating the API key, Binance will display:
- **API Key** (a long string of characters)
- **Secret Key** (another long string of characters)

**Important Notes:**
- The **Secret Key** is shown **ONLY ONCE** - if you close the page, you cannot retrieve it again
- Copy both keys and save them securely
- You will need to create a new API key if you lose the secret key

### Step 6: Configure Your Environment Variables

You have two options to set up your API keys:

#### Option A: Using .env File (Recommended for Local Development)

1. Copy the `.env.example` file to create a `.env` file:
   ```bash
   # Windows (PowerShell)
   Copy-Item .env.example .env
   
   # Windows (CMD)
   copy .env.example .env
   
   # Linux/Mac
   cp .env.example .env
   ```

2. Open the `.env` file in a text editor

3. Replace the placeholder values with your actual API keys:
   ```
   BINANCE_TESTNET_API_KEY=your_actual_api_key_here
   BINANCE_TESTNET_SECRET_KEY=your_actual_secret_key_here
   ```

4. Save the file

5. **Important:** Make sure `.env` is in your `.gitignore` file to prevent committing your keys to version control

#### Option B: Set System Environment Variables

**Windows (PowerShell):**
```powershell
$env:BINANCE_TESTNET_API_KEY="your_actual_api_key_here"
$env:BINANCE_TESTNET_SECRET_KEY="your_actual_secret_key_here"
```

**Windows (CMD):**
```cmd
set BINANCE_TESTNET_API_KEY=your_actual_api_key_here
set BINANCE_TESTNET_SECRET_KEY=your_actual_secret_key_here
```

**Linux/Mac:**
```bash
export BINANCE_TESTNET_API_KEY="your_actual_api_key_here"
export BINANCE_TESTNET_SECRET_KEY="your_actual_secret_key_here"
```

**Note:** For permanent environment variables on Windows:
- Search for "Environment Variables" in Windows settings
- Add new system/user variables
- Restart your terminal/IDE after setting

### Step 7: Get Testnet Funds (Optional but Recommended)

To test your trading bot, you'll need testnet funds:

1. Navigate to the **Testnet Faucet**:
   ```
   https://testnet.binance.vision/faucet/binance
   ```

2. Enter your testnet wallet address or use the provided faucet to get free testnet tokens

3. You can request testnet funds for various cryptocurrencies (BTC, ETH, USDT, etc.)

### Step 8: Verify Your Setup

1. Make sure your `.env` file or environment variables are set correctly

2. Run the trading bot:
   ```bash
   python trading_bot.py
   ```

3. Check the console output - it should start without errors about missing API keys

4. Test the connection with a health check:
   ```bash
   curl http://localhost:5000/health
   ```

## Security Best Practices

1. **Never share your API keys** with anyone
2. **Never commit `.env` files** to version control (add to `.gitignore`)
3. **Use IP restrictions** if your server has a static IP
4. **Only enable necessary permissions** (Spot & Margin Trading only)
5. **Rotate your keys periodically** if you suspect they may be compromised
6. **Use Testnet keys only** - Never use production Binance API keys for testing

## Troubleshooting

### "API keys not set" error
- Verify your environment variables are set correctly
- Check that variable names match exactly: `BINANCE_TESTNET_API_KEY` and `BINANCE_TESTNET_SECRET_KEY`
- If using `.env` file, ensure `python-dotenv` is installed: `pip install python-dotenv`
- Restart your terminal/IDE after setting environment variables

### "Invalid API-key" error
- Verify you copied the entire API key (no extra spaces or line breaks)
- Check that you're using Testnet API keys, not production keys
- Ensure the API key hasn't been deleted or revoked

### "Signature does not match" error
- Verify your Secret Key is correct
- Check for any extra spaces when copying the secret key
- Ensure you're using the correct secret key for the API key

### "Insufficient permissions" error
- Go back to API Management in Binance Testnet
- Edit your API key
- Ensure "Spot & Margin Trading" permission is enabled
- Save the changes

## Additional Resources

- **Binance Testnet Documentation:** https://testnet.binance.vision/
- **Binance API Documentation:** https://binance-docs.github.io/apidocs/spot/en/
- **API Management Page:** https://testnet.binance.vision/en/my/api

## Quick Reference

**Testnet URLs:**
- Homepage: https://testnet.binance.vision/
- API Management: https://testnet.binance.vision/en/my/api
- Faucet: https://testnet.binance.vision/faucet/binance

**Required Environment Variables:**
```
BINANCE_TESTNET_API_KEY=your_api_key
BINANCE_TESTNET_SECRET_KEY=your_secret_key
```

---

**Need Help?** If you encounter any issues, check the troubleshooting section above or refer to the main README.md file.

