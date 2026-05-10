#!/usr/bin/env python
"""
Smart Hire AI - Startup Script

Starts both the FastAPI backend and Gradio UI interfaces.
Run this script to start the entire application.

Usage:
    python start.py
"""

import subprocess
import time
import sys
import os
from pathlib import Path

def main():
    """Start the application."""
    print("=" * 70)
    print("🚀 Smart Hire AI - Starting Application")
    print("=" * 70)
    
    # Check if required files exist
    required_files = ['main.py', 'ui/user_interface.py', 'ui/recruiter_interface.py']
    for file in required_files:
        if not Path(file).exists():
            print(f"✗ Error: {file} not found")
            sys.exit(1)
    
    print("\n📋 Starting services...\n")
    
    # Start FastAPI backend
    print("1️⃣  Starting FastAPI backend on http://localhost:8000")
    api_process = subprocess.Popen(
        [sys.executable, 'main.py'],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True
    )
    
    # Wait for API to start
    time.sleep(3)
    
    # Start User UI
    print("2️⃣  Starting User Portal on http://localhost:7860")
    user_ui_process = subprocess.Popen(
        [sys.executable, '-m', 'gradio', 'ui/user_interface.py::create_ui', '--server-name', '0.0.0.0', '--server-port', '7860'],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True
    )
    
    # Start Recruiter UI
    print("3️⃣  Starting Recruiter Portal on http://localhost:7861")
    recruiter_ui_process = subprocess.Popen(
        [sys.executable, '-m', 'gradio', 'ui/recruiter_interface.py::create_ui', '--server-name', '0.0.0.0', '--server-port', '7861'],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True
    )
    
    print("\n" + "=" * 70)
    print("✓ All services started!")
    print("=" * 70)
    print("\n📱 Access the application:")
    print("  • User Portal:     http://localhost:7860")
    print("  • Recruiter Portal: http://localhost:7861")
    print("  • API Docs:        http://localhost:8000/docs")
    print("\n💡 Press Ctrl+C to stop all services\n")
    
    try:
        # Keep processes running
        while True:
            time.sleep(1)
            
            # Check if any process has died
            if api_process.poll() is not None:
                print("✗ API process died")
                break
            if user_ui_process.poll() is not None:
                print("✗ User UI process died")
                break
            if recruiter_ui_process.poll() is not None:
                print("✗ Recruiter UI process died")
                break
    
    except KeyboardInterrupt:
        print("\n\n🛑 Shutting down...")
        api_process.terminate()
        user_ui_process.terminate()
        recruiter_ui_process.terminate()
        
        # Wait for processes to terminate
        try:
            api_process.wait(timeout=5)
            user_ui_process.wait(timeout=5)
            recruiter_ui_process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            api_process.kill()
            user_ui_process.kill()
            recruiter_ui_process.kill()
        
        print("✓ All services stopped")
        sys.exit(0)

if __name__ == '__main__':
    main()
