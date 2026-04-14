import json
import os

SETTINGS_FILE = 'settings.json'

class Config:
    def __init__(self):
        self.settings = self._load_settings()

    def _load_settings(self):
        if not os.path.exists(SETTINGS_FILE):
            raise FileNotFoundError(f"Configuration file {SETTINGS_FILE} not found.")
        with open(SETTINGS_FILE, 'r') as f:
            return json.load(f)

    @property
    def telegram(self):
        return self.settings.get('telegram', {})

    @property
    def mt5(self):
        return self.settings.get('mt5', {})

    @property
    def ai(self):
        return self.settings.get('ai', {})

    @property
    def trading(self):
        return self.settings.get('trading', {})

config = Config()
