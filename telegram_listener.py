from telethon import TelegramClient, events
from config import config
from ai_analyzer import ai_analyzer
from mt5_client import mt5_client

class TelegramListener:
    def __init__(self):
        self.api_id = config.telegram.get("api_id")
        self.api_hash = config.telegram.get("api_hash")
        self.session_name = config.telegram.get("session_name", "openclaude_session")
        self.monitored_channels = config.telegram.get("monitored_channels", [])

        if not self.api_id or not self.api_hash:
            raise ValueError("Telegram API ID and Hash must be provided in settings.json")

        self.client = TelegramClient(self.session_name, self.api_id, self.api_hash)

    def start_listening(self):
        @self.client.on(events.NewMessage(chats=self.monitored_channels))
        async def new_message_handler(event):
            sender = await event.get_sender()
            chat_name = sender.username if hasattr(sender, 'username') else sender.title
            print(f"New message from {chat_name}: {event.text}")

            # Send to AI for parsing
            signal_data = ai_analyzer.analyze_signal(event.text)
            action = signal_data.get("action", "IGNORE")

            if action == "IGNORE" or action == "ERROR":
                print(f"Ignoring message based on AI reasoning: {signal_data.get('reasoning')}")
                return

            print(f"AI Parsed Signal: {signal_data}")

            # Execute trade using MT5 Client
            symbol = signal_data.get("symbol")
            if not symbol:
                print("Symbol could not be determined from the message.")
                return

            if action == "CLOSE":
                # Very basic closing logic, you might want to match by symbol or magic number
                positions = mt5_client.get_open_positions()
                if positions:
                    for position in positions:
                        if position.symbol == symbol:
                            mt5_client.close_position(position.ticket)
                else:
                    print(f"No open positions found to close for {symbol}.")
                return

            # Open a trade (market or pending)
            success = mt5_client.open_trade(
                symbol=symbol,
                action=action,
                volume=config.trading.get("default_lot", 0.01),
                sl=signal_data.get("stop_loss"),
                tp=signal_data.get("take_profit"),
                price=signal_data.get("entry_price")
            )

            if success:
                print(f"Successfully executed MT5 action: {action} on {symbol}")
            else:
                print(f"Failed to execute MT5 action: {action} on {symbol}")

        print("Telegram listener started. Listening for messages...")
        self.client.start()
        self.client.run_until_disconnected()

telegram_listener = TelegramListener()
