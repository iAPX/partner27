#!/bin/bash

# Create venv if it doesn't exist
if [ ! -d ".venv" ]; then
    python3 -m venv .venv
    .venv/bin/pip install -q -r ./requirements.txt 2>/dev/null
fi

# Run the engine through the venv Python
source .venv/bin/activate
python3 driver.py
