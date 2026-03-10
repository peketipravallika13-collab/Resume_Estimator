#!/usr/bin/env python3
"""
start_backend.py
Quick helper to install dependencies and start the FastAPI server.
Run: python start_backend.py
"""
import subprocess
import sys
import os

backend_dir = os.path.dirname(os.path.abspath(__file__))

print("📦 Installing Python dependencies...")
subprocess.check_call([sys.executable, "-m", "pip", "install", "-r",
                        os.path.join(backend_dir, "requirements.txt")])

print("\n🚀 Starting FastAPI server on http://localhost:8000 ...")
os.chdir(backend_dir)
subprocess.check_call([sys.executable, "-m", "uvicorn", "main:app",
                        "--reload", "--host", "0.0.0.0", "--port", "8000"])
