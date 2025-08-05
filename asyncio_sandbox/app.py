from fastapi import FastAPI, HTTPException
import threading
import logging
import time
from typing import Dict, Any
import uvicorn

# Import utilities from the local modules
from .asyncio_utils import async_runner
from .handlers import make_remote_calls

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def predict(data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Sync version of predict function for backward compatibility.
    This should not be used in FastAPI async endpoints.
    """
    logger.info(f"Processing request {data.get('request_id', 'unknown')} in thread {threading.current_thread().name}")
    
    try:
        # Use the thread-safe async runner
        result = async_runner.run_async(make_remote_calls(data))
        logger.info(f"Request {data.get('request_id', 'unknown')} completed successfully")
        return result
    except Exception as e:
        logger.error(f"Error processing request {data.get('request_id', 'unknown')}: {e}")
        raise HTTPException(status_code=500, detail=f"Prediction failed: {str(e)}")

# FastAPI application
app = FastAPI(
    title="Thread-Safe Async Predict API",
    description="Demonstrates thread-safe event loop management for concurrent requests",
    version="1.0.0"
)

@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "message": "Thread-Safe Async Predict API",
        "status": "healthy",
        "thread": threading.current_thread().name
    }

@app.post("/predict")
async def predict_endpoint(request: Dict[str, Any]):
    """
    Predict endpoint that demonstrates thread-safe async handling.
    
    Example request:
    {
        "request_id": "req_123",
        "input": "test_data",
        "parameters": {"param1": "value1"}
    }
    """
    # Add request ID if not provided
    if "request_id" not in request:
        request["request_id"] = f"req_{int(time.time() * 1000)}"
    
    # Call the async predict function directly
    result = await predict(request)
    return result

@app.get("/status")
async def status():
    """Get current thread and event loop status"""
    return {
        "current_thread": threading.current_thread().name,
        "active_threads": threading.active_count(),
        "thread_names": [t.name for t in threading.enumerate()]
    }

if __name__ == "__main__":
    # Run with multiple workers to simulate concurrent requests
    uvicorn.run(
        "app:app",
        host="0.0.0.0",
        port=8000,
        workers=4,  # Multiple workers to demonstrate thread safety
        log_level="info"
    ) 