"""Core synchronization service between ThousandEyes and Splunk O11y."""
import time
import requests
from typing import List, Dict, Optional
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor, as_completed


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

    def get_o11y_users(self, org: Dict) -> List[Dict]:
        """
        Fetch users from a single Splunk Observability organisation.
        Uses the /v2/organization/member endpoint to get all org members.

        Args:
            org: Dict with keys 'name', 'api_token', 'api_url'

        Returns:
            List of user dictionaries with 'email', 'name', 'id', and 'active' fields.
        """
        org_name = org.get('name', 'unknown')
        api_token = org.get('api_token', '')
        api_url = org.get('api_url', '')

        print(f"  Fetching users from O11y org: {org_name}")

        if not api_token:
            print(f"  ERROR: No API token configured for org '{org_name}'")
            return []

        try:
            endpoint = f"{api_url}/organization/member"
            headers = {
                'X-SF-TOKEN': api_token,
                'Content-Type': 'application/json'
            }

            print(f"    Calling: {endpoint}")
            response = requests.get(endpoint, headers=headers, timeout=30)

            if response.status_code == 200:
                members = response.json()
                users = []

                for member in members.get('results', []):
                    user = {
                        'email': member.get('email', ''),
                        'name': member.get('fullName', member.get('email', '')),
                        'id': member.get('id', ''),
                        'active': member.get('active', True)
                    }
                    if user['email'] and user['active']:
                        users.append(user)

                print(f"    Fetched {len(users)} active user(s) from '{org_name}'")
                return users

            elif response.status_code == 401:
                print(f"    ERROR: Authentication failed for org '{org_name}'")
                return []
            elif response.status_code == 403:
                print(f"    ERROR: Access forbidden for org '{org_name}'")
                return []
            else:
                print(f"    ERROR: API returned status {response.status_code} for org '{org_name}'")
                print(f"    Response: {response.text[:200]}")
                return []

        except requests.exceptions.Timeout:
            print(f"    ERROR: Request timed out for org '{org_name}'")
            return []
        except requests.exceptions.ConnectionError as e:
            print(f"    ERROR: Connection error for org '{org_name}': {e}")
            return []
        except requests.exceptions.RequestException as e:
            print(f"    ERROR: Request failed for org '{org_name}': {e}")
            return []
        except Exception as e:
            print(f"    ERROR: Unexpected error fetching users from org '{org_name}': {e}")
            return []

    def _fetch_user_details(self, user_id: str) -> Optional[Dict]:
        """
        Fetch detailed information for a single user from ThousandEyes.
        Uses the /v7/users/{id} endpoint to get user details including roles.

        Args:
            user_id: The user ID to fetch details for

        Returns:
            User dictionary with detailed information including roles, or None if failed
        """
        api_token = self.config.te_api_token
        api_url = self.config.te_api_url
        account_group_id = self.config.te_account_group_id

        try:
            endpoint = f"{api_url}/users/{user_id}"
            headers = {
                'Authorization': f'Bearer {api_token}',
                'Content-Type': 'application/json'
            }

            # Add account group context if configured
            params = {}
            if account_group_id:
                params['aid'] = account_group_id

            response = requests.get(endpoint, headers=headers, params=params, timeout=30)

            if response.status_code == 200:
                user_data = response.json()

                # Extract roles - API can return in two different formats:
                # 1. accountGroupRoles: nested structure (when filtering by account group)
                # 2. allAccountGroupRoles: flat array (when no filter or some contexts)
                roles = []

                # Try accountGroupRoles first (nested structure)
                account_group_roles = user_data.get('accountGroupRoles', [])
                for ag_role in account_group_roles:
                    roles.extend(ag_role.get('roles', []))

                # If no roles found, try allAccountGroupRoles (flat array)
                if not roles:
                    roles = user_data.get('allAccountGroupRoles', [])

                return {
                    'email': user_data.get('email', ''),
                    'name': user_data.get('name', user_data.get('email', '')),
                    'id': user_data.get('uid', user_id),
                    'roles': roles
                }
            else:
                print(f"  Warning: Failed to fetch details for user {user_id}: HTTP {response.status_code}")
                return None

        except Exception as e:
            print(f"  Warning: Error fetching details for user {user_id}: {e}")
            return None

    def get_te_users(self) -> List[Dict]:
        """
        Fetch users from ThousandEyes with their roles.
        First calls /v7/users to get basic user list, then fetches detailed
        info for each user in parallel to get role information.

        Returns:
            List of user dictionaries with 'email', 'name', 'id', and 'roles' fields.
        """
        print("Fetching users from ThousandEyes...")

        api_token = self.config.te_api_token
        api_url = self.config.te_api_url
        account_group_id = self.config.te_account_group_id

        if not api_token:
            print("  Warning: TE API token not configured (TE_API_TOKEN)")
            print("  Skipping TE user fetch - assuming empty user list")
            return []

        try:
            # Step 1: Fetch basic user list to get user IDs
            endpoint = f"{api_url}/users"
            headers = {
                'Authorization': f'Bearer {api_token}',
                'Content-Type': 'application/json'
            }

            # Add account group context if configured
            params = {}
            if account_group_id:
                params['aid'] = account_group_id
                print(f"  Using account group ID: {account_group_id}")

            print(f"  Calling: {endpoint}")
            response = requests.get(endpoint, headers=headers, params=params, timeout=30)

            if response.status_code == 200:
                data = response.json()
                basic_users = data.get('users', [])

                if not basic_users:
                    print(f"  No users found in ThousandEyes")
                    return []

                print(f"  Found {len(basic_users)} user(s), fetching detailed information...")

                # Step 2: Fetch detailed info for each user in parallel
                users = []
                user_ids = [u.get('uid') for u in basic_users if u.get('uid')]

                # Use ThreadPoolExecutor for parallel requests (max 10 concurrent)
                with ThreadPoolExecutor(max_workers=10) as executor:
                    # Submit all fetch tasks
                    future_to_id = {
                        executor.submit(self._fetch_user_details, uid): uid
                        for uid in user_ids
                    }

                    # Collect results as they complete
                    for future in as_completed(future_to_id):
                        user_detail = future.result()
                        if user_detail and user_detail.get('email'):
                            users.append(user_detail)

                print(f"  Successfully fetched {len(users)} user(s) from ThousandEyes")
                return users

            elif response.status_code == 401:
                print(f"  ERROR: Authentication failed - check TE_API_TOKEN")
                print(f"  Response: {response.text[:500]}")
                return []
            elif response.status_code == 403:
                print(f"  ERROR: Access forbidden - token may lack permissions")
                print(f"  Response: {response.text[:500]}")
                return []
            else:
                print(f"  ERROR: API returned status {response.status_code}")
                print(f"  Response: {response.text[:500]}")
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

    def write_TE_create_user(self, user: Dict, role_ids: List[str] = None) -> bool:
        """
        Create a user in ThousandEyes with specified roles.

        Args:
            user: User dictionary with 'email' and 'name' fields
            role_ids: List of role IDs to assign (optional)

        Returns:
            True if successful, False otherwise
        """
        email = user.get('email', 'unknown')
        name = user.get('name', 'Unknown User')

        api_token = self.config.te_api_token
        api_url = self.config.te_api_url
        account_group_id = self.config.te_account_group_id

        if not api_token or not account_group_id:
            print(f"  [ERROR] Missing TE_API_TOKEN or TE_ACCOUNT_GROUP_ID")
            return False

        # Determine roles to assign
        if role_ids is None:
            # Check if user is an admin
            admin_info = self.get_admin_info(email)
            if admin_info and admin_info.get('roles'):
                # Use roles from te_admins.json
                role_ids = [role['roleId'] for role in admin_info['roles']]
                role_desc = ", ".join([role['roleName'] for role in admin_info['roles']])
            else:
                # Default to Demo User role (5673164) for non-admins
                role_ids = ['5673164']
                role_desc = "Demo User"
        else:
            role_desc = f"{len(role_ids)} role(s)"

        print(f"  [WRITE_TE] Creating user: {name} ({email}) - Roles: {role_desc}")

        try:
            # Build request body
            user_data = {
                "name": name,
                "email": email,
                "loginAccountGroupId": str(account_group_id)
            }

            # Add role assignments
            if role_ids:
                user_data["accountGroupRoles"] = [
                    {
                        "accountGroupId": str(account_group_id),
                        "roleIds": [str(rid) for rid in role_ids]
                    }
                ]

            # Create the user
            endpoint = f"{api_url}/users"
            headers = {
                'Authorization': f'Bearer {api_token}',
                'Content-Type': 'application/json'
            }

            response = requests.post(endpoint, headers=headers, json=user_data, timeout=30)

            if response.status_code == 201:
                created_user = response.json()
                print(f"    ✓ Created successfully (User ID: {created_user.get('uid')})")
                return True
            elif response.status_code == 409:
                print(f"    ⚠ User already exists")
                return True  # Consider this success
            else:
                print(f"    ✗ Failed: HTTP {response.status_code} - {response.text[:200]}")
                return False

        except Exception as e:
            print(f"    ✗ Error creating user: {e}")
            return False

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
        return any(admin.get('email').lower() == email.lower() for admin in self.te_admins)

    def get_admin_info(self, email: str) -> Optional[Dict]:
        """Get admin information including roles from te_admins list."""
        for admin in self.te_admins:
            if admin.get('email', '').lower() == email.lower():
                return admin
        return None

    def matches_email_filter(self, email: str) -> bool:
        """
        Check if an email matches any of the configured filter patterns.

        Supports:
          - Wildcard domain patterns: *.splunk.com  (matches any@splunk.com or any@sub.splunk.com)
          - Exact email matches:      user@example.com

        Args:
            email: Email address to check

        Returns:
            True if email matches any pattern, False otherwise.
            If no filters configured, returns True (allow all).
        """
        import fnmatch

        email_filters = self.config.o11y_email_filter

        # If no filters configured, allow all emails
        if not email_filters:
            return True

        email_lower = email.lower()

        # Extract the domain part of the email (everything after @)
        email_domain = email_lower.split('@')[1] if '@' in email_lower else ''

        for pattern in email_filters:
            pattern_lower = pattern.lower()

            # Handle wildcard domain patterns like *.splunk.com
            if pattern_lower.startswith('*.'):
                base_domain = pattern_lower[2:]  # e.g. 'splunk.com'
                # Match user@splunk.com  or  user@sub.splunk.com
                if email_domain == base_domain or email_domain.endswith('.' + base_domain):
                    return True
            # Handle exact email matches
            elif email_lower == pattern_lower:
                return True

        return False

    def sync_users(self):
        """
        Synchronize users between O11y and ThousandEyes using a multi-org
        intersection algorithm.

        Algorithm:
          1. Ensure all TE admins exist in ThousandEyes.
          2. For each configured O11y org (in order):
               a. Fetch org members (applying email filter).
               b. Create any new users in TE.
               c. Remove from deletion_candidates anyone present in this org
                  (a user must be absent from ALL orgs to be a deletion candidate).
          3. Delete the remaining deletion_candidates from TE (they were absent
             from every O11y org and are not admins).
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

            # Discover configured O11y orgs
            orgs = self.config.o11y_orgs
            if not orgs:
                print("ERROR: No O11y orgs configured (O11Y_ORG_1_TOKEN is required)")
                return

            print(f"Configured O11y orgs: {len(orgs)}")
            for org in orgs:
                print(f"  - {org['name']} ({org['api_url']})")

            # Fetch current TE users once (used for all orgs)
            te_users = self.get_te_users()
            te_user_by_email = {u['email'].lower(): u for u in te_users}
            te_emails = set(te_user_by_email.keys())
            admin_emails = {a['email'].lower() for a in self.te_admins}

            print(f"\nCurrent State:")
            print(f"  TE users: {len(te_users)}")
            print(f"  Configured TE admins: {len(self.te_admins)}")
            print(f"  O11y orgs to process: {len(orgs)}")

            # Step 1: Ensure all admins exist in TE
            print("\nStep 1: Ensuring all configured admins exist in ThousandEyes...")
            admins_created = 0
            for admin in self.te_admins:
                admin_email = admin['email'].lower()
                if admin_email not in te_emails:
                    if self.write_TE_create_user(admin):
                        admins_created += 1
                        te_emails.add(admin_email)
            if admins_created > 0:
                print(f"  Created {admins_created} admin user(s)")
            else:
                print(f"  All admins already exist in TE")

            # Initialise deletion_candidates: all current TE non-admin users.
            # A user is removed from this set as soon as they are found in any org.
            deletion_candidates: Dict[str, Dict] = {
                email: te_user_by_email[email]
                for email in te_emails
                if email not in admin_emails
            }

            # Email filter description for logging
            email_filters = self.config.o11y_email_filter
            if email_filters:
                filter_desc = ", ".join(email_filters[:3])
                if len(email_filters) > 3:
                    filter_desc += f", +{len(email_filters) - 3} more"
            else:
                filter_desc = "(all emails)"

            # Step 2: Process each O11y org
            total_created = 0
            total_filtered = 0

            for org_index, org in enumerate(orgs, start=1):
                org_name = org['name']
                print(f"\nStep 2.{org_index}: Processing O11y org '{org_name}' "
                      f"(filter: {filter_desc})...")

                org_users = self.get_o11y_users(org)
                org_emails_matched: set = set()

                users_created_this_org = 0
                users_filtered_this_org = 0

                for org_user in org_users:
                    org_email = org_user['email'].lower()

                    if not self.matches_email_filter(org_email):
                        users_filtered_this_org += 1
                        continue

                    # Track this email as "seen in at least one org"
                    org_emails_matched.add(org_email)

                    # Create user in TE if not already present
                    if org_email not in te_emails:
                        if self.write_TE_create_user(org_user):
                            users_created_this_org += 1
                            te_emails.add(org_email)
                            total_created += 1

                # Remove matched emails from deletion_candidates
                for email in org_emails_matched:
                    deletion_candidates.pop(email, None)

                total_filtered += users_filtered_this_org
                print(f"  Users seen in '{org_name}': {len(org_emails_matched)} "
                      f"(created: {users_created_this_org}, "
                      f"filtered: {users_filtered_this_org})")
                print(f"  Deletion candidates remaining after this org: "
                      f"{len(deletion_candidates)}")

            # Step 3: Delete TE users absent from every O11y org
            print(f"\nStep 3: Removing {len(deletion_candidates)} ThousandEyes user(s) "
                  f"absent from all O11y orgs (preserving admins)...")

            users_deleted = 0
            if deletion_candidates:
                for email, user in deletion_candidates.items():
                    print(f"  - {user.get('name', 'Unknown')} ({email})")

                for email, user in deletion_candidates.items():
                    if self.write_TE_delete_user(user):
                        users_deleted += 1
                print(f"  Deleted {users_deleted} user(s)")
            else:
                print(f"  No users to delete")

            elapsed_time = time.time() - start_time
            self.last_sync_time = datetime.now()

            print(f"\n{'='*60}")
            print(f"Sync completed in {elapsed_time:.2f} seconds")
            print(f"Summary: {admins_created} admins created, "
                  f"{total_created} users created, "
                  f"{total_filtered} filtered, "
                  f"{users_deleted} users deleted")
            print(f"{'='*60}\n")

        except Exception as e:
            print(f"Error during sync: {e}")
            raise
        finally:
            self.sync_in_progress = False
