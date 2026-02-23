#!/usr/bin/env python3
"""Update TE admins configuration file with current role information from ThousandEyes."""
import sys
import os
import json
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
    print("Update TE Admins Configuration with Current Roles")
    print("="*80)
    print()

    # Initialize config and sync service
    config = Config()
    sync_service = SyncService(config)

    # Load current admin configuration
    print("Loading current admin configuration...")
    current_admins = config.load_te_admins()
    print(f"  Found {len(current_admins)} admin(s) in configuration")

    # Fetch current users from ThousandEyes with their roles
    print("\nFetching current users from ThousandEyes...")
    te_users = sync_service.get_te_users()

    if not te_users:
        print("ERROR: Could not fetch users from ThousandEyes")
        return 1

    # Create a mapping of email to user data
    te_users_by_email = {user['email'].lower(): user for user in te_users}

    # Update admins with role information
    print(f"\nUpdating admin configuration with role information...")
    updated_admins = []

    for admin in current_admins:
        email = admin.get('email', '').lower()

        # Find matching user in ThousandEyes
        te_user = te_users_by_email.get(email)

        updated_admin = {
            "name": admin.get('name', ''),
            "email": admin.get('email', '')
        }

        if te_user:
            user_id = te_user.get('id', '')
            roles = te_user.get('roles', [])

            # Add user ID
            if user_id:
                updated_admin["userId"] = user_id

            # Add role information
            if roles:
                updated_admin["roles"] = [
                    {
                        "roleName": role.get('name', ''),
                        "roleId": role.get('roleId', ''),
                        "hasManagementPermissions": role.get('hasManagementPermissions', False),
                        "isBuiltin": role.get('isBuiltin', False)
                    }
                    for role in roles
                ]
                print(f"  ✓ {admin.get('name')}: {len(roles)} role(s)")
            else:
                updated_admin["roles"] = []
                print(f"  ⚠ {admin.get('name')}: No roles assigned")
        else:
            updated_admin["roles"] = []
            print(f"  ✗ {admin.get('name')}: NOT FOUND in ThousandEyes")

        updated_admins.append(updated_admin)

    # Create updated configuration
    updated_config = {
        "description": "ThousandEyes Admin Users Configuration - These users will always be created or kept in ThousandEyes independent of their presence in O11y. Role information is preserved to restore proper permissions.",
        "lastUpdated": "",  # Will be filled by timestamp
        "accountGroupId": config.te_account_group_id,
        "admins": updated_admins
    }

    # Add timestamp
    from datetime import datetime
    updated_config["lastUpdated"] = datetime.utcnow().strftime('%Y-%m-%dT%H:%M:%SZ')

    # Write updated configuration
    config_file = config.te_admins_file
    print(f"\nWriting updated configuration to {config_file}...")

    try:
        with open(config_file, 'w') as f:
            json.dump(updated_config, f, indent=2)
        print(f"✓ Configuration file updated successfully!")
    except Exception as e:
        print(f"✗ ERROR: Failed to write configuration file: {e}")
        return 1

    # Show summary
    print("\n" + "="*80)
    print("Summary:")
    print("="*80)

    admins_with_roles = sum(1 for admin in updated_admins if admin.get('roles'))
    admins_without_roles = sum(1 for admin in updated_admins if not admin.get('roles'))

    print(f"  Total admins: {len(updated_admins)}")
    print(f"  Admins with roles: {admins_with_roles}")
    print(f"  Admins without roles: {admins_without_roles}")

    # Show role breakdown
    role_counts = {}
    for admin in updated_admins:
        for role in admin.get('roles', []):
            role_name = role.get('roleName', 'Unknown')
            role_counts[role_name] = role_counts.get(role_name, 0) + 1

    if role_counts:
        print("\n  Role distribution:")
        for role_name, count in sorted(role_counts.items()):
            print(f"    - {role_name}: {count} user(s)")

    print("="*80)

    return 0


if __name__ == "__main__":
    sys.exit(main())
