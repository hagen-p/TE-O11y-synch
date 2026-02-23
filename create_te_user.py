#!/usr/bin/env python3
"""Utility script to create a user in ThousandEyes."""
import sys
import os
import json
import requests
from dotenv import load_dotenv

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from config import Config


def get_account_groups(config):
    """Fetch account groups to get the default account group ID."""
    api_token = config.te_api_token
    api_url = config.te_api_url

    try:
        endpoint = f"{api_url}/account-groups"
        headers = {
            'Authorization': f'Bearer {api_token}',
            'Content-Type': 'application/json'
        }

        response = requests.get(endpoint, headers=headers, timeout=30)

        if response.status_code == 200:
            data = response.json()
            account_groups = data.get('accountGroups', [])
            return account_groups
        else:
            print(f"  Warning: Failed to fetch account groups: HTTP {response.status_code}")
            return []

    except Exception as e:
        print(f"  Warning: Error fetching account groups: {e}")
        return []


def create_user(config, name, email, role_id=None):
    """
    Create a new user in ThousandEyes.

    Args:
        config: Configuration object
        name: User's display name
        email: User's email address
        role_id: Role ID to assign (optional)

    Returns:
        True if successful, False otherwise
    """
    api_token = config.te_api_token
    api_url = config.te_api_url
    account_group_id = config.te_account_group_id

    if not api_token:
        print("ERROR: TE API token not configured (TE_API_TOKEN)")
        return False

    if not account_group_id:
        print("ERROR: TE Account Group ID not configured (TE_ACCOUNT_GROUP_ID)")
        print("Please set TE_ACCOUNT_GROUP_ID in your .env file")
        print("Run 'python3 list_account_groups.py' to see available account groups")
        return False

    try:
        print(f"Using configured account group ID: {account_group_id}")

        # Build request body
        user_data = {
            "name": name,
            "email": email,
            "loginAccountGroupId": str(account_group_id)
        }

        # Add role if specified
        if role_id:
            user_data["accountGroupRoles"] = [
                {
                    "accountGroupId": str(account_group_id),
                    "roleIds": [str(role_id)]
                }
            ]
            print(f"  Assigning role ID: {role_id}")

        # Create the user
        endpoint = f"{api_url}/users"
        headers = {
            'Authorization': f'Bearer {api_token}',
            'Content-Type': 'application/json'
        }

        print(f"\nCreating user in ThousandEyes...")
        print(f"  Name: {name}")
        print(f"  Email: {email}")
        print(f"  Endpoint: {endpoint}")
        print(f"  Request body: {json.dumps(user_data, indent=2)}")

        response = requests.post(endpoint, headers=headers, json=user_data, timeout=30)

        if response.status_code == 201:
            created_user = response.json()
            print(f"\n✓ SUCCESS: User created successfully!")
            print(f"\nUser Details:")
            print(f"  User ID: {created_user.get('uid')}")
            print(f"  Name: {created_user.get('name')}")
            print(f"  Email: {created_user.get('email')}")
            print(f"  Date Registered: {created_user.get('dateRegistered')}")

            if created_user.get('accountGroupRoles'):
                print(f"\nAssigned Roles:")
                print(json.dumps(created_user.get('accountGroupRoles'), indent=2))

            return True

        elif response.status_code == 400:
            print(f"\n✗ ERROR: Bad request - validation failed")
            print(f"  Response: {response.text}")
            return False
        elif response.status_code == 401:
            print(f"\n✗ ERROR: Authentication failed - check TE_API_TOKEN")
            print(f"  Response: {response.text}")
            return False
        elif response.status_code == 403:
            print(f"\n✗ ERROR: Access forbidden - token may lack permissions")
            print(f"  Response: {response.text}")
            return False
        elif response.status_code == 409:
            print(f"\n✗ ERROR: Conflict - user may already exist")
            print(f"  Response: {response.text}")
            return False
        else:
            print(f"\n✗ ERROR: API returned status {response.status_code}")
            print(f"  Response: {response.text}")
            return False

    except requests.exceptions.Timeout:
        print("\n✗ ERROR: Request timed out connecting to ThousandEyes API")
        return False
    except requests.exceptions.ConnectionError as e:
        print(f"\n✗ ERROR: Connection error: {e}")
        return False
    except Exception as e:
        print(f"\n✗ ERROR: Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """Main entry point."""
    # Load environment variables from .env file
    load_dotenv()

    print("="*80)
    print("Create ThousandEyes User")
    print("="*80)
    print()

    # Get user details from command line arguments
    if len(sys.argv) < 3:
        print("Usage: python3 create_te_user.py <name> <email> [role_id]")
        print("\nExample:")
        print("  python3 create_te_user.py \"John Doe\" john.doe@example.com 5673164")
        print("\nAvailable role IDs (from list_te_roles.sh):")
        print("  5672653 - Organization Admin (with management permissions)")
        print("  5672652 - Account Admin")
        print("  5672651 - Regular User")
        print("  5673164 - Demo User")
        return 1

    name = sys.argv[1]
    email = sys.argv[2]
    role_id = sys.argv[3] if len(sys.argv) > 3 else None

    # Initialize config
    config = Config()

    # Create the user
    success = create_user(config, name, email, role_id)

    print()
    print("="*80)

    return 0 if success else 1


if __name__ == "__main__":
    sys.exit(main())
