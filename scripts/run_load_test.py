#!/usr/bin/env python3
"""
Helper script to run Locust load tests against the FastAPI application.
"""

import subprocess
import sys
import time
import requests
import os
from pathlib import Path

def check_server_running():
    """Check if the FastAPI server is running"""
    try:
        response = requests.get("http://localhost:8000/", timeout=5)
        return response.status_code == 200
    except requests.exceptions.RequestException:
        return False

def get_project_root():
    """Get the project root directory"""
    # This script is in scripts/, so go up one level
    return Path(__file__).parent.parent

def main():
    print("🚀 FastAPI Thread-Safe Async Load Testing")
    print("=" * 50)
    
    # Get project root and set up paths
    project_root = get_project_root()
    locustfile_path = project_root / "locustfile.py"
    
    # Check if locustfile exists
    if not locustfile_path.exists():
        print(f"❌ Locust file not found at {locustfile_path}")
        print("Please ensure locustfile.py exists in the project root")
        sys.exit(1)
    
    # Check if server is running
    print("Checking if FastAPI server is running...")
    if not check_server_running():
        print("❌ FastAPI server is not running on http://localhost:8000")
        print("Please start the server first with:")
        print("  cd src && python app.py")
        print("  or")
        print("  uvicorn src.app:app --host 0.0.0.0 --port 8000 --workers 4")
        sys.exit(1)
    
    print("✅ FastAPI server is running")
    print()
    
    # Load test scenarios
    scenarios = [
        {
            "name": "Light Load Test",
            "users": 5,
            "spawn_rate": 1,
            "run_time": "30s"
        },
        {
            "name": "Medium Load Test", 
            "users": 10,
            "spawn_rate": 2,
            "run_time": "60s"
        },
        {
            "name": "Heavy Load Test",
            "users": 20,
            "spawn_rate": 5,
            "run_time": "120s"
        }
    ]
    
    print("Available load test scenarios:")
    for i, scenario in enumerate(scenarios, 1):
        print(f"{i}. {scenario['name']}: {scenario['users']} users, {scenario['spawn_rate']} users/sec, {scenario['run_time']}")
    
    print()
    choice = input("Select scenario (1-3) or press Enter for Light Load Test: ").strip()
    
    if choice == "2":
        scenario = scenarios[1]
    elif choice == "3":
        scenario = scenarios[2]
    else:
        scenario = scenarios[0]
    
    print(f"\n🎯 Running {scenario['name']}...")
    print(f"Users: {scenario['users']}, Spawn Rate: {scenario['spawn_rate']}/sec, Duration: {scenario['run_time']}")
    print()
    
    # Build Locust command
    cmd = [
        "locust",
        "--host=http://localhost:8000",
        f"--users={scenario['users']}",
        f"--spawn-rate={scenario['spawn_rate']}",
        f"--run-time={scenario['run_time']}",
        "--headless",  # Run without web UI
        "--only-summary",  # Show only summary at the end
        f"--locustfile={locustfile_path}"
    ]
    
    try:
        print("Starting load test...")
        print("=" * 50)
        
        # Run the load test from project root
        result = subprocess.run(cmd, capture_output=True, text=True, cwd=project_root)
        
        print("Load test completed!")
        print("=" * 50)
        
        if result.stdout:
            print("📊 Results:")
            print(result.stdout)
        
        if result.stderr:
            print("⚠️  Warnings/Errors:")
            print(result.stderr)
            
    except KeyboardInterrupt:
        print("\n⏹️  Load test interrupted by user")
    except FileNotFoundError:
        print("❌ Locust not found. Please install it with: pip install locust")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Error running load test: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main() 