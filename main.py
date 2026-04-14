import time
import threading
from config import config
from mt5_client import mt5_client
from telegram_listener import telegram_listener
from database import log
import web_app

def main():
    log("Starting openclaude trading bot...", "INFO")

    # Start Web Dashboard in background thread
    web_thread = threading.Thread(target=web_app.start_web_app, daemon=True)
    web_thread.start()
    log("Web dashboard started on http://localhost:5000", "INFO")

    # Ensure MT5 is connected
    if not mt5_client.initialize():
        log("Failed to initialize MT5. Exiting.", "ERROR")
        return

    # Update state for Web UI
    web_app.bot_state["is_running"] = True

    # Keep listening to telegram (this is a blocking call)
    try:
        telegram_listener.start_listening()
    except KeyboardInterrupt:
        log("Stopping openclaude trading bot...", "INFO")
        mt5_client.shutdown()
        web_app.bot_state["is_running"] = False

if __name__ == "__main__":
    main()
