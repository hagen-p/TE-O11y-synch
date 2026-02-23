#!/usr/bin/env python3
"""Check detailed user information across all account groups."""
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
    if len(sys.argv) < 2:
        print("Usage: python3 check_user_details.py <user_id>")
        print("\nExample:")
        print("  python3 check_user_details.py 3651991")
        return 1

    user_id = sys.argv[1]

    # Load environment variables
    load_dotenv()

    print("="*80)
    print(f"User Details Check for User ID: {user_id}")
    print("="*80)
    print()

    # Initialize config
    config = Config()
    api_token = config.te_api_token
    api_url = config.te_api_url

    if not api_token:
        print("ERROR: TE API token not configured (TE_API_TOKEN)")
        return 1

    # Fetch user details WITHOUT account group context
    print("1. Fetching user details WITHOUT account group context:")
    print("-" * 80)

    try:
        endpoint = f"{api_url}/users/{user_id}"
        headers = {
            'Authorization': f'Bearer {api_token}',
            'Content-Type': 'application/json'
        }

        print(f"  Calling: {endpoint}")
        response = requests.get(endpoint, headers=headers, timeout=30)

        if response.status_code == 200:
            user_data = response.json()
            print(f"\n✓ Success! User data retrieved.\n")
            print(json.dumps(user_data, indent=2))
        else:
            print(f"\n✗ Error: HTTP {response.status_code}")
            print(f"Response: {response.text[:500]}")

    except Exception as e:
        print(f"\n✗ Error: {e}")
        import traceback
        traceback.print_exc()

    # Fetch user details WITH account group context
    print("\n\n2. Fetching user details WITH account group context (2114135):")
    print("-" * 80)

    try:
        endpoint = f"{api_url}/users/{user_id}"
        headers = {
            'Authorization': f'Bearer {api_token}',
            'Content-Type': 'application/json'
        }
        params = {'aid': '2114135'}

        print(f"  Calling: {endpoint}?aid=2114135")
        response = requests.get(endpoint, headers=headers, params=params, timeout=30)

        if response.status_code == 200:
            user_data = response.json()
            print(f"\n✓ Success! User data retrieved.\n")
            print(json.dumps(user_data, indent=2))
        else:
            print(f"\n✗ Error: HTTP {response.status_code}")
            print(f"Response: {response.text[:500]}")

    except Exception as e:
        print(f"\n✗ Error: {e}")

    # Fetch user details with OTHER account group context
    print("\n\n3. Fetching user details WITH account group context (1299766):")
    print("-" * 80)

    try:
        endpoint = f"{api_url}/users/{user_id}"
        headers = {
            'Authorization': f'Bearer {api_token}',
            'Content-Type': 'application/json'
        }
        params = {'aid': '1299766'}

        print(f"  Calling: {endpoint}?aid=1299766")
        response = requests.get(endpoint, headers=headers, params=params, timeout=30)

        if response.status_code == 200:
            user_data = response.json()
            print(f"\n✓ Success! User data retrieved.\n")
            print(json.dumps(user_data, indent=2))
        else:
            print(f"\n✗ Error: HTTP {response.status_code}")
            print(f"Response: {response.text[:500]}")

    except Exception as e:
        print(f"\n✗ Error: {e}")

    print("\n" + "="*80)
    return 0


if __name__ == "__main__":
    sys.exit(main())
