# Local Testing Guide

This guide will help you test the TE-O11y-synch service locally.

## Prerequisites

- Python 3.11 or higher
- Splunk Observability API token (required for testing)
- ThousandEyes API token (optional - write operations currently just log)

## Quick Start

### 1. Get Your API Tokens

**Splunk Observability Token:**
- Log into your Splunk Observability Cloud instance
- Go to Settings → Access Tokens
- Create a new token with `read` permissions for organization members
- Copy the token value

**ThousandEyes Token (optional for now):**
- Log into ThousandEyes
- Go to Account Settings → Users and Security → OAuth
- Create a new token
- Copy the token value

### 2. Configure Environment

```bash
# Copy the example environment file
cp .env.example .env

# Edit .env and add your tokens
nano .env  # or use your preferred editor
```

Update these values in `.env`:
```bash
O11Y_API_TOKEN=your_actual_splunk_o11y_token_here
TE_API_TOKEN=not_needed_for_testing  # Optional for now
```

### 3. Configure Admin Users

Edit `config/te_admins.json` to add the admin users you want to always keep in ThousandEyes:

```json
{
  "description": "ThousandEyes Admin Users Configuration",
  "admins": [
    {
      "name": "John Doe",
      "email": "john.doe@yourcompany.com"
    },
    {
      "name": "Jane Smith",
      "email": "jane.smith@yourcompany.com"
    }
  ]
}
```

### 4. Run a Test Sync (Recommended)

Run a single sync operation to test:

```bash
./test_sync_once.sh
```

This will:
- Create a virtual environment
- Install dependencies
- Run ONE sync operation
- Exit

**What you'll see:**
- The admins configured in `te_admins.json`
- Users fetched from Splunk O11y
- `[WRITE_TE]` log lines showing what would be created/deleted in ThousandEyes

### 5. Run the Full Service

To run the service continuously on a schedule:

```bash
./run_local.sh
```

This will:
- Create a virtual environment
- Install dependencies
- Run an initial sync immediately
- Continue running and sync every X minutes (default: 60)
- Press Ctrl+C to stop

## Configuration Options

You can adjust these in `.env`:

```bash
# How often to sync (in minutes)
SYNC_INTERVAL_MINUTES=60

# Maximum time for a sync before timeout
SYNC_TIMEOUT_MINUTES=30

# Custom config file paths (optional)
TE_ADMINS_FILE=config/te_admins.json

# API URLs (usually don't need to change)
O11Y_API_URL=https://api.signalfx.com/v2
TE_API_URL=https://api.thousandeyes.com/v7
```

## Expected Output

### Successful Sync Example:

```
============================================================
Starting sync at 2026-02-10 14:30:00
============================================================

Loaded 2 ThousandEyes admin(s)
  - John Doe (john.doe@yourcompany.com)
  - Jane Smith (jane.smith@yourcompany.com)
Fetching users from Splunk O11y...
  Calling: https://api.signalfx.com/v2/organization/member
  Successfully fetched 15 active user(s) from Splunk O11y

Sync Summary:
  O11y users: 15
  TE users: 0
  Configured TE admins: 2

Step 1: Ensuring all configured admins exist in ThousandEyes...
  [WRITE_TE] Creating user: John Doe (john.doe@yourcompany.com) - Role: Admin
  [WRITE_TE] Creating user: Jane Smith (jane.smith@yourcompany.com) - Role: Admin
  Created 2 admin user(s)

Step 2: Adding O11y users to ThousandEyes as read-only...
  [WRITE_TE] Creating user: User One (user1@yourcompany.com) - Role: Read-only
  [WRITE_TE] Creating user: User Two (user2@yourcompany.com) - Role: Read-only
  ...
  Created 13 read-only user(s)

Step 3: Removing ThousandEyes users not in O11y (preserving admins)...
  No users to delete

============================================================
Sync completed in 1.23 seconds
Summary: 2 admins created, 13 users created, 0 users deleted
============================================================
```

## Troubleshooting

### "O11Y_API_TOKEN not set"
- Make sure you created the `.env` file
- Verify the token is set: `cat .env | grep O11Y_API_TOKEN`

### "ERROR: Authentication failed"
- Check that your O11y token is valid
- Verify the token has correct permissions

### "ERROR: Access forbidden"
- Your token may not have permission to read organization members
- Create a new token with appropriate permissions

### "No active users found"
- This could be normal if your org has no active users
- Check that you're using the correct Splunk O11y instance

### Python version issues
```bash
# Check your Python version
python3 --version

# Should be 3.11 or higher
```

## Manual Testing Commands

### Just install dependencies:
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### Run directly with Python:
```bash
source venv/bin/activate
export $(grep -v '^#' .env | xargs)
python src/main.py
```

### Test O11y API connection only:
```bash
source venv/bin/activate
export $(grep -v '^#' .env | xargs)
python3 -c "
from src.config import Config
from src.sync_service import SyncService
config = Config()
service = SyncService(config)
users = service.get_o11y_users()
print(f'Found {len(users)} users')
"
```

## Next Steps

Once you've verified the service works locally:

1. **Add actual ThousandEyes API calls** in the `write_TE_*` functions
2. **Build Docker image**: `docker build -t te-o11y-synch:latest .`
3. **Deploy to Kubernetes** (deployment manifests coming soon)

## Need Help?

Check the main [README.md](README.md) for more information about the service architecture and configuration options.
