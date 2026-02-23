#!/usr/bin/env python3
"""Utility script to list account groups in ThousandEyes."""
import sys
import os
import json
import requests
from dotenv import load_dotenv

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from config import Config


def main():
    """Main entry point."""
    # Load environment variables from .env file
    load_dotenv()

    print("="*80)
    print("ThousandEyes Account Groups")
    print("="*80)
    print()

    # Initialize config
    config = Config()
    api_token = config.te_api_token
    api_url = config.te_api_url

    if not api_token:
        print("ERROR: TE API token not configured (TE_API_TOKEN)")
        return 1

    try:
        endpoint = f"{api_url}/account-groups"
        headers = {
            'Authorization': f'Bearer {api_token}',
            'Content-Type': 'application/json'
        }

        print(f"Fetching account groups from ThousandEyes...")
        print(f"  Calling: {endpoint}")
        response = requests.get(endpoint, headers=headers, timeout=30)

        if response.status_code == 200:
            data = response.json()
            account_groups = data.get('accountGroups', [])

            if not account_groups:
                print("No account groups found.")
                return 0

            print(f"  Successfully fetched {len(account_groups)} account group(s)\n")

            # Display in table format
            print(f"{'Group Name':<40} {'Group ID':<15} {'Type'}")
            print("-"*80)

            for group in account_groups:
                name = group.get('accountGroupName', 'Unknown')
                aid = group.get('aid', 'N/A')
                org_name = group.get('organizationName', '')

                # Truncate name if too long
                if len(name) > 38:
                    name = name[:35] + "..."

                group_type = "Organization" if org_name else "Account"

                print(f"{name:<40} {aid:<15} {group_type}")

            print()
            print("="*80)
            print(f"Total: {len(account_groups)} account group(s)")
            print("="*80)

            # Show detailed information
            print("\n")
            print("="*80)
            print("Detailed Account Group Information")
            print("="*80)
            print()

            for group in account_groups:
                print(f"\n{group.get('accountGroupName', 'Unknown')}:")
                print(json.dumps(group, indent=2))

            print()
            print("="*80)

        else:
            print(f"ERROR: API returned status {response.status_code}")
            print(f"Response: {response.text[:500]}")
            return 1

    except Exception as e:
        print(f"ERROR: {e}")
        import traceback
        traceback.print_exc()
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
