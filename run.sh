#!/bin/bash
# RoomiAI CHIS - Convenience wrapper: cd to backend and run Python runner.
# Single entry point: backend/run.py (install deps first: pip3 install -r requirements.txt)
cd "$(dirname "$0")/backend"
exec python3 run.py
