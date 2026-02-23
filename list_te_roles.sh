#!/bin/bash
# Convenience script to list ThousandEyes roles

# Activate virtual environment if it exists
if [ -d "venv" ]; then
    source venv/bin/activate
fi

# Run the list roles script
python3 list_te_roles.py
