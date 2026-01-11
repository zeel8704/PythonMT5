# MT5 Trading Bot

A fully engineered Python trading bot for MetaTrader 5 (MT5) with comprehensive error handling, logging, and trading operations.

## Features

- **Connection Management**: Secure connection to MT5 terminal with proper initialization
- **Trading Operations**: Open BUY/SELL orders, close positions, manage orders
- **Risk Management**: Configurable stop loss and take profit levels
- **Account Management**: Get account info, positions, and orders
- **Historical Data**: Retrieve historical price data
- **Logging**: Comprehensive logging system for debugging and monitoring
- **Error Handling**: Robust error handling throughout the codebase
- **Configuration**: JSON-based configuration for easy customization

## Installation

1. **Install MetaTrader 5 Terminal**
   - Download and install MT5 from your broker or [MetaQuotes website](https://www.metatrader5.com/)

2. **Install Python Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure the Bot**
   - Edit `config/config.json` with your MT5 credentials:
     ```json
     {
         "mt5": {
             "login": YOUR_LOGIN,
             "password": "YOUR_PASSWORD",
             "server": "YOUR_SERVER",
             "path": ""
         },
         "trading": {
             "default_symbol": "BTCUSD",
             "default_volume": 0.01,
             "default_deviation": 20,
             "default_magic": 234000,
             "default_sl_points": 100,
             "default_tp_points": 100
         }
     }
     ```

## Project Structure

```
PythonMT5/
├── config/
│   ├── __init__.py
│   └── config.json          # Configuration file
├── utils/
│   ├── __init__.py
│   └── helpers.py           # Helper utility functions
├── logs/                     # Log files (created automatically)
├── mt5_bot.py               # Main trading bot class
├── example_usage.py          # Example usage script
├── requirements.txt          # Python dependencies
└── README.md                # This file
```

## Usage

### Basic Usage

```python
from mt5_bot import MT5TradingBot

# Initialize bot
bot = MT5TradingBot("config/config.json")

# Connect to MT5
if bot.connect():
    # Get account info
    account = bot.get_account_info()
    print(f"Balance: {account.balance}")
    
    # Open a BUY order
    result = bot.open_buy_order(
        symbol="BTCUSD",
        volume=0.01,
        sl_points=100,
        tp_points=100
    )
    
    # Close connection
    bot.disconnect()
```

### Using Context Manager

```python
from mt5_bot import MT5TradingBot

# Automatic connection/disconnection
with MT5TradingBot("config/config.json") as bot:
    # Get symbol tick
    tick = bot.get_symbol_tick("BTCUSD")
    print(f"Current price: {tick.ask}")
    
    # Open a SELL order
    result = bot.open_sell_order(symbol="BTCUSD", volume=0.01)
```

### Running the Example

```bash
python example_usage.py
```

## API Reference

### MT5TradingBot Class

#### Methods

- `connect()` - Connect to MT5 terminal
- `disconnect()` - Disconnect from MT5 terminal
- `get_account_info()` - Get account information
- `get_symbol_info(symbol)` - Get symbol information
- `get_symbol_tick(symbol)` - Get current tick for symbol
- `get_rates(symbol, timeframe, count, start_date)` - Get historical rates
- `open_buy_order(symbol, volume, sl_points, tp_points, deviation, comment)` - Open BUY order
- `open_sell_order(symbol, volume, sl_points, tp_points, deviation, comment)` - Open SELL order
- `close_position(position_id, symbol, deviation, comment)` - Close a position
- `get_positions(symbol, group)` - Get all open positions
- `get_orders(symbol, group)` - Get all pending orders
- `close_all_positions(symbol)` - Close all open positions

## Configuration

### MT5 Settings
- `login`: Your MT5 account login number
- `password`: Your MT5 account password
- `server`: Your broker's server name
- `path`: Path to MT5 terminal (leave empty for default)

### Trading Settings
- `default_symbol`: Default trading symbol
- `default_volume`: Default order volume (lot size)
- `default_deviation`: Default price deviation in points
- `default_magic`: Magic number for order identification
- `default_sl_points`: Default stop loss in points
- `default_tp_points`: Default take profit in points

### Logging Settings
- `level`: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
- `file`: Path to log file

## Safety Features

- **Stop Loss & Take Profit**: Automatic calculation respecting broker stop levels
- **Error Handling**: Comprehensive error handling with logging
- **Connection Validation**: Checks connection status before operations
- **Symbol Validation**: Validates symbol availability before trading

## Important Notes

⚠️ **WARNING**: This bot executes real trades. Always:
- Test on a demo account first
- Understand the risks involved
- Use proper risk management
- Monitor your trades
- Never risk more than you can afford to lose

## Troubleshooting

### Connection Issues
- Ensure MT5 terminal is running
- Verify login credentials in `config/config.json`
- Check that the server name is correct
- Ensure MT5 terminal is authorized for automated trading

### Trading Issues
- Verify you have sufficient margin
- Check that trading is allowed on your account
- Ensure the symbol is available and tradeable
- Check broker stop level requirements

## License

This project is provided as-is for educational purposes. Use at your own risk.

## Support

For issues related to:
- **MT5 API**: Check [MetaTrader 5 Python documentation](https://www.mql5.com/en/docs/integration/python_metatrader5)
- **Broker Issues**: Contact your broker's support
- **Code Issues**: Review logs in `logs/trading_bot.log`
