# Trading Bot - Binance Futures Testnet (USDT-M)

This project is a simplified Python trading bot for placing **MARKET** and **LIMIT** orders on Binance Futures Testnet.

## Features

- Places `MARKET` and `LIMIT` orders on Binance Futures Testnet (`https://testnet.binancefuture.com`)
- Supports both sides: `BUY` and `SELL`
- CLI input with validation for:
  - symbol
  - side
  - order type
  - quantity
  - price (required for LIMIT)
- Clear terminal output:
  - order request summary
  - order response details (`orderId`, `status`, `executedQty`, `avgPrice` when available)
  - success/failure message
- Structured code:
  - API/client layer
  - order logic layer
  - validation layer
  - CLI layer
- Logging to file for:
  - API requests
  - API responses
  - errors
- Exception handling for validation, network, and API failures

## Project Structure

```text
trading_bot/
  bot/
    __init__.py
    client.py
    exceptions.py
    logging_config.py
    orders.py
    validators.py
  logs/
    sample_limit_order.log
    sample_market_order.log
  cli.py
  README.md
  requirements.txt
```

## Setup

1. Create and activate a Binance Futures Testnet account.
2. Generate testnet API credentials.
3. In terminal, go to project folder:

```bash
cd trading_bot
```

4. Install dependencies:

```bash
pip install -r requirements.txt
```

5. Set API credentials (recommended via environment variables):

Windows PowerShell:

```powershell
$env:BINANCE_TESTNET_API_KEY="your_key"
$env:BINANCE_TESTNET_API_SECRET="your_secret"
```

## Run Examples

### MARKET BUY

```bash
python cli.py --symbol BTCUSDT --side BUY --order-type MARKET --quantity 0.001
```

### MARKET SELL

```bash
python cli.py --symbol BTCUSDT --side SELL --order-type MARKET --quantity 0.001
```

### LIMIT BUY

```bash
python cli.py --symbol BTCUSDT --side BUY --order-type LIMIT --quantity 0.001 --price 30000
```

### LIMIT SELL

```bash
python cli.py --symbol BTCUSDT --side SELL --order-type LIMIT --quantity 0.001 --price 70000
```

### Dry Run (validation + output only, no API call)

```bash
python cli.py --symbol BTCUSDT --side BUY --order-type LIMIT --quantity 0.001 --price 50000 --dry-run
```

### Simulate (realistic demo response, clearly labeled, no API call)

```bash
python cli.py --symbol BTCUSDT --side SELL --order-type MARKET --quantity 0.001 --simulate
```

## Logs

- Runtime log file default: `logs/app.log`
- Sample logs included:
  - `logs/sample_market_order.log`
  - `logs/sample_limit_order.log`

## Assumptions

- The account has sufficient testnet balance/margin.
- User has permissions enabled for Futures Testnet trading.
- Symbol and quantity precision must match Binance rules for the selected contract.

## Notes

- Base URL used by this app: `https://testnet.binancefuture.com`
- For `LIMIT` orders, `timeInForce` is set to `GTC`.
