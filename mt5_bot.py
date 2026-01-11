"""
MetaTrader 5 Trading Bot
A fully engineered trading bot for MT5 with comprehensive error handling,
logging, and trading operations.
"""

import MetaTrader5 as mt5
import json
import logging
from datetime import datetime
from typing import Optional, Dict, Tuple, List
from pathlib import Path


class MT5TradingBot:
    """Main trading bot class for MetaTrader 5 operations."""
    
    def __init__(self, config_path: str = "config/config.json"):
        """
        Initialize the MT5 Trading Bot.
        
        Args:
            config_path: Path to the configuration JSON file
        """
        self.config = self._load_config(config_path)
        self.logger = self._setup_logging()
        self.connected = False
        self.account_info = None
        
    def _load_config(self, config_path: str) -> dict:
        """Load configuration from JSON file."""
        try:
            with open(config_path, 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            raise FileNotFoundError(f"Configuration file not found: {config_path}")
        except json.JSONDecodeError as e:
            raise ValueError(f"Invalid JSON in config file: {e}")
    
    def _setup_logging(self) -> logging.Logger:
        """Setup logging configuration."""
        log_config = self.config.get("logging", {})
        log_level = getattr(logging, log_config.get("level", "INFO"))
        log_file = log_config.get("file", "logs/trading_bot.log")
        
        # Create logs directory if it doesn't exist
        Path(log_file).parent.mkdir(parents=True, exist_ok=True)
        
        # Configure logging
        logging.basicConfig(
            level=log_level,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_file),
                logging.StreamHandler()
            ]
        )
        
        return logging.getLogger(__name__)
    
    def connect(self) -> bool:
        """
        Connect to MetaTrader 5 terminal.
        
        Returns:
            True if connection successful, False otherwise
        """
        mt5_config = self.config.get("mt5", {})
        
        # Initialize MT5
        if not mt5.initialize(
            path=mt5_config.get("path", ""),
            login=mt5_config.get("login"),
            password=mt5_config.get("password"),
            server=mt5_config.get("server")
        ):
            error = mt5.last_error()
            self.logger.error(f"MT5 initialization failed: {error}")
            return False
        
        self.connected = True
        self.account_info = mt5.account_info()
        
        if self.account_info is None:
            self.logger.error("Failed to get account info")
            return False
        
        self.logger.info(f"Connected successfully to account: {self.account_info.login}")
        self.logger.info(f"Server: {self.account_info.server}")
        self.logger.info(f"Balance: {self.account_info.balance} {self.account_info.currency}")
        
        return True
    
    def disconnect(self):
        """Disconnect from MetaTrader 5 terminal."""
        if self.connected:
            mt5.shutdown()
            self.connected = False
            self.logger.info("Disconnected from MT5")
    
    def get_account_info(self) -> Optional[mt5.AccountInfo]:
        """Get current account information."""
        if not self.connected:
            self.logger.warning("Not connected to MT5")
            return None
        
        self.account_info = mt5.account_info()
        return self.account_info
    
    def get_symbol_info(self, symbol: str) -> Optional[mt5.SymbolInfo]:
        """
        Get symbol information.
        
        Args:
            symbol: Trading symbol (e.g., 'BTCUSD')
            
        Returns:
            SymbolInfo object or None if error
        """
        if not self.connected:
            self.logger.warning("Not connected to MT5")
            return None
        
        symbol_info = mt5.symbol_info(symbol)
        if symbol_info is None:
            self.logger.error(f"Symbol {symbol} not found")
            return None
        
        if not symbol_info.visible:
            if not mt5.symbol_select(symbol, True):
                self.logger.error(f"Failed to select symbol {symbol}")
                return None
        
        return symbol_info
    
    def get_symbol_tick(self, symbol: str) -> Optional[mt5.Tick]:
        """
        Get current tick for a symbol.
        
        Args:
            symbol: Trading symbol
            
        Returns:
            Tick object or None if error
        """
        if not self.connected:
            self.logger.warning("Not connected to MT5")
            return None
        
        tick = mt5.symbol_info_tick(symbol)
        if tick is None:
            self.logger.error(f"Failed to get tick for {symbol}")
            return None
        
        return tick
    
    def get_rates(self, symbol: str, timeframe: int, count: int = 100, 
                  start_date: Optional[datetime] = None) -> Optional[any]:
        """
        Get historical rates for a symbol.
        
        Args:
            symbol: Trading symbol
            timeframe: MT5 timeframe constant
            count: Number of bars to retrieve
            start_date: Start date (defaults to now)
            
        Returns:
            NumPy array of rates or None if error
        """
        if not self.connected:
            self.logger.warning("Not connected to MT5")
            return None
        
        if start_date is None:
            start_date = datetime.now()
        
        rates = mt5.copy_rates_from(symbol, timeframe, start_date, count)
        if rates is None or len(rates) == 0:
            self.logger.error(f"Failed to get rates for {symbol}")
            return None
        
        return rates
    
    def open_buy_order(self, symbol: Optional[str] = None, volume: Optional[float] = None,
                      sl_points: Optional[int] = None, tp_points: Optional[int] = None,
                      deviation: Optional[int] = None, comment: str = "Python bot BUY") -> Optional[mt5.OrderSendResult]:
        """
        Open a BUY (long) order.
        
        Args:
            symbol: Trading symbol (defaults to config)
            volume: Order volume (defaults to config)
            sl_points: Stop loss in points (defaults to config)
            tp_points: Take profit in points (defaults to config)
            deviation: Price deviation in points (defaults to config)
            comment: Order comment
            
        Returns:
            OrderSendResult object or None if error
        """
        if not self.connected:
            self.logger.error("Not connected to MT5")
            return None
        
        # Get defaults from config
        trading_config = self.config.get("trading", {})
        symbol = symbol or trading_config.get("default_symbol", "BTCUSD")
        volume = volume or trading_config.get("default_volume", 0.01)
        deviation = deviation or trading_config.get("default_deviation", 20)
        sl_points = sl_points or trading_config.get("default_sl_points", 100)
        tp_points = tp_points or trading_config.get("default_tp_points", 100)
        magic = trading_config.get("default_magic", 234000)
        
        # Get symbol info
        symbol_info = self.get_symbol_info(symbol)
        if symbol_info is None:
            return None
        
        # Get current tick
        tick = self.get_symbol_tick(symbol)
        if tick is None:
            return None
        
        price = tick.ask
        point = symbol_info.point
        stop_level = symbol_info.trade_stops_level
        
        # Calculate SL and TP respecting broker stop level
        sl = price - (stop_level + sl_points) * point
        tp = price + (stop_level + tp_points) * point
        
        # Prepare trade request
        request = {
            "action": mt5.TRADE_ACTION_DEAL,
            "symbol": symbol,
            "volume": volume,
            "type": mt5.ORDER_TYPE_BUY,
            "price": price,
            "sl": sl,
            "tp": tp,
            "deviation": deviation,
            "magic": magic,
            "comment": comment,
            "type_time": mt5.ORDER_TIME_GTC,
            "type_filling": mt5.ORDER_FILLING_IOC,
        }
        
        # Send order
        result = mt5.order_send(request)
        
        if result.retcode != mt5.TRADE_RETCODE_DONE:
            self.logger.error(f"Buy order failed: {result.retcode} - {result.comment}")
            return result
        
        self.logger.info(f"Buy order opened: {symbol} Volume={volume} Price={price} SL={sl} TP={tp}")
        return result
    
    def open_sell_order(self, symbol: Optional[str] = None, volume: Optional[float] = None,
                       sl_points: Optional[int] = None, tp_points: Optional[int] = None,
                       deviation: Optional[int] = None, comment: str = "Python bot SELL") -> Optional[mt5.OrderSendResult]:
        """
        Open a SELL (short) order.
        
        Args:
            symbol: Trading symbol (defaults to config)
            volume: Order volume (defaults to config)
            sl_points: Stop loss in points (defaults to config)
            tp_points: Take profit in points (defaults to config)
            deviation: Price deviation in points (defaults to config)
            comment: Order comment
            
        Returns:
            OrderSendResult object or None if error
        """
        if not self.connected:
            self.logger.error("Not connected to MT5")
            return None
        
        # Get defaults from config
        trading_config = self.config.get("trading", {})
        symbol = symbol or trading_config.get("default_symbol", "BTCUSD")
        volume = volume or trading_config.get("default_volume", 0.01)
        deviation = deviation or trading_config.get("default_deviation", 20)
        sl_points = sl_points or trading_config.get("default_sl_points", 100)
        tp_points = tp_points or trading_config.get("default_tp_points", 100)
        magic = trading_config.get("default_magic", 234000)
        
        # Get symbol info
        symbol_info = self.get_symbol_info(symbol)
        if symbol_info is None:
            return None
        
        # Get current tick
        tick = self.get_symbol_tick(symbol)
        if tick is None:
            return None
        
        price = tick.bid
        point = symbol_info.point
        stop_level = symbol_info.trade_stops_level
        
        # Calculate SL and TP respecting broker stop level
        sl = price + (stop_level + sl_points) * point
        tp = price - (stop_level + tp_points) * point
        
        # Prepare trade request
        request = {
            "action": mt5.TRADE_ACTION_DEAL,
            "symbol": symbol,
            "volume": volume,
            "type": mt5.ORDER_TYPE_SELL,
            "price": price,
            "sl": sl,
            "tp": tp,
            "deviation": deviation,
            "magic": magic,
            "comment": comment,
            "type_time": mt5.ORDER_TIME_GTC,
            "type_filling": mt5.ORDER_FILLING_IOC,
        }
        
        # Send order
        result = mt5.order_send(request)
        
        if result.retcode != mt5.TRADE_RETCODE_DONE:
            self.logger.error(f"Sell order failed: {result.retcode} - {result.comment}")
            return result
        
        self.logger.info(f"Sell order opened: {symbol} Volume={volume} Price={price} SL={sl} TP={tp}")
        return result
    
    def close_position(self, position_id: int, symbol: Optional[str] = None,
                      deviation: Optional[int] = None, comment: str = "Python bot close") -> Optional[mt5.OrderSendResult]:
        """
        Close an open position by position ticket.
        
        Args:
            position_id: Position ticket ID
            symbol: Trading symbol (optional, will be retrieved from position)
            deviation: Price deviation in points (defaults to config)
            comment: Order comment
            
        Returns:
            OrderSendResult object or None if error
        """
        if not self.connected:
            self.logger.error("Not connected to MT5")
            return None
        
        # Get position info
        positions = mt5.positions_get(ticket=position_id)
        if positions is None or len(positions) == 0:
            self.logger.error(f"Position {position_id} not found")
            return None
        
        position = positions[0]
        symbol = symbol or position.symbol
        
        # Get symbol info
        symbol_info = self.get_symbol_info(symbol)
        if symbol_info is None:
            return None
        
        # Get current tick
        tick = self.get_symbol_tick(symbol)
        if tick is None:
            return None
        
        # Determine order type based on position type
        if position.type == mt5.ORDER_TYPE_BUY:
            order_type = mt5.ORDER_TYPE_SELL
            price = tick.bid
        else:
            order_type = mt5.ORDER_TYPE_BUY
            price = tick.ask
        
        # Get defaults from config
        trading_config = self.config.get("trading", {})
        deviation = deviation or trading_config.get("default_deviation", 20)
        magic = trading_config.get("default_magic", 234000)
        
        # Prepare close request
        request = {
            "action": mt5.TRADE_ACTION_DEAL,
            "symbol": symbol,
            "volume": position.volume,
            "type": order_type,
            "position": position_id,
            "price": price,
            "deviation": deviation,
            "magic": magic,
            "comment": comment,
            "type_time": mt5.ORDER_TIME_GTC,
            "type_filling": mt5.ORDER_FILLING_IOC,
        }
        
        # Send order
        result = mt5.order_send(request)
        
        if result.retcode != mt5.TRADE_RETCODE_DONE:
            self.logger.error(f"Close position failed: {result.retcode} - {result.comment}")
            return result
        
        self.logger.info(f"Position closed: {position_id} {symbol} Volume={position.volume}")
        return result
    
    def get_positions(self, symbol: Optional[str] = None, group: str = "*") -> List[mt5.TradePosition]:
        """
        Get all open positions.
        
        Args:
            symbol: Filter by symbol (None for all)
            group: Filter by group (default: "*" for all)
            
        Returns:
            List of TradePosition objects
        """
        if not self.connected:
            self.logger.warning("Not connected to MT5")
            return []
        
        if symbol:
            positions = mt5.positions_get(symbol=symbol)
        else:
            positions = mt5.positions_get(group=group)
        
        if positions is None:
            return []
        
        return list(positions)
    
    def get_orders(self, symbol: Optional[str] = None, group: str = "*") -> List[mt5.TradeOrder]:
        """
        Get all pending orders.
        
        Args:
            symbol: Filter by symbol (None for all)
            group: Filter by group (default: "*" for all)
            
        Returns:
            List of TradeOrder objects
        """
        if not self.connected:
            self.logger.warning("Not connected to MT5")
            return []
        
        if symbol:
            orders = mt5.orders_get(symbol=symbol)
        else:
            orders = mt5.orders_get(group=group)
        
        if orders is None:
            return []
        
        return list(orders)
    
    def close_all_positions(self, symbol: Optional[str] = None) -> int:
        """
        Close all open positions.
        
        Args:
            symbol: Filter by symbol (None for all positions)
            
        Returns:
            Number of positions closed
        """
        positions = self.get_positions(symbol=symbol)
        closed_count = 0
        
        for position in positions:
            result = self.close_position(position.ticket, position.symbol)
            if result and result.retcode == mt5.TRADE_RETCODE_DONE:
                closed_count += 1
        
        self.logger.info(f"Closed {closed_count} out of {len(positions)} positions")
        return closed_count
    
    def __enter__(self):
        """Context manager entry."""
        self.connect()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.disconnect()


if __name__ == "__main__":
    # Example usage
    bot = MT5TradingBot()
    
    if bot.connect():
        # Get account info
        account = bot.get_account_info()
        print(f"Account: {account.login}, Balance: {account.balance}")
        
        # Get symbol tick
        tick = bot.get_symbol_tick("BTCUSD")
        if tick:
            print(f"BTCUSD - Bid: {tick.bid}, Ask: {tick.ask}")
        
        # Disconnect
        bot.disconnect()
