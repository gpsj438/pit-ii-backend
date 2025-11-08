#!/bin/bash
# acho que isso não funciona pq o fastapi não deve passar as env pro processor filho
source .env
set -a
fastapi dev --host 0.0.0.0 --port 1234 main.py
set +a
