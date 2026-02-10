"""Core synchronization service between ThousandEyes and Splunk O11y."""
import time
import requests
from typing import List, Dict, Optional
from datetime import datetime


class SyncService:
    """Handles user synchronization between ThousandEyes and Splunk O11y."""

    def __init__(self, config):
        self.config = config
        self.te_admins = []
        self.last_sync_time = None
        self.sync_in_progress = False

    def load_admins(self):
        """Load ThousandEyes admin users from configuration."""
        self.te_admins = self.config.load_te_admins()
        print(f"Loaded {len(self.te_admins)} ThousandEyes admin(s)")
        for admin in self.te_admins:
            print(f"  - {admin.get('name')} ({admin.get('email')})")

    def get_o11y_users(self) -> List[Dict]:
        """
        Fetch users from Splunk Observability.
        Uses the /v2/organization/member endpoint to get all org members.

        Returns:
            List of user dictionaries with 'email' and 'name' fields.
        """
        print("Fetching users from Splunk O11y...")

        api_token = self.config.o11y_api_token
        api_url = self.config.o11y_api_url

        if not api_token:
            print("ERROR: O11y API token not configured (O11Y_API_TOKEN)")
            return []

        try:
            # Splunk O11y API endpoint for organization members
            endpoint = f"{api_url}/organization/member"

            headers = {
                'X-SF-TOKEN': api_token,
                'Content-Type': 'application/json'
            }

            print(f"  Calling: {endpoint}")
            response = requests.get(endpoint, headers=headers, timeout=30)

            if response.status_code == 200:
                members = response.json()
                users = []

                # Parse the response and extract user information
                for member in members.get('results', []):
                    user = {
                        'email': member.get('email', ''),
                        'name': member.get('fullName', member.get('email', '')),
                        'id': member.get('id', ''),
                        'active': member.get('active', True)
                    }
                    # Only include active users with valid emails
                    if user['email'] and user['active']:
                        users.append(user)

                print(f"  Successfully fetched {len(users)} active user(s) from Splunk O11y")
                return users

            elif response.status_code == 401:
                print(f"  ERROR: Authentication failed - check O11Y_API_TOKEN")
                return []
            elif response.status_code == 403:
                print(f"  ERROR: Access forbidden - token may lack permissions")
                return []
            else:
                print(f"  ERROR: API returned status {response.status_code}")
                print(f"  Response: {response.text[:200]}")
                return []

        except requests.exceptions.Timeout:
            print("  ERROR: Request timed out connecting to Splunk O11y API")
            return []
        except requests.exceptions.ConnectionError as e:
            print(f"  ERROR: Connection error: {e}")
            return []
        except requests.exceptions.RequestException as e:
            print(f"  ERROR: Request failed: {e}")
            return []
        except Exception as e:
            print(f"  ERROR: Unexpected error fetching O11y users: {e}")
            return []

    def get_te_users(self) -> List[Dict]:
        """
        Fetch users from ThousandEyes.
        Uses the /v7/users endpoint to get all users in the account.

        Returns:
            List of user dictionaries with 'email', 'name', and 'id' fields.
        """
        print("Fetching users from ThousandEyes...")

        api_token = self.config.te_api_token
        api_url = self.config.te_api_url

        if not api_token:
            print("  Warning: TE API token not configured (TE_API_TOKEN)")
            print("  Skipping TE user fetch - assuming empty user list")
            return []

        try:
            # ThousandEyes API endpoint for users
            endpoint = f"{api_url}/users"

            headers = {
                'Authorization': f'Bearer {api_token}',
                'Content-Type': 'application/json'
            }

            print(f"  Calling: {endpoint}")
            response = requests.get(endpoint, headers=headers, timeout=30)

            if response.status_code == 200:
                data = response.json()
                users = []

                # Parse the response and extract user information
                # ThousandEyes API returns users in 'users' array
                for user_data in data.get('users', []):
                    user = {
                        'email': user_data.get('email', ''),
                        'name': user_data.get('name', user_data.get('email', '')),
                        'id': user_data.get('uid', user_data.get('id', '')),
                        'roles': user_data.get('allAccountGroupRoles', [])
                    }
                    # Only include users with valid emails
                    if user['email']:
                        users.append(user)

                print(f"  Successfully fetched {len(users)} user(s) from ThousandEyes")
                return users

            elif response.status_code == 401:
                print(f"  ERROR: Authentication failed - check TE_API_TOKEN")
                return []
            elif response.status_code == 403:
                print(f"  ERROR: Access forbidden - token may lack permissions")
                return []
            else:
                print(f"  ERROR: API returned status {response.status_code}")
                print(f"  Response: {response.text[:200]}")
                return []

        except requests.exceptions.Timeout:
            print("  ERROR: Request timed out connecting to ThousandEyes API")
            return []
        except requests.exceptions.ConnectionError as e:
            print(f"  ERROR: Connection error: {e}")
            return []
        except requests.exceptions.RequestException as e:
            print(f"  ERROR: Request failed: {e}")
            return []
        except Exception as e:
            print(f"  ERROR: Unexpected error fetching TE users: {e}")
            return []

    def write_TE_create_user(self, user: Dict) -> bool:
        """
        Create a user in ThousandEyes.
        Currently logs the action - TODO: Implement actual API call.

        Args:
            user: User dictionary with 'email' and 'name' fields

        Returns:
            True if successful, False otherwise
        """
        email = user.get('email', 'unknown')
        name = user.get('name', 'Unknown User')
        is_admin = self.is_admin(email)
        role = "Admin" if is_admin else "Read-only"

        print(f"  [WRITE_TE] Creating user: {name} ({email}) - Role: {role}")
        # TODO: Implement actual ThousandEyes API call
        # POST /users endpoint
        return True

    def write_TE_update_user(self, user: Dict) -> bool:
        """
        Update a user in ThousandEyes.
        Currently logs the action - TODO: Implement actual API call.

        Args:
            user: User dictionary with 'email' and 'name' fields

        Returns:
            True if successful, False otherwise
        """
        email = user.get('email', 'unknown')
        name = user.get('name', 'Unknown User')

        print(f"  [WRITE_TE] Updating user: {name} ({email})")
        # TODO: Implement actual ThousandEyes API call
        # PATCH /users/{userId} endpoint
        return True

    def write_TE_delete_user(self, user: Dict) -> bool:
        """
        Delete a user from ThousandEyes.
        Currently logs the action - TODO: Implement actual API call.

        Args:
            user: User dictionary with 'email' and optionally 'id' fields

        Returns:
            True if successful, False otherwise
        """
        email = user.get('email', 'unknown')
        name = user.get('name', 'Unknown User')
        user_id = user.get('id', 'unknown')

        print(f"  [WRITE_TE] Deleting user: {name} ({email}) [ID: {user_id}]")
        # TODO: Implement actual ThousandEyes API call
        # DELETE /users/{userId} endpoint
        return True

    def is_admin(self, email: str) -> bool:
        """Check if a user is in the admin list."""
        return any(admin.get('email') == email for admin in self.te_admins)

    def sync_users(self):
        """
        Synchronize users between O11y and ThousandEyes.
        - Ensures all TE admins exist in ThousandEyes
        - Adds O11y users to ThousandEyes as read-only
        - Removes ThousandEyes users not in O11y (except admins)
        """
        if self.sync_in_progress:
            print("Sync already in progress, skipping...")
            return

        self.sync_in_progress = True
        start_time = time.time()

        try:
            print(f"\n{'='*60}")
            print(f"Starting sync at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
            print(f"{'='*60}\n")

            # Load admin configuration
            self.load_admins()

            # Fetch current users from both platforms
            o11y_users = self.get_o11y_users()
            te_users = self.get_te_users()

            print(f"\nCurrent State:")
            print(f"  O11y users: {len(o11y_users)}")
            print(f"  TE users: {len(te_users)}")
            print(f"  Configured TE admins: {len(self.te_admins)}")

            # Create sets of emails for easier comparison
            o11y_emails = {user['email'].lower() for user in o11y_users}
            te_emails = {user['email'].lower() for user in te_users}
            admin_emails = {admin['email'].lower() for admin in self.te_admins}

            # Calculate what will change
            users_in_both = o11y_emails & te_emails
            only_in_o11y = o11y_emails - te_emails - admin_emails
            only_in_te = te_emails - o11y_emails - admin_emails
            admins_to_create = admin_emails - te_emails

            print(f"\nSync Analysis:")
            print(f"  Users in both systems: {len(users_in_both)}")
            print(f"  Admins to create in TE: {len(admins_to_create)}")
            print(f"  O11y users to add to TE: {len(only_in_o11y)}")
            print(f"  TE users to delete (not in O11y, not admins): {len(only_in_te)}")
            print()

            # Step 1: Ensure all admins exist in TE
            print("Step 1: Ensuring all configured admins exist in ThousandEyes...")
            admins_created = 0
            for admin in self.te_admins:
                admin_email = admin['email'].lower()
                if admin_email not in te_emails:
                    if self.write_TE_create_user(admin):
                        admins_created += 1
            if admins_created > 0:
                print(f"  Created {admins_created} admin user(s)")
            else:
                print(f"  All admins already exist in TE")

            # Step 2: Add O11y users to TE (as read-only)
            print("\nStep 2: Adding O11y users to ThousandEyes as read-only...")
            users_created = 0
            for o11y_user in o11y_users:
                o11y_email = o11y_user['email'].lower()
                # Skip if user already exists in TE or is an admin (already handled)
                if o11y_email not in te_emails and o11y_email not in admin_emails:
                    if self.write_TE_create_user(o11y_user):
                        users_created += 1
            if users_created > 0:
                print(f"  Created {users_created} read-only user(s)")
            else:
                print(f"  No new users to create")

            # Step 3: Remove TE users not in O11y (except admins)
            print("\nStep 3: Removing ThousandEyes users not in O11y (preserving admins)...")
            users_to_delete = []
            for te_user in te_users:
                te_email = te_user['email'].lower()
                # Delete if not in O11y and not an admin
                if te_email not in o11y_emails and te_email not in admin_emails:
                    users_to_delete.append(te_user)

            if users_to_delete:
                print(f"  Found {len(users_to_delete)} user(s) to delete:")
                for user in users_to_delete:
                    print(f"    - {user.get('name', 'Unknown')} ({user.get('email', 'unknown')})")

                users_deleted = 0
                for user in users_to_delete:
                    if self.write_TE_delete_user(user):
                        users_deleted += 1
                print(f"  Deleted {users_deleted} user(s)")
            else:
                print(f"  No users to delete")

            elapsed_time = time.time() - start_time
            self.last_sync_time = datetime.now()

            print(f"\n{'='*60}")
            print(f"Sync completed in {elapsed_time:.2f} seconds")
            print(f"Summary: {admins_created} admins created, {users_created} users created, {users_deleted} users deleted")
            print(f"{'='*60}\n")

        except Exception as e:
            print(f"Error during sync: {e}")
            raise
        finally:
            self.sync_in_progress = False
