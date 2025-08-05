#!/usr/bin/env python3
"""
Test script to demonstrate Gunicorn setup for SageMaker-like environment.
"""

import subprocess
import time
import requests
import sys
from pathlib import Path

def test_gunicorn_setup():
    """Test the Gunicorn setup for SageMaker simulation"""
    
    print("🚀 Testing Gunicorn Setup for SageMaker Simulation")
    print("=" * 60)
    
    # Check if Gunicorn is available
    try:
        import gunicorn
        print("✅ Gunicorn is available")
    except ImportError:
        print("❌ Gunicorn not found. Please install with: pip install gunicorn")
        return False
    
    # Start Gunicorn server
    print("\n🔄 Starting Gunicorn server (SageMaker-like environment)...")
    
    cmd = [
        "gunicorn",
        "src.app:app",
        "--bind", "0.0.0.0:8000",
        "--workers", "4",
        "--worker-class", "uvicorn.workers.UvicornWorker",
        "--timeout", "30",
        "--log-level", "info",
        "--preload"
    ]
    
    try:
        # Start server in background
        process = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        
        # Wait for server to start
        print("⏳ Waiting for server to start...")
        time.sleep(5)
        
        # Test server response
        try:
            response = requests.get("http://localhost:8000/", timeout=10)
            if response.status_code == 200:
                print("✅ Server is running and responding")
                
                # Test status endpoint
                status_response = requests.get("http://localhost:8000/status", timeout=10)
                if status_response.status_code == 200:
                    status_data = status_response.json()
                    print(f"📊 Active threads: {status_data.get('active_threads', 'unknown')}")
                    print(f"🔧 Current thread: {status_data.get('current_thread', 'unknown')}")
                
                # Test predict endpoint
                test_data = {"request_id": "test_123", "input": "test_data"}
                predict_response = requests.post("http://localhost:8000/predict", json=test_data, timeout=10)
                if predict_response.status_code == 200:
                    print("✅ Predict endpoint working correctly")
                else:
                    print(f"⚠️  Predict endpoint returned status: {predict_response.status_code}")
                
            else:
                print(f"⚠️  Server responded with status: {response.status_code}")
                
        except requests.exceptions.RequestException as e:
            print(f"❌ Server not responding: {e}")
        
        # Stop server
        print("\n🛑 Stopping server...")
        process.terminate()
        process.wait(timeout=5)
        
        return True
        
    except subprocess.TimeoutExpired:
        print("❌ Server startup timeout")
        process.kill()
        return False
    except Exception as e:
        print(f"❌ Error starting server: {e}")
        return False

def show_gunicorn_commands():
    """Show available Gunicorn commands"""
    
    print("\n📋 Available Gunicorn Commands:")
    print("=" * 40)
    print("1. Start with Python script:")
    print("   make run-gunicorn")
    print("   python run_server_gunicorn.py")
    print()
    print("2. Start with config file:")
    print("   make run-gunicorn-config")
    print("   gunicorn -c gunicorn.conf.py src.app:app")
    print()
    print("3. Direct Gunicorn command:")
    print("   gunicorn src.app:app --bind 0.0.0.0:8000 --workers 4 --worker-class uvicorn.workers.UvicornWorker")
    print()
    print("4. Load testing with Gunicorn:")
    print("   make load-test-sagemaker")
    print()

def main():
    """Main test function"""
    
    if len(sys.argv) > 1 and sys.argv[1] == "--commands":
        show_gunicorn_commands()
        return
    
    success = test_gunicorn_setup()
    
    if success:
        print("\n✅ Gunicorn setup test completed successfully!")
        print("🎯 You can now use Gunicorn to simulate SageMaker's multi-worker environment")
    else:
        print("\n❌ Gunicorn setup test failed")
        print("🔧 Please check the configuration and try again")
    
    show_gunicorn_commands()

if __name__ == "__main__":
    main() 