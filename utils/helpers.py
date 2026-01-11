"""
Helper utilities for MT5 trading bot.
"""

import MetaTrader5 as mt5
from datetime import datetime
from typing import Optional, Dict, Any


def format_order_result(result: mt5.OrderSendResult) -> Dict[str, Any]:
    """
    Format order result for display.
    
    Args:
        result: OrderSendResult object
        
    Returns:
        Dictionary with formatted order information
    """
    return {
        "retcode": result.retcode,
        "deal": result.deal,
        "order": result.order,
        "volume": result.volume,
        "price": result.price,
        "bid": result.bid,
        "ask": result.ask,
        "comment": result.comment,
        "request_id": result.request_id,
        "retcode_external": result.retcode_external
    }


def format_position(position: mt5.TradePosition) -> Dict[str, Any]:
    """
    Format position for display.
    
    Args:
        position: TradePosition object
        
    Returns:
        Dictionary with formatted position information
    """
    return {
        "ticket": position.ticket,
        "symbol": position.symbol,
        "type": "BUY" if position.type == mt5.ORDER_TYPE_BUY else "SELL",
        "volume": position.volume,
        "price_open": position.price_open,
        "price_current": position.price_current,
        "profit": position.profit,
        "swap": position.swap,
        "comment": position.comment,
        "time": datetime.fromtimestamp(position.time).strftime("%Y-%m-%d %H:%M:%S")
    }


def format_account_info(account: mt5.AccountInfo) -> Dict[str, Any]:
    """
    Format account info for display.
    
    Args:
        account: AccountInfo object
        
    Returns:
        Dictionary with formatted account information
    """
    return {
        "login": account.login,
        "server": account.server,
        "name": account.name,
        "currency": account.currency,
        "balance": account.balance,
        "equity": account.equity,
        "margin": account.margin,
        "margin_free": account.margin_free,
        "margin_level": account.margin_level,
        "profit": account.profit,
        "trade_allowed": account.trade_allowed,
        "trade_expert": account.trade_expert,
        "leverage": account.leverage
    }


def calculate_lot_size(balance: float, risk_percent: float, 
                       stop_loss_points: int, point_value: float) -> float:
    """
    Calculate lot size based on risk percentage.
    
    Args:
        balance: Account balance
        risk_percent: Risk percentage (e.g., 1.0 for 1%)
        stop_loss_points: Stop loss in points
        point_value: Point value for the symbol
        
    Returns:
        Calculated lot size
    """
    risk_amount = balance * (risk_percent / 100)
    lot_size = risk_amount / (stop_loss_points * point_value)
    
    # Round to appropriate lot size (usually 0.01 minimum)
    return max(0.01, round(lot_size, 2))


def get_timeframe_string(timeframe: int) -> str:
    """
    Convert MT5 timeframe constant to string.
    
    Args:
        timeframe: MT5 timeframe constant
        
    Returns:
        String representation of timeframe
    """
    timeframe_map = {
        mt5.TIMEFRAME_M1: "M1",
        mt5.TIMEFRAME_M5: "M5",
        mt5.TIMEFRAME_M15: "M15",
        mt5.TIMEFRAME_M30: "M30",
        mt5.TIMEFRAME_H1: "H1",
        mt5.TIMEFRAME_H4: "H4",
        mt5.TIMEFRAME_D1: "D1",
        mt5.TIMEFRAME_W1: "W1",
        mt5.TIMEFRAME_MN1: "MN1"
    }
    return timeframe_map.get(timeframe, f"Unknown({timeframe})")
