#!/bin/bash
# Convenience script to list ThousandEyes users with roles

# Activate virtual environment if it exists
if [ -d "venv" ]; then
    source venv/bin/activate
fi

# Run the list users script
python3 list_te_users.py
