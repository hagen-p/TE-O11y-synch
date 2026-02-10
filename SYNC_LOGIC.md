# Sync Logic Documentation

## Overview

The TE-O11y-synch service synchronizes users between Splunk Observability (O11y) and ThousandEyes (TE) with the following key principle:

**ThousandEyes should mirror Splunk O11y users, plus any configured admins**

## Sync Process

The synchronization runs in 3 steps:

### Step 1: Ensure Admins Exist in ThousandEyes

**Goal:** Make sure all configured admin users exist in TE, regardless of their presence in O11y

**Logic:**
```
FOR EACH admin in config/te_admins.json:
    IF admin NOT in ThousandEyes:
        CREATE admin in ThousandEyes with Admin role
```

**Why?** Admins are permanently configured and should always be available in TE, even if they're not in the O11y org.

### Step 2: Add O11y Users to ThousandEyes

**Goal:** Ensure all active O11y users exist in TE as read-only users

**Logic:**
```
FOR EACH user in Splunk O11y:
    IF user NOT in ThousandEyes AND user NOT an admin:
        CREATE user in ThousandEyes with Read-Only role
```

**Why?** This allows all O11y users to have read access to ThousandEyes data.

**Note:** Admins are skipped here because they were already handled in Step 1 with Admin privileges.

### Step 3: Remove TE Users Not in O11y (Except Admins)

**Goal:** Keep TE synchronized by removing users who left the O11y organization

**Logic:**
```
FOR EACH user in ThousandEyes:
    IF user NOT in Splunk O11y AND user NOT a configured admin:
        DELETE user from ThousandEyes
```

**Why?** This ensures that when someone leaves the O11y organization, they're automatically removed from TE.

**Critical:** Admins are NEVER deleted, even if they're not in O11y. They remain until manually removed from the config file.

## User Tracking

### What Gets Tracked

The service tracks:
1. **Current O11y users** - Fetched from Splunk O11y API
2. **Current TE users** - Fetched from ThousandEyes API
3. **Configured admins** - Loaded from `config/te_admins.json`

### Comparison Analysis

Before making changes, the service analyzes:
- **Users in both systems** - Already synchronized
- **Admins to create** - In config but not in TE
- **O11y users to add** - In O11y but not in TE
- **TE users to delete** - In TE but not in O11y (and not admins)

## Example Scenarios

### Scenario 1: New User Joins O11y

**Before:**
- O11y: alice@company.com, bob@company.com
- TE: alice@company.com
- Admins: admin@company.com

**Action:**
- Step 1: No admin changes
- Step 2: CREATE bob@company.com in TE (read-only)
- Step 3: No deletions

**After:**
- TE: alice@company.com, bob@company.com, admin@company.com

### Scenario 2: User Leaves O11y

**Before:**
- O11y: alice@company.com
- TE: alice@company.com, bob@company.com
- Admins: admin@company.com

**Action:**
- Step 1: No admin changes
- Step 2: No new users to create
- Step 3: DELETE bob@company.com from TE (not in O11y, not an admin)

**After:**
- TE: alice@company.com, admin@company.com

### Scenario 3: Admin Not in O11y

**Before:**
- O11y: alice@company.com, bob@company.com
- TE: alice@company.com, bob@company.com
- Admins: admin@company.com (NOT in O11y)

**Action:**
- Step 1: CREATE admin@company.com in TE (admin)
- Step 2: No new users (all already exist)
- Step 3: No deletions (admin is protected)

**After:**
- TE: alice@company.com, bob@company.com, admin@company.com

**Note:** admin@company.com stays in TE even though they're not in O11y!

### Scenario 4: Admin Leaves O11y But Stays as Admin

**Before:**
- O11y: alice@company.com
- TE: alice@company.com, bob@company.com, admin@company.com
- Admins: admin@company.com, bob@company.com

**Action:**
- Step 1: No admin changes (both already exist)
- Step 2: No new users
- Step 3: No deletions (bob is protected as configured admin)

**After:**
- TE: alice@company.com, bob@company.com, admin@company.com

**Note:** bob@company.com is NOT deleted even though they left O11y, because they're a configured admin!

## Protection Mechanisms

### Admin Protection

Admins are protected by the configured list in `config/te_admins.json`:
- ✅ Always created if missing
- ✅ Never deleted by sync
- ✅ Remain in TE even if not in O11y
- ⚠️ Only removed by editing the config file

### Case-Insensitive Email Matching

All email comparisons are case-insensitive:
- `Alice@Company.com` = `alice@company.com`

This prevents duplicate users due to case differences.

### Active Users Only

Only active users from O11y are synchronized:
- Inactive/disabled O11y users are ignored
- They won't be created in TE
- If they exist in TE, they'll be removed

## Sync Output

The service provides detailed output during sync:

```
Current State:
  O11y users: 20
  TE users: 15
  Configured TE admins: 2

Sync Analysis:
  Users in both systems: 13
  Admins to create in TE: 1
  O11y users to add to TE: 7
  TE users to delete (not in O11y, not admins): 2

Step 1: Ensuring all configured admins exist in ThousandEyes...
  Created 1 admin user(s)

Step 2: Adding O11y users to ThousandEyes as read-only...
  Created 7 read-only user(s)

Step 3: Removing ThousandEyes users not in O11y (preserving admins)...
  Found 2 user(s) to delete:
    - Old User (old.user@company.com)
    - Former Employee (former@company.com)
  [WRITE_TE] Deleting user: Old User (old.user@company.com)
  [WRITE_TE] Deleting user: Former Employee (former@company.com)
  Deleted 2 user(s)

Summary: 1 admins created, 7 users created, 2 users deleted
```

## Safety Features

1. **Prevents overlapping syncs** - Only one sync can run at a time
2. **Graceful error handling** - API failures don't crash the service
3. **Admin preservation** - Admins are never accidentally deleted
4. **Detailed logging** - Every action is logged for audit purposes
5. **Dry-run capability** - Currently `write_TE_*` functions just log (until implemented)

## Configuration

To modify admin protection list:

1. Edit `config/te_admins.json`
2. Add/remove admin users
3. Next sync will apply the changes

No restart required - admins are loaded fresh on every sync.
