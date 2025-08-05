#!/usr/bin/env python3
"""
Startup script for the FastAPI application using Gunicorn.
This simulates the SageMaker environment with multiple worker processes.
"""

import subprocess
import sys
from pathlib import Path

def main():
    """Start the FastAPI server with Gunicorn for SageMaker-like testing"""
    
    # Add src to Python path
    src_path = Path(__file__).parent / "src"
    if str(src_path) not in sys.path:
        sys.path.insert(0, str(src_path))
    
    # Gunicorn configuration for SageMaker-like environment
    cmd = [
        "gunicorn",
        "src.app:app",
        "--bind", "0.0.0.0:8000",
        "--workers", "4",  # Multiple worker processes like SageMaker
        "--worker-class", "uvicorn.workers.UvicornWorker",  # Use Uvicorn worker class
        "--worker-connections", "1000",  # Connections per worker
        "--max-requests", "1000",  # Restart workers after this many requests
        "--max-requests-jitter", "100",  # Add randomness to restarts
        "--timeout", "30",  # Worker timeout
        "--keep-alive", "2",  # Keep-alive timeout
        "--log-level", "info",
        "--access-logfile", "-",  # Log to stdout
        "--error-logfile", "-",   # Log to stderr
        "--preload",  # Preload application code in master process
    ]
    
    print("🚀 Starting FastAPI server with Gunicorn (SageMaker-like environment)")
    print(f"📊 Workers: 4, Worker Class: uvicorn.workers.UvicornWorker")
    print(f"🔗 Bind: 0.0.0.0:8000")
    print("=" * 60)
    
    try:
        # Run Gunicorn
        subprocess.run(cmd)
    except KeyboardInterrupt:
        print("\n⏹️  Server stopped by user")
    except FileNotFoundError:
        print("❌ Gunicorn not found. Please install it with: pip install gunicorn")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Error starting server: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main() 