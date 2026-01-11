"""
Simple connection test script for MT5 Trading Bot.
Use this to verify your configuration and connection.
"""

from mt5_bot import MT5TradingBot
from utils.helpers import format_account_info
import sys


def test_connection():
    """Test MT5 connection and display basic info."""
    print("Testing MT5 Connection...")
    print("=" * 50)
    
    try:
        # Initialize bot
        bot = MT5TradingBot("config/config.json")
        
        # Attempt connection
        if bot.connect():
            print("✓ Connection successful!\n")
            
            # Display account info
            account = bot.get_account_info()
            if account:
                print("Account Information:")
                print("-" * 50)
                account_info = format_account_info(account)
                print(f"Login: {account_info['login']}")
                print(f"Server: {account_info['server']}")
                print(f"Name: {account_info['name']}")
                print(f"Balance: {account_info['balance']} {account_info['currency']}")
                print(f"Equity: {account_info['equity']} {account_info['currency']}")
                print(f"Margin Free: {account_info['margin_free']} {account_info['currency']}")
                print(f"Leverage: 1:{account_info['leverage']}")
                print(f"Trading Allowed: {account_info['trade_allowed']}")
                print(f"Expert Trading: {account_info['trade_expert']}")
            
            # Test symbol access
            print("\n" + "=" * 50)
            print("Testing Symbol Access...")
            symbol = bot.config.get("trading", {}).get("default_symbol", "BTCUSD")
            symbol_info = bot.get_symbol_info(symbol)
            
            if symbol_info:
                print(f"✓ Symbol '{symbol}' is available")
                tick = bot.get_symbol_tick(symbol)
                if tick:
                    print(f"  Current Bid: {tick.bid}")
                    print(f"  Current Ask: {tick.ask}")
            else:
                print(f"✗ Symbol '{symbol}' not available")
            
            # Disconnect
            bot.disconnect()
            print("\n✓ Test completed successfully!")
            return True
        else:
            print("✗ Connection failed!")
            print("Please check:")
            print("  1. MT5 terminal is running")
            print("  2. Login credentials in config/config.json")
            print("  3. Server name is correct")
            return False
            
    except FileNotFoundError as e:
        print(f"✗ Configuration file not found: {e}")
        print("Please create config/config.json from config/config.json.template")
        return False
    except Exception as e:
        print(f"✗ Error: {e}")
        return False


if __name__ == "__main__":
    success = test_connection()
    sys.exit(0 if success else 1)
