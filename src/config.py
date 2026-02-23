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
    def te_account_group_id(self) -> str:
        """Get ThousandEyes Account Group ID."""
        return os.getenv('TE_ACCOUNT_GROUP_ID',
                        self.config.get('te_account_group_id', ''))

    @property
    def o11y_orgs(self) -> List[Dict]:
        """
        Parse numbered O11y org environment variables into a list of org configs.

        Reads O11Y_ORG_1_NAME / _TOKEN / _URL, O11Y_ORG_2_NAME / _TOKEN / _URL, …
        until a gap in numbering is found.

        Returns:
            List of dicts with keys: name, api_token, api_url
        """
        orgs = []
        i = 1
        while True:
            token = os.getenv(f'O11Y_ORG_{i}_TOKEN', '')
            if not token:
                break
            orgs.append({
                'name':      os.getenv(f'O11Y_ORG_{i}_NAME', f'O11y Org {i}'),
                'api_token': token,
                'api_url':   os.getenv(f'O11Y_ORG_{i}_URL',
                                       'https://api.signalfx.com/v2'),
            })
            i += 1
        return orgs

    @property
    def o11y_email_filter(self) -> List[str]:
        """
        Get email filter patterns for O11y users.
        Returns a list of patterns that support wildcards (e.g., *.splunk.com)
        and specific emails (e.g., user@example.com).
        """
        filter_str = os.getenv('O11Y_EMAIL_FILTER',
                              self.config.get('o11y_email_filter', ''))
        if not filter_str:
            return []
        # Split by comma and strip whitespace
        return [pattern.strip() for pattern in filter_str.split(',') if pattern.strip()]

    @property
    def api_port(self) -> int:
        """Get API server port."""
        return int(os.getenv('API_PORT',
                            self.config.get('api_port', 8080)))

    @property
    def api_token(self) -> str:
        """
        Get API authentication token.
        If not set, API endpoints will be accessible without authentication.
        """
        return os.getenv('API_TOKEN',
                        self.config.get('api_token', ''))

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
