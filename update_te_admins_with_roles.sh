#!/bin/bash
# Update TE admins configuration with current role information from ThousandEyes

# Activate virtual environment if it exists
if [ -d "venv" ]; then
    source venv/bin/activate
fi

# Run the update script
python3 update_te_admins_with_roles.py
