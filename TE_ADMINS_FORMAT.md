# ThousandEyes Admins Configuration Format

## Overview

The `config/te_admins.json` file stores the list of ThousandEyes admin users who should always be maintained in ThousandEyes, independent of their presence in Splunk O11y. The file now includes role information to ensure proper permissions can be restored if users need to be recreated.

## File Structure

```json
{
  "description": "Human-readable description of the configuration purpose",
  "lastUpdated": "2026-02-13T14:23:26Z",
  "accountGroupId": "2114135",
  "admins": [
    {
      "name": "User Name",
      "email": "user@example.com",
      "userId": "1234567",
      "roles": [
        {
          "roleName": "Account Admin",
          "roleId": "5672652",
          "hasManagementPermissions": false,
          "isBuiltin": true
        }
      ]
    }
  ]
}
```

## Field Descriptions

### Root Level Fields

- **`description`** (string): Human-readable description of the configuration file's purpose
- **`lastUpdated`** (string, ISO 8601): Timestamp when the configuration was last updated with role information
- **`accountGroupId`** (string): The ThousandEyes Account Group ID this configuration applies to
- **`admins`** (array): List of admin user objects

### Admin Object Fields

- **`name`** (string, required): Display name of the user
- **`email`** (string, required): Email address of the user (unique identifier)
- **`userId`** (string, optional): ThousandEyes user ID (uid)
- **`roles`** (array, optional): List of role assignments for this user

### Role Object Fields

- **`roleName`** (string): Name of the role (e.g., "Account Admin", "Organization Admin")
- **`roleId`** (string): ThousandEyes role identifier
- **`hasManagementPermissions`** (boolean): Whether the role grants management capabilities
- **`isBuiltin`** (boolean): Whether this is a built-in ThousandEyes role (vs. custom)

## Available Roles

Based on your ThousandEyes instance:

1. **Organization Admin** (ID: 5672653)
   - Management Permissions: Yes
   - Built-in: Yes
   - Highest level of access

2. **Account Admin** (ID: 5672652)
   - Management Permissions: No
   - Built-in: Yes

3. **Regular User** (ID: 5672651)
   - Management Permissions: No
   - Built-in: Yes

4. **Demo User** (ID: 5673164)
   - Management Permissions: No
   - Built-in: No (custom role)

## Updating the Configuration

### Automatic Update (Recommended)

To automatically fetch current role information from ThousandEyes and update the configuration file:

```bash
./update_te_admins_with_roles.sh
```

Or directly:

```bash
python3 update_te_admins_with_roles.py
```

This will:
1. Load the current admin list
2. Fetch current role assignments from ThousandEyes
3. Update the configuration file with role information
4. Add userId for each admin
5. Update the lastUpdated timestamp

### Manual Update

You can manually edit `config/te_admins.json` to:
- Add new admin users
- Remove admin users
- Modify role assignments
- Update user information

**Important**: Ensure the JSON syntax is valid after manual edits.

## Usage in Sync Service

The sync service uses this configuration to:

1. **Preserve Admin Users**: Ensures admins are never removed from ThousandEyes
2. **Restore Roles**: When recreating users, applies the correct roles
3. **Maintain Permissions**: Preserves management permissions and access levels

### Example: Creating User with Roles

When the sync service creates a user from this configuration, it will:
- Use the `email` and `name` fields
- Apply all roles listed in the `roles` array
- Restore the exact same permissions the user had before

## Backward Compatibility

The configuration format is backward compatible. If a user object doesn't have:
- `userId`: The service will look up the user by email
- `roles`: The user will be created/maintained without role assignments

## Best Practices

1. **Regular Updates**: Run `update_te_admins_with_roles.sh` after making role changes in ThousandEyes
2. **Version Control**: Commit the configuration file to track changes over time
3. **Backup**: Keep backups before making manual edits
4. **Review**: Periodically review the admin list to ensure it's current
5. **Documentation**: Document any manual role changes in your team's records

## Example Configuration

```json
{
  "description": "ThousandEyes Admin Users Configuration - These users will always be created or kept in ThousandEyes independent of their presence in O11y. Role information is preserved to restore proper permissions.",
  "lastUpdated": "2026-02-13T14:23:26Z",
  "accountGroupId": "2114135",
  "admins": [
    {
      "name": "Pieter Hagen",
      "email": "pihagen@cisco.com",
      "userId": "3651991",
      "roles": [
        {
          "roleName": "Account Admin",
          "roleId": "5672652",
          "hasManagementPermissions": false,
          "isBuiltin": true
        },
        {
          "roleName": "Organization Admin",
          "roleId": "5672653",
          "hasManagementPermissions": true,
          "isBuiltin": true
        }
      ]
    }
  ]
}
```

## Troubleshooting

### Issue: Roles not updating

**Solution**: Run `./update_te_admins_with_roles.sh` to fetch current roles from ThousandEyes

### Issue: User has wrong roles

**Solution**:
1. Manually correct roles in ThousandEyes web interface
2. Run `./update_te_admins_with_roles.sh` to update the configuration

### Issue: Configuration file syntax error

**Solution**: Validate JSON syntax using `python3 -m json.tool config/te_admins.json`

### Issue: Missing users

**Solution**: Ensure users exist in ThousandEyes before running the update script
