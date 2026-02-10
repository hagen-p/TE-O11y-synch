#!/bin/bash

# TE-O11y-synch Local Test Runner
# This script sets up and runs the sync service locally for testing

set -e  # Exit on error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}================================${NC}"
echo -e "${BLUE}TE-O11y-synch Local Test Runner${NC}"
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
    echo -e "${YELLOW}Required: TE_API_TOKEN and O11Y_API_TOKEN${NC}\n"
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

# TE_API_TOKEN is optional for now since we're just logging
if [ -z "$TE_API_TOKEN" ]; then
    echo -e "${YELLOW}Warning: TE_API_TOKEN not set (OK for testing with logging only)${NC}"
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

# Check if config files exist
if [ ! -f "config/te_admins.json" ]; then
    echo -e "${RED}Error: config/te_admins.json not found${NC}"
    exit 1
fi

if [ ! -f "config/config.yaml" ]; then
    echo -e "${RED}Error: config/config.yaml not found${NC}"
    exit 1
fi

# Display configuration
echo -e "\n${BLUE}Current Configuration:${NC}"
echo -e "  Sync Interval: ${SYNC_INTERVAL_MINUTES:-60} minutes"
echo -e "  Sync Timeout: ${SYNC_TIMEOUT_MINUTES:-30} minutes"
echo -e "  TE Admins File: ${TE_ADMINS_FILE:-config/te_admins.json}"
echo -e "  O11y API URL: ${O11Y_API_URL:-https://api.signalfx.com/v2}"
echo -e "  TE API URL: ${TE_API_URL:-https://api.thousandeyes.com/v7}"

# Show admin users
echo -e "\n${BLUE}Configured TE Admins:${NC}"
python3 -c "
import json
with open('${TE_ADMINS_FILE:-config/te_admins.json}') as f:
    data = json.load(f)
    for admin in data.get('admins', []):
        print(f\"  - {admin['name']} ({admin['email']})\")
"

echo -e "\n${GREEN}Starting TE-O11y-synch service...${NC}"
echo -e "${YELLOW}Press Ctrl+C to stop${NC}\n"

# Run the application
python src/main.py
