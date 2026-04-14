from google import genai
from google.genai import types
import json
from config import config

class AIAnalyzer:
    def __init__(self):
        # The new SDK uses the API key either from genai.Client(api_key=...) or from the GOOGLE_API_KEY env var
        self.client = genai.Client(api_key=config.ai.get("gemini_api_key"))
        self.model_name = config.ai.get("model", "gemini-1.5-pro")
        self.accepted_symbols = config.trading.get("accepted_symbols", [])

    def analyze_signal(self, text):
        """
        Send Telegram text to Gemini and ask it to extract trading parameters in JSON format.
        """
        prompt = f"""
        You are a financial trading assistant that extracts trading signals from Telegram messages.
        Please read the following message and extract the trading data.

        Output strictly in JSON format with the following keys:
        - "action": The action to take, one of ["BUY", "SELL", "BUY_LIMIT", "SELL_LIMIT", "BUY_STOP", "SELL_STOP", "CLOSE", "IGNORE"]
        - "symbol": The trading pair symbol (e.g., "EURUSD", "XAUUSD"). Make sure to format it as a standard forex/crypto symbol.
        - "entry_price": The price to enter at. Use null if it's a market execution.
        - "stop_loss": The stop loss price. Use null if not specified.
        - "take_profit": The take profit price. Use null if not specified.
        - "reasoning": A brief explanation of why you classified it this way.

        Important considerations:
        - If the message is not a trading signal or is conversational, return "action": "IGNORE".
        - Here is a list of accepted symbols: {', '.join(self.accepted_symbols)}. If a symbol is mentioned but not in this list, map it to the closest match if obvious, otherwise return "IGNORE".
        - If multiple take profits are given (TP1, TP2), just pick the first one (TP1).

        Message:
        "{text}"

        JSON Output:
        """

        try:
            response = self.client.models.generate_content(
                model=self.model_name,
                contents=prompt,
            )

            # Clean up the response if Gemini wraps it in markdown blocks
            text_response = response.text.strip()
            if text_response.startswith("```json"):
                text_response = text_response[7:-3].strip()
            elif text_response.startswith("```"):
                text_response = text_response[3:-3].strip()

            signal_data = json.loads(text_response)
            return signal_data
        except json.JSONDecodeError as e:
            print(f"Error parsing JSON from Gemini response: {e}")
            print(f"Raw response: {response.text}")
            return {"action": "ERROR", "reasoning": f"JSON Parse Error: {e}"}
        except Exception as e:
            print(f"Error analyzing signal with Gemini: {e}")
            return {"action": "ERROR", "reasoning": str(e)}

ai_analyzer = AIAnalyzer()
