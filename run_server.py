#!/usr/bin/env python3
"""
Startup script for the FastAPI application.
"""

import uvicorn
import sys
from pathlib import Path

def main():
    """Start the FastAPI server with proper configuration"""
    
    # Add src to Python path
    src_path = Path(__file__).parent / "src"
    if str(src_path) not in sys.path:
        sys.path.insert(0, str(src_path))
    
    # Run the server
    uvicorn.run(
        "app:app",
        host="0.0.0.0",
        port=8000,
        workers=4,  # Multiple workers to demonstrate thread safety
        log_level="info",
        reload=False  # Disable reload for production-like testing
    )

if __name__ == "__main__":
    main() 