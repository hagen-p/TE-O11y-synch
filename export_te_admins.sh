#!/bin/bash
# Convenience script to export ThousandEyes admin users

# Activate virtual environment if it exists
if [ -d "venv" ]; then
    source venv/bin/activate
fi

# Run the export script with all arguments passed through
python3 export_te_admins.py "$@"
