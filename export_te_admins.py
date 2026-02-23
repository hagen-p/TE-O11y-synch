#!/usr/bin/env python3
"""Utility script to export ThousandEyes admin users in JSON or YAML format."""
import sys
import os
import json
import yaml
import argparse
from dotenv import load_dotenv

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from config import Config
from sync_service import SyncService


def is_admin_role(roles):
    """
    Check if user has admin roles.

    Admin role names typically include:
    - Organization Admin
    - Account Admin
    - Admin
    """
    if not roles:
        return False

    admin_keywords = ['admin', 'administrator', 'organization admin', 'account admin']

    for role in roles:
        role_name = role.get('roleName', '').lower()
        if any(keyword in role_name for keyword in admin_keywords):
            return True

    return False


def filter_admins(users, include_all=False):
    """
    Filter users to get only admins.

    Args:
        users: List of user dictionaries
        include_all: If True, include all users regardless of role

    Returns:
        List of admin users with name and email
    """
    admins = []

    for user in users:
        # If include_all flag is set, or user has admin role
        if include_all or is_admin_role(user.get('roles', [])):
            admins.append({
                'name': user.get('name', ''),
                'email': user.get('email', '')
            })

    return admins


def export_json(admins, output_file=None):
    """Export admins in JSON format matching te_admins.json structure."""
    output = {
        "description": "ThousandEyes Admin Users Configuration - These users will always be created or kept in ThousandEyes independent of their presence in O11y",
        "admins": admins
    }

    json_str = json.dumps(output, indent=2)

    if output_file:
        with open(output_file, 'w') as f:
            f.write(json_str + '\n')
        print(f"JSON exported to: {output_file}")
    else:
        print(json_str)


def export_yaml(admins, output_file=None):
    """Export admins in YAML format."""
    output = {
        "description": "ThousandEyes Admin Users Configuration - These users will always be created or kept in ThousandEyes independent of their presence in O11y",
        "admins": admins
    }

    yaml_str = yaml.dump(output, default_flow_style=False, sort_keys=False)

    if output_file:
        with open(output_file, 'w') as f:
            f.write(yaml_str)
        print(f"YAML exported to: {output_file}")
    else:
        print(yaml_str)


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description='Export ThousandEyes admin users in JSON or YAML format',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Export admins to JSON (default)
  ./export_te_admins.py

  # Export admins to YAML
  ./export_te_admins.py --format yaml

  # Export all users (not just admins)
  ./export_te_admins.py --all

  # Save to file
  ./export_te_admins.py --output config/te_admins.json
  ./export_te_admins.py --format yaml --output config/te_admins.yaml
        """
    )

    parser.add_argument(
        '-f', '--format',
        choices=['json', 'yaml'],
        default='json',
        help='Output format (default: json)'
    )

    parser.add_argument(
        '-o', '--output',
        type=str,
        help='Output file path (prints to stdout if not specified)'
    )

    parser.add_argument(
        '-a', '--all',
        action='store_true',
        help='Export all users, not just admins'
    )

    args = parser.parse_args()

    # Load environment variables from .env file
    load_dotenv()

    # Initialize config and sync service
    config = Config()
    sync_service = SyncService(config)

    # Fetch users from ThousandEyes
    print("Fetching users from ThousandEyes...", file=sys.stderr)
    te_users = sync_service.get_te_users()

    if not te_users:
        print("ERROR: No users found or unable to fetch users from ThousandEyes.", file=sys.stderr)
        print("Please check your TE_API_TOKEN is configured correctly.", file=sys.stderr)
        return 1

    # Filter for admins (or all users if --all flag)
    if args.all:
        print(f"\nExporting all {len(te_users)} users...\n", file=sys.stderr)
        admins = filter_admins(te_users, include_all=True)
    else:
        admins = filter_admins(te_users, include_all=False)
        print(f"\nFound {len(admins)} admin user(s) out of {len(te_users)} total users...\n", file=sys.stderr)

        if len(admins) == 0:
            print("WARNING: No admin users found. This might mean:", file=sys.stderr)
            print("  1. No users have admin roles assigned", file=sys.stderr)
            print("  2. The API token doesn't have permission to read role data", file=sys.stderr)
            print("  3. Role names don't match expected admin keywords", file=sys.stderr)
            print("\nUse --all flag to export all users instead.\n", file=sys.stderr)

    # Sort by name
    admins = sorted(admins, key=lambda x: x.get('name', '').lower())

    # Export in requested format
    if args.format == 'yaml':
        export_yaml(admins, args.output)
    else:
        export_json(admins, args.output)

    return 0


if __name__ == "__main__":
    sys.exit(main())
