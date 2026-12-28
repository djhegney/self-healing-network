#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"

if [ ! -d .venv ]; then
    echo "Setting up Python"
    python3 -m venv .venv
    .venv/bin/pip install -q -r requirements.txt
fi

if [ -z "$(docker ps -q -f name=clab-stadium)" ]; then
    echo "Starting the routers"
    clab deploy -t stadium.clab.yml --reconfigure
    echo "Giving them 30 seconds to find each other"
    sleep 30
fi

.venv/bin/python -m stadium.app > map.log 2>&1 &
trap 'kill $!' EXIT

echo "Map: http://localhost:5000  (Ctrl+C to stop)"
.venv/bin/python -m stadium.healer