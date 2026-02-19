# Binance Futures Testnet Trading Bot

A Python application to place **Market** and **Limit** orders on Binance Futures Testnet (USDT-M). Built for the trading bot application task.

## Features

- ✅ **Market** and **Limit** order support
- ✅ **BUY** and **SELL** sides
- ✅ CLI with argument validation (argparse)
- ✅ Structured code: separate client/API layer and CLI layer
- ✅ Logging of API requests, responses, and errors to log file
- ✅ Exception handling (invalid input, API errors, network failures)
- ✅ Clear output: order summary, response details, success/failure messages

## Prerequisites

- Python 3.8+
- Binance Futures Testnet account
- API credentials from [testnet.binancefuture.com](https://testnet.binancefuture.com)

## Setup

### 1. Register on Binance Futures Testnet

1. Go to [https://testnet.binancefuture.com](https://testnet.binancefuture.com)
2. Sign up / Log in (use your Binance credentials or create a test account)
3. Navigate to **API Management**
4. Create a new API key
5. Copy your **API Key** and **Secret Key**

### 2. Clone / Extract the project

```bash
cd trading_bot
```

### 3. Create virtual environment (recommended)

```bash
python -m venv venv

# Windows (PowerShell)
.\venv\Scripts\Activate.ps1

# Windows (CMD)
venv\Scripts\activate.bat

# Linux / macOS
source venv/bin/activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Set API credentials

**Windows (PowerShell):**
```powershell
$env:BINANCE_API_KEY='your_api_key_here'
$env:BINANCE_API_SECRET='your_api_secret_here'
```

**Windows (CMD):**
```cmd
set BINANCE_API_KEY=your_api_key_here
set BINANCE_API_SECRET=your_api_secret_here
```

**Linux / macOS (Bash):**
```bash
export BINANCE_API_KEY='your_api_key_here'
export BINANCE_API_SECRET='your_api_secret_here'
```

## How to Run

### Market Order

Buy 0.001 BTC at market price:
```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
```

Sell 0.001 BTC at market price:
```bash
python cli.py --symbol BTCUSDT --side SELL --type MARKET --quantity 0.001
```

### Limit Order

Buy 0.001 BTC when price reaches 50000 USDT:
```bash
python cli.py --symbol BTCUSDT --side BUY --type LIMIT --quantity 0.001 --price 50000
```

Sell 0.001 BTC when price reaches 100000 USDT:
```bash
python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 100000
```

### Short options

```bash
python cli.py -s BTCUSDT -t MARKET -q 0.001 --side BUY
python cli.py -s BTCUSDT -t LIMIT -q 0.001 -p 50000 --side SELL
```

## Output Example

**Order Request Summary:**
```
==================================================
ORDER REQUEST SUMMARY
==================================================
  Symbol:   BTCUSDT
  Side:     BUY
  Type:     MARKET
  Quantity: 0.001
==================================================
```

**Success Response:**
```
[OK] SUCCESS - Order placed successfully

--- Order Response ---
Order ID:      12345678
Client Order:  abc123xyz
Status:        FILLED
Symbol:        BTCUSDT
Side:          BUY
Type:          MARKET
Orig Qty:      0.001
Executed Qty:  0.001
Avg Price:     97500.50
```

## Log Files

Logs are written to the `logs/` directory with daily rotation:
- `logs/trading_bot_YYYYMMDD.log`

**Sample log files** (included for reference):
- `logs/sample_MARKET_order.log` - Example MARKET order log
- `logs/sample_LIMIT_order.log` - Example LIMIT order log

**To generate your own log files** for submission:
1. Set your API credentials (see Setup above)
2. Run a MARKET order: `python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001`
3. Run a LIMIT order: `python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 50000`
4. Log files will be in `logs/trading_bot_YYYYMMDD.log` (current date)

## Project Structure

```
trading_bot/
├── bot/
│   ├── __init__.py
│   ├── client.py         # Binance Futures API client wrapper
│   ├── orders.py         # Order placement logic
│   ├── validators.py     # Input validation
│   ├── exceptions.py     # Custom exceptions
│   └── logging_config.py # Logging setup
├── cli.py                # CLI entry point
├── logs/                 # Log files (created on first run)
├── README.md
└── requirements.txt
```

## Assumptions

1. **One-way Mode**: Uses default `positionSide: BOTH` (Hedge Mode not used)
2. **timeInForce**: LIMIT orders use `GTC` (Good Till Cancel)
3. **Testnet only**: Uses `https://testnet.binancefuture.com` - no mainnet support
4. **USDT-M**: Only USDT-Margined futures (not Coin-M)
5. **Credentials**: Must be set via environment variables (not passed as CLI args for security)

## Error Handling

| Error Type | Example | Handling |
|------------|---------|----------|
| Invalid symbol | `XYZ` (too short) | Validation error, clear message |
| Invalid side | `BUYY` | Validation error |
| Missing price | LIMIT without --price | Validation error |
| API error | Insufficient balance | API error with code and message |
| Network failure | Timeout, no connection | Network error message |

## Requirements

- `requests` - HTTP client for API calls (no python-binance dependency)

## License

MIT
