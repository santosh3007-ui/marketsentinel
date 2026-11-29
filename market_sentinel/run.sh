#!/usr/bin/env bash
# Quick launcher for MarketSentinel
set -e

SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
PROJECT_ROOT="$( dirname "$SCRIPT_DIR" )"
VENV_PYTHON="$PROJECT_ROOT/venv/bin/python3"

if [ ! -f "$VENV_PYTHON" ]; then
    echo "Virtual environment not found at $VENV_PYTHON. Using system python3..."
    VENV_PYTHON="python3"
fi

cd "$SCRIPT_DIR"
exec "$VENV_PYTHON" main.py "$@"
