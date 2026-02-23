# ThousandEyes Account Group Configuration

## Overview

The TE-O11y-synch service now uses a configured ThousandEyes Account Group ID for all API operations. This ensures consistent context across all ThousandEyes API calls and proper role assignment.

## Configuration

### Environment Variable

Add the following to your `.env` file:

```bash
TE_ACCOUNT_GROUP_ID=2114135
```

### Finding Your Account Group ID

To find available account groups and their IDs:

```bash
python3 list_account_groups.py
```

This will display all account groups with their:
- Account Group Name
- Account Group ID (aid)
- Type (Organization or Account)
- Whether it's the default/current group

## What Changed

### 1. New Environment Variable
- **`TE_ACCOUNT_GROUP_ID`** - Required for ThousandEyes API operations
- Added to `.env` file
- Added to `.env.example` template
- Documented in README.md

### 2. Updated Config Class
- Added `te_account_group_id` property in `src/config.py`
- Reads from `TE_ACCOUNT_GROUP_ID` environment variable
- Falls back to config file if not set in environment

### 3. Updated User Fetching
- `get_te_users()` now uses account group context
- `_fetch_user_details()` passes account group ID to API
- Ensures role information is returned in correct context

### 4. Updated User Creation
- `create_te_user.py` uses configured account group
- No longer needs to dynamically fetch account groups
- Validates account group ID is configured before creating users

## Benefits

1. **Consistency**: All API calls use the same account group context
2. **Performance**: No need to fetch account groups dynamically
3. **Reliability**: Explicit configuration prevents context issues
4. **Clarity**: Clear which account group is being used for operations

## Impact on Existing Scripts

All scripts now automatically use the configured account group:

- ✅ `list_te_users.sh` - Uses account group context when fetching users
- ✅ `create_te_user.py` - Uses account group for user creation
- ✅ `sync_service.py` - Uses account group for all operations

## Available Account Groups

Based on your current ThousandEyes instance:

1. **Cisco Validated Framework** (ID: 1299766)
2. **Splunk Observability Demo** (ID: 2114135) ← Currently configured

The service is currently configured to use "Splunk Observability Demo" as it's the default account group.

## Troubleshooting

If you see errors about account groups:

1. Verify `TE_ACCOUNT_GROUP_ID` is set in `.env`
2. Run `python3 list_account_groups.py` to see available groups
3. Ensure the account group ID matches an existing group
4. Check your API token has access to the specified account group
