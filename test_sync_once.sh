#!/bin/bash

# TE-O11y-synch One-Time Sync Test
# This script runs a single sync operation and exits (useful for testing)

set -e  # Exit on error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}================================${NC}"
echo -e "${BLUE}TE-O11y-synch One-Time Sync Test${NC}"
echo -e "${BLUE}================================${NC}\n"

# Get script directory
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$SCRIPT_DIR"

# Check if .env file exists
if [ ! -f ".env" ]; then
    echo -e "${YELLOW}Warning: .env file not found${NC}"
    echo -e "Creating .env from .env.example...\n"
    cp .env.example .env
    echo -e "${YELLOW}Please edit .env and add your API tokens before running again${NC}"
    echo -e "${YELLOW}Required: O11Y_API_TOKEN (TE_API_TOKEN optional for testing)${NC}\n"
    exit 1
fi

# Load environment variables from .env
echo -e "${GREEN}Loading environment variables from .env...${NC}"
export $(grep -v '^#' .env | xargs)

# Check for required environment variables
if [ -z "$O11Y_API_TOKEN" ]; then
    echo -e "${RED}Error: O11Y_API_TOKEN not set in .env${NC}"
    exit 1
fi

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo -e "${GREEN}Creating virtual environment...${NC}"
    python3 -m venv venv
fi

# Activate virtual environment
echo -e "${GREEN}Activating virtual environment...${NC}"
source venv/bin/activate

# Install/upgrade dependencies
echo -e "${GREEN}Installing dependencies...${NC}"
pip install --upgrade pip -q
pip install -r requirements.txt -q

echo -e "\n${BLUE}Configuration:${NC}"
echo -e "  TE Admins File: ${TE_ADMINS_FILE:-config/te_admins.json}"
echo -e "  O11y API URL: ${O11Y_API_URL:-https://api.signalfx.com/v2}"

echo -e "\n${GREEN}Running single sync operation...${NC}\n"

# Create a simple test script that runs one sync and exits
python3 << 'PYTHON_SCRIPT'
import sys
sys.path.insert(0, 'src')

from config import Config
from sync_service import SyncService

# Create config and service
config = Config()
service = SyncService(config)

# Run one sync
try:
    service.sync_users()
    print("\nTest completed successfully!")
except Exception as e:
    print(f"\nTest failed with error: {e}")
    sys.exit(1)
PYTHON_SCRIPT

echo -e "\n${GREEN}Done!${NC}"
