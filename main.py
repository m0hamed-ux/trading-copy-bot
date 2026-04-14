import time
from config import config
from mt5_client import mt5_client
from ai_analyzer import ai_analyzer
from telegram_listener import telegram_listener

def main():
    print("Starting openclaude trading bot...")

    # Ensure MT5 is connected
    if not mt5_client.initialize():
        print("Failed to initialize MT5. Exiting.")
        return

    # Keep listening to telegram (this is a blocking call)
    try:
        telegram_listener.start_listening()
    except KeyboardInterrupt:
        print("\nStopping openclaude trading bot...")
        mt5_client.shutdown()

if __name__ == "__main__":
    main()
