"""Configuration management for TE-O11y-synch service."""
import os
import yaml
import json
from pathlib import Path
from typing import Dict, List


class Config:
    """Handles application configuration from environment variables and files."""

    def __init__(self, config_path: str = "config/config.yaml"):
        self.config_path = config_path
        self.config = self._load_config()

    def _load_config(self) -> Dict:
        """Load configuration from YAML file."""
        config_file = Path(self.config_path)
        if config_file.exists():
            with open(config_file, 'r') as f:
                return yaml.safe_load(f) or {}
        return {}

    @property
    def sync_interval_minutes(self) -> int:
        """Get sync interval in minutes from env var or config file."""
        return int(os.getenv('SYNC_INTERVAL_MINUTES',
                            self.config.get('sync_interval_minutes', 60)))

    @property
    def sync_timeout_minutes(self) -> int:
        """Get sync timeout in minutes."""
        return int(os.getenv('SYNC_TIMEOUT_MINUTES',
                            self.config.get('sync_timeout_minutes', 30)))

    @property
    def te_admins_file(self) -> str:
        """Get path to ThousandEyes admins JSON file."""
        return os.getenv('TE_ADMINS_FILE',
                        self.config.get('te_admins_file', 'config/te_admins.json'))

    @property
    def te_api_token(self) -> str:
        """Get ThousandEyes API token."""
        return os.getenv('TE_API_TOKEN', '')

    @property
    def te_api_url(self) -> str:
        """Get ThousandEyes API URL."""
        return os.getenv('TE_API_URL',
                        self.config.get('te_api_url', 'https://api.thousandeyes.com/v7'))

    @property
    def o11y_api_token(self) -> str:
        """Get Splunk O11y API token."""
        return os.getenv('O11Y_API_TOKEN', '')

    @property
    def o11y_api_url(self) -> str:
        """Get Splunk O11y API URL."""
        return os.getenv('O11Y_API_URL',
                        self.config.get('o11y_api_url', 'https://api.signalfx.com/v2'))

    def load_te_admins(self) -> List[Dict[str, str]]:
        """Load ThousandEyes admins from JSON file."""
        admins_file = Path(self.te_admins_file)
        if not admins_file.exists():
            print(f"Warning: Admins file not found at {self.te_admins_file}")
            return []

        try:
            with open(admins_file, 'r') as f:
                data = json.load(f)
                return data.get('admins', [])
        except json.JSONDecodeError as e:
            print(f"Error parsing admins file: {e}")
            return []
        except Exception as e:
            print(f"Error loading admins file: {e}")
            return []
