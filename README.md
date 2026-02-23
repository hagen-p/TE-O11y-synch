# TE-O11y-synch

A Python service for synchronizing users between ThousandEyes and Splunk Observability.

## Overview

This service runs in Kubernetes and automatically synchronizes users between a ThousandEyes instance and a Splunk Observability suite organization. It maintains a list of ThousandEyes admins in a local configuration file and adds/removes all other users in the Splunk O11y org as read-only users in ThousandEyes.

**How it works:**
- Fetches users from Splunk O11y
- Fetches current users from ThousandEyes
- Creates/updates users in ThousandEyes to match O11y
- Removes TE users not in O11y (except protected admins)

For detailed sync logic documentation, see [SYNC_LOGIC.md](SYNC_LOGIC.md).

## Features

- Automated user synchronization between ThousandEyes and Splunk Observability
- Configurable admin user list
- Read-only user provisioning in ThousandEyes
- Kubernetes-ready deployment
- Scheduled sync operations

## Quick Start

### Viewing Current Users

Before testing the sync utility, you can view the current user list in ThousandEyes:

1. Copy `.env.example` to `.env` and add your ThousandEyes API token
2. List current TE users with their roles:
   ```bash
   ./list_te_users.sh
   ```

### Testing Locally

1. Copy `.env.example` to `.env` and add your Splunk O11y API token
2. Edit `config/te_admins.json` with your admin users
3. Run a test sync:
   ```bash
   ./test_sync_once.sh
   ```

For detailed testing instructions, see [TESTING.md](TESTING.md).

### Running Continuously

```bash
./run_local.sh
```

This will run the service on a schedule (default: every 60 minutes).

## Configuration

### Admin Users

Edit `config/te_admins.json` to define ThousandEyes admin users. These users will always be created or kept in ThousandEyes, independent of their presence in Splunk O11y:

```json
{
  "admins": [
    {
      "name": "Admin User 1",
      "email": "admin1@example.com"
    }
  ]
}
```

### Service Configuration

The service can be configured via:
1. `config/config.yaml` - Default configuration values
2. Environment variables - Override configuration (recommended for Kubernetes)

Key configuration options:
- `SYNC_INTERVAL_MINUTES` - How often to run sync (default: 60)
- `SYNC_TIMEOUT_MINUTES` - Max time for sync operation (default: 30)
- `TE_API_TOKEN` - ThousandEyes API token (required)
- `TE_API_URL` - ThousandEyes API URL (default: https://api.thousandeyes.com/v7)
- `TE_ACCOUNT_GROUP_ID` - ThousandEyes Account Group ID (required)
- `O11Y_API_TOKEN` - Splunk O11y API token (required)
- `O11Y_API_URL` - Splunk O11y API URL (default: https://api.signalfx.com/v2)

See `.env.example` for all available environment variables.

**Note:** To find your ThousandEyes Account Group ID, run:
```bash
python3 list_account_groups.py
```

## Local Development

### Prerequisites
- Python 3.11+
- Docker (for containerized deployment)

### Setup

1. Clone the repository
2. Copy `.env.example` to `.env` and fill in your API tokens
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

### Running Locally

```bash
python src/main.py
```

## Docker Build and Run

### Build the Docker image

```bash
docker build -t te-o11y-synch:latest .
```

### Run the container

```bash
docker run -d \
  --name te-o11y-synch \
  -e TE_API_TOKEN=your_token \
  -e O11Y_API_TOKEN=your_token \
  -e SYNC_INTERVAL_MINUTES=60 \
  te-o11y-synch:latest
```

### View logs

```bash
docker logs -f te-o11y-synch
```

## Kubernetes Deployment

Designed to run as a containerized service in Kubernetes. The service:
- Runs on a configurable schedule
- Gracefully handles shutdown signals
- Prevents overlapping sync operations
- Includes health checks

Example Kubernetes deployment files coming soon.

## Requirements

See `requirements.txt` for Python dependencies.
