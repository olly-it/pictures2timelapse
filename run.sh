#!/bin/bash

# Virtual environment folder name
VENV_DIR="venv"

# Check if the virtual environment exists
if [ ! -d "$VENV_DIR" ]; then
    echo "Virtual environment not found!"
    echo "Running installation first..."
    ./install.sh
    if [ $? -ne 0 ]; then
        echo "Error during installation. Cannot start."
        exit 1
    fi
fi

# Activate virtual environment
source "$VENV_DIR/bin/activate"

# Execute Python script
python main.py

# Deactivation (optional, happens automatically when script closes)
deactivate
