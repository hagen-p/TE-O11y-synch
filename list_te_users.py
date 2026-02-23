#!/usr/bin/env python3
"""Utility script to list current users in ThousandEyes including their roles."""
import sys
import os
import json
from dotenv import load_dotenv

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from config import Config
from sync_service import SyncService


def format_roles(roles):
    """Format the roles list into a readable string."""
    if not roles:
        return "No roles"

    role_names = []
    for role in roles:
        # API returns 'name' field, not 'roleName'
        role_name = role.get('name', role.get('roleName', 'Unknown'))
        account_group = role.get('accountGroupName', '')

        # Add indicator for management permissions
        if role.get('hasManagementPermissions'):
            role_name = f"{role_name} [Admin]"

        if account_group:
            role_names.append(f"{role_name} ({account_group})")
        else:
            role_names.append(role_name)

    return ", ".join(role_names)


def main():
    """Main entry point."""
    # Load environment variables from .env file
    load_dotenv()

    print("="*80)
    print("ThousandEyes User List")
    print("="*80)
    print()

    # Initialize config and sync service
    config = Config()
    sync_service = SyncService(config)

    # Fetch users from ThousandEyes
    te_users = sync_service.get_te_users()

    if not te_users:
        print("No users found or unable to fetch users from ThousandEyes.")
        print("Please check your TE_API_TOKEN is configured correctly.")
        return 1

    print(f"Found {len(te_users)} user(s) in ThousandEyes:\n")

    # Display users in a table format
    print(f"{'Name':<30} {'Email':<40} {'Roles'}")
    print("-"*80)

    # Sort users by name for easier reading
    sorted_users = sorted(te_users, key=lambda x: x.get('name', '').lower())

    for user in sorted_users:
        name = user.get('name', 'Unknown')
        email = user.get('email', 'unknown@example.com')
        roles = user.get('roles', [])

        # Truncate name if too long
        if len(name) > 28:
            name = name[:25] + "..."

        # Truncate email if too long
        if len(email) > 38:
            email = email[:35] + "..."

        roles_str = format_roles(roles)

        print(f"{name:<30} {email:<40} {roles_str}")

    print()
    print("="*80)
    print(f"Total: {len(te_users)} user(s)")
    print("="*80)

    # Show detailed role information for debugging
    print("\n")
    print("="*80)
    print("Detailed Role Information (Raw API Data)")
    print("="*80)
    print()

    for user in sorted_users:
        name = user.get('name', 'Unknown')
        email = user.get('email', 'unknown@example.com')
        roles = user.get('roles', [])

        print(f"\n{name} ({email}):")
        print(f"  User ID: {user.get('id', 'N/A')}")
        if roles:
            print(f"  Roles (raw): {json.dumps(roles, indent=4)}")
        else:
            print(f"  Roles: None/Empty")

    print()
    print("="*80)

    return 0


if __name__ == "__main__":
    sys.exit(main())
