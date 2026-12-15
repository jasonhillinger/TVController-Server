import json
from pathlib import Path


class SettingsController:
    def __init__(self, settings_file: str = "settings.json"):
        self.settings_path = Path(settings_file)
        self.config = self.load_settings()

    def load_settings(self):
        if not self.settings_path.exists():
            raise FileNotFoundError(f"Settings file {self.settings_path} does not exist.")
        return json.loads(self.settings_path.read_text(encoding="utf-8"))

    def update_setting(self, key_path: list, value):
        config_section = self.config
        for key in key_path[:-1]:
            config_section = config_section.setdefault(key, {})
        config_section[key_path[-1]] = value
        self.save_settings()

    def save_settings(self):
        self.settings_path.write_text(json.dumps(self.config, indent=2) + "\n", encoding="utf-8")
