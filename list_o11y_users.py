#!/usr/bin/env python3
"""List users from Splunk Observability."""
import sys
import os
from dotenv import load_dotenv

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from config import Config
from sync_service import SyncService


def main():
    """Main entry point."""
    # Load environment variables from .env file
    load_dotenv()

    print("="*80)
    print("Splunk O11y User List")
    print("="*80)
    print()

    # Initialize config and sync service
    config = Config()
    sync_service = SyncService(config)

    # Fetch users from Splunk O11y
    o11y_users = sync_service.get_o11y_users()

    if not o11y_users:
        print("No users found or unable to fetch users from Splunk O11y.")
        print("Please check your O11Y_API_TOKEN is configured correctly.")
        return 1

    print(f"Found {len(o11y_users)} user(s) in Splunk O11y:\n")

    # Display users in a table format
    print(f"{'Name':<40} {'Email'}")
    print("-"*80)

    # Sort users by name for easier reading
    sorted_users = sorted(o11y_users, key=lambda x: x.get('name', '').lower())

    for user in sorted_users:
        name = user.get('name', 'Unknown')
        email = user.get('email', 'unknown@example.com')

        # Truncate name if too long
        if len(name) > 38:
            name = name[:35] + "..."

        print(f"{name:<40} {email}")

    print()
    print("="*80)
    print(f"Total: {len(o11y_users)} user(s)")
    print("="*80)

    return 0


if __name__ == "__main__":
    sys.exit(main())
