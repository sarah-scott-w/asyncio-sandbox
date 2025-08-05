from .asyncio_utils import ThreadSafeAsyncRunner
import threading 
import time 
import logging
from typing import Dict, Any
import asyncio

logger = logging.getLogger(__name__)

# Global instance - shared across all requests
async_runner = ThreadSafeAsyncRunner()

async def simulate_api_call(service_name: str, input_data: str, delay: float) -> float:
    """
    Simulate an async API call with a delay.
    """
    logger.debug(f"Calling {service_name} with input: {input_data}")
    await asyncio.sleep(delay)  # Simulate network delay
    logger.debug(f"Completed {service_name} call")
    return delay

async def make_remote_calls(data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Simulate async remote API calls.
    In a real application, this would make HTTP requests, database calls, etc.
    """
    logger.info(f"Starting remote calls for data: {data}")
    
    # Simulate multiple async operations
    results = await asyncio.gather(
        simulate_api_call("service1", data.get("input", "default"), delay=0.5),
        simulate_api_call("service2", data.get("input", "default"), delay=0.3),
        simulate_api_call("service3", data.get("input", "default"), delay=0.7)
    )
    
    # Combine results
    response = {
        "request_id": data.get("request_id", "unknown"),
        "thread": threading.current_thread().name,
        "timestamp": time.time(),
        "results": {
            "service1": results[0],
            "service2": results[1], 
            "service3": results[2]
        },
        "total_time": sum(results)
    }
    
    logger.info(f"Completed remote calls for request {data.get('request_id', 'unknown')}")
    return response 