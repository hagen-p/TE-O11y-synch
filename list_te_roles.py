#!/usr/bin/env python3
"""Utility script to list available roles in ThousandEyes."""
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
    print("ThousandEyes Available Roles")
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
        # Fetch roles from ThousandEyes
        endpoint = f"{api_url}/roles"
        headers = {
            'Authorization': f'Bearer {api_token}',
            'Content-Type': 'application/json'
        }

        print(f"Fetching roles from ThousandEyes...")
        print(f"  Calling: {endpoint}")
        response = requests.get(endpoint, headers=headers, timeout=30)

        if response.status_code == 200:
            data = response.json()
            roles = data.get('roles', [])

            if not roles:
                print("No roles found in ThousandEyes.")
                return 0

            print(f"  Successfully fetched {len(roles)} role(s)\n")

            # Display roles in a table format
            print(f"{'Role Name':<40} {'Role ID':<15} {'Built-in':<10} {'Mgmt Perms'}")
            print("-"*80)

            # Sort roles by name
            sorted_roles = sorted(roles, key=lambda x: x.get('name', '').lower())

            for role in sorted_roles:
                name = role.get('name', 'Unknown')
                role_id = role.get('roleId', 'N/A')
                is_builtin = 'Yes' if role.get('isBuiltin') else 'No'
                has_mgmt = 'Yes' if role.get('hasManagementPermissions') else 'No'

                # Truncate name if too long
                if len(name) > 38:
                    name = name[:35] + "..."

                print(f"{name:<40} {role_id:<15} {is_builtin:<10} {has_mgmt}")

            print()
            print("="*80)
            print(f"Total: {len(roles)} role(s)")
            print("="*80)

            # Show detailed information
            print("\n")
            print("="*80)
            print("Detailed Role Information (Raw API Data)")
            print("="*80)
            print()

            for role in sorted_roles:
                print(f"\n{role.get('name', 'Unknown')}:")
                print(f"  {json.dumps(role, indent=4)}")

            print()
            print("="*80)

        elif response.status_code == 401:
            print(f"ERROR: Authentication failed - check TE_API_TOKEN")
            print(f"Response: {response.text[:500]}")
            return 1
        elif response.status_code == 403:
            print(f"ERROR: Access forbidden - token may lack permissions")
            print(f"Response: {response.text[:500]}")
            return 1
        else:
            print(f"ERROR: API returned status {response.status_code}")
            print(f"Response: {response.text[:500]}")
            return 1

    except requests.exceptions.Timeout:
        print("ERROR: Request timed out connecting to ThousandEyes API")
        return 1
    except requests.exceptions.ConnectionError as e:
        print(f"ERROR: Connection error: {e}")
        return 1
    except Exception as e:
        print(f"ERROR: Unexpected error: {e}")
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
