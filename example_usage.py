"""
Example usage of the MT5 Trading Bot.
This script demonstrates various operations with the trading bot.
"""

from mt5_bot import MT5TradingBot
from utils.helpers import format_account_info, format_position, format_order_result
import MetaTrader5 as mt5


def main():
    """Main example function."""
    
    # Initialize bot
    bot = MT5TradingBot("config/config.json")
    
    # Connect to MT5
    if not bot.connect():
        print("Failed to connect to MT5")
        return
    
    try:
        # 1. Display account information
        print("\n=== Account Information ===")
        account = bot.get_account_info()
        if account:
            account_info = format_account_info(account)
            for key, value in account_info.items():
                print(f"{key}: {value}")
        
        # 2. Get symbol information
        print("\n=== Symbol Information ===")
        symbol = "BTCUSD"
        symbol_info = bot.get_symbol_info(symbol)
        if symbol_info:
            print(f"Symbol: {symbol_info.name}")
            print(f"Bid: {symbol_info.bid}")
            print(f"Ask: {symbol_info.ask}")
            print(f"Point: {symbol_info.point}")
            print(f"Trade stops level: {symbol_info.trade_stops_level}")
        
        # 3. Get current tick
        print("\n=== Current Tick ===")
        tick = bot.get_symbol_tick(symbol)
        if tick:
            print(f"Bid: {tick.bid}")
            print(f"Ask: {tick.ask}")
            print(f"Time: {tick.time}")
        
        # 4. Get historical rates
        print("\n=== Historical Rates ===")
        rates = bot.get_rates(symbol, mt5.TIMEFRAME_D1, count=10)
        if rates is not None and len(rates) > 0:
            print(f"Retrieved {len(rates)} bars")
            print(f"Latest close: {rates[-1]['close']}")
        
        # 5. Get open positions
        print("\n=== Open Positions ===")
        positions = bot.get_positions()
        if positions:
            for position in positions:
                pos_info = format_position(position)
                print(f"Position {pos_info['ticket']}: {pos_info['type']} {pos_info['symbol']} "
                      f"Volume={pos_info['volume']} Profit={pos_info['profit']}")
        else:
            print("No open positions")
        
        # 6. Get pending orders
        print("\n=== Pending Orders ===")
        orders = bot.get_orders()
        if orders:
            for order in orders:
                print(f"Order {order.ticket}: {order.symbol} {order.type} Volume={order.volume_initial}")
        else:
            print("No pending orders")
        
        # 7. Example: Open a BUY order (commented out for safety)
        # print("\n=== Opening BUY Order ===")
        # result = bot.open_buy_order(
        #     symbol="BTCUSD",
        #     volume=0.01,
        #     sl_points=100,
        #     tp_points=100,
        #     comment="Example BUY order"
        # )
        # if result:
        #     order_info = format_order_result(result)
        #     print(f"Order result: {order_info}")
        
        # 8. Example: Open a SELL order (commented out for safety)
        # print("\n=== Opening SELL Order ===")
        # result = bot.open_sell_order(
        #     symbol="BTCUSD",
        #     volume=0.01,
        #     sl_points=100,
        #     tp_points=100,
        #     comment="Example SELL order"
        # )
        # if result:
        #     order_info = format_order_result(result)
        #     print(f"Order result: {order_info}")
        
        # 9. Example: Close all positions (commented out for safety)
        # print("\n=== Closing All Positions ===")
        # closed = bot.close_all_positions()
        # print(f"Closed {closed} positions")
        
    finally:
        # Always disconnect
        bot.disconnect()
        print("\nDisconnected from MT5")


if __name__ == "__main__":
    main()
