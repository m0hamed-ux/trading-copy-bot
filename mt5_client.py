import MetaTrader5 as mt5
from config import config

class MT5Client:
    def __init__(self):
        self.login = config.mt5.get("login")
        self.password = config.mt5.get("password")
        self.server = config.mt5.get("server")
        self.path = config.mt5.get("path")
        self.default_lot = config.trading.get("default_lot", 0.01)

    def initialize(self):
        """Initialize the MT5 terminal and log in."""
        if not mt5.initialize(path=self.path):
            print(f"MT5 initialize() failed, error code = {mt5.last_error()}")
            return False

        if not mt5.login(login=self.login, password=self.password, server=self.server):
            print(f"MT5 login failed, error code = {mt5.last_error()}")
            return False

        print(f"Successfully connected to MT5 as {self.login}")
        return True

    def _prepare_symbol(self, symbol):
        if not mt5.symbol_info(symbol):
            print(f"Symbol {symbol} not found")
            return False
        if not mt5.symbol_select(symbol, True):
            print(f"Failed to select symbol {symbol}")
            return False
        return True

    def open_trade(self, symbol, action, volume=None, sl=None, tp=None, price=None):
        """Open a market or pending order based on action ('BUY', 'SELL', 'BUY_LIMIT', etc.)."""
        if not self._prepare_symbol(symbol):
            return False

        volume = volume or self.default_lot
        symbol_info = mt5.symbol_info(symbol)

        # Action mapping
        action_map = {
            "BUY": mt5.ORDER_TYPE_BUY,
            "SELL": mt5.ORDER_TYPE_SELL,
            "BUY_LIMIT": mt5.ORDER_TYPE_BUY_LIMIT,
            "SELL_LIMIT": mt5.ORDER_TYPE_SELL_LIMIT,
            "BUY_STOP": mt5.ORDER_TYPE_BUY_STOP,
            "SELL_STOP": mt5.ORDER_TYPE_SELL_STOP
        }

        if action.upper() not in action_map:
            print(f"Unknown action: {action}")
            return False

        order_type = action_map[action.upper()]

        # Set execution price for market orders if not provided
        if price is None:
            if order_type == mt5.ORDER_TYPE_BUY:
                price = mt5.symbol_info_tick(symbol).ask
            elif order_type == mt5.ORDER_TYPE_SELL:
                price = mt5.symbol_info_tick(symbol).bid

        request = {
            "action": mt5.TRADE_ACTION_DEAL if order_type in [mt5.ORDER_TYPE_BUY, mt5.ORDER_TYPE_SELL] else mt5.TRADE_ACTION_PENDING,
            "symbol": symbol,
            "volume": float(volume),
            "type": order_type,
            "price": float(price),
            "deviation": 20,
            "magic": 1001,
            "comment": "openclaude bot",
            "type_time": mt5.ORDER_TIME_GTC,
            "type_filling": mt5.ORDER_FILLING_IOC, # Usually safe, change to RETURN or FOK if needed by broker
        }

        if sl: request["sl"] = float(sl)
        if tp: request["tp"] = float(tp)

        # Send order
        result = mt5.order_send(request)
        if result.retcode != mt5.TRADE_RETCODE_DONE:
            print(f"Order send failed, retcode={result.retcode}")
            return False

        print(f"Order successfully placed: {result}")
        return True

    def close_position(self, ticket):
        """Close an open position by ticket number."""
        position = mt5.positions_get(ticket=ticket)
        if not position:
            print(f"Position {ticket} not found")
            return False

        position = position[0]
        symbol = position.symbol
        order_type = mt5.ORDER_TYPE_SELL if position.type == mt5.ORDER_TYPE_BUY else mt5.ORDER_TYPE_BUY
        price = mt5.symbol_info_tick(symbol).bid if order_type == mt5.ORDER_TYPE_SELL else mt5.symbol_info_tick(symbol).ask

        request = {
            "action": mt5.TRADE_ACTION_DEAL,
            "position": position.ticket,
            "symbol": symbol,
            "volume": position.volume,
            "type": order_type,
            "price": price,
            "deviation": 20,
            "magic": 1001,
            "comment": "openclaude close",
            "type_time": mt5.ORDER_TIME_GTC,
            "type_filling": mt5.ORDER_FILLING_IOC,
        }

        result = mt5.order_send(request)
        if result.retcode != mt5.TRADE_RETCODE_DONE:
            print(f"Failed to close position {ticket}, retcode={result.retcode}")
            return False

        print(f"Position {ticket} closed successfully")
        return True

    def get_open_positions(self):
        """Get all open positions."""
        return mt5.positions_get()

    def shutdown(self):
        mt5.shutdown()

mt5_client = MT5Client()
