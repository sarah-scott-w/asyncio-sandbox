#!/usr/bin/env python3
"""
Test script to demonstrate concurrent requests and verify thread-safe behavior.
This simulates multiple concurrent requests to test the event loop management.
"""

import requests
import threading
import time
import concurrent.futures
from typing import List, Dict, Any

# API endpoint
BASE_URL = "http://localhost:8000"

def make_request(request_id: int) -> Dict[str, Any]:
    """
    Make a single request to the predict endpoint.
    """
    url = f"{BASE_URL}/predict"
    data = {
        "request_id": f"test_req_{request_id}",
        "input": f"test_data_{request_id}",
        "parameters": {
            "param1": f"value_{request_id}",
            "param2": "constant_value"
        }
    }
    
    print(f"Starting request {request_id}")
    start_time = time.time()
    
    try:
        response = requests.post(url, json=data, timeout=10)
        response.raise_for_status()
        result = response.json()
        
        end_time = time.time()
        duration = end_time - start_time
        
        print(f"✅ Request {request_id} completed in {duration:.2f}s")
        print(f"   Thread: {result.get('thread', 'unknown')}")
        print(f"   Total time: {result.get('total_time', 0):.2f}s")
        
        return result
        
    except Exception as e:
        print(f"❌ Request {request_id} failed: {e}")
        return {"error": str(e), "request_id": request_id}

def test_concurrent_requests(num_requests: int = 10, max_workers: int = 5):
    """
    Test concurrent requests to verify thread-safe behavior.
    """
    print(f"🚀 Testing {num_requests} concurrent requests with {max_workers} workers")
    print("=" * 60)
    
    start_time = time.time()
    
    # Use ThreadPoolExecutor to simulate concurrent requests
    with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as executor:
        # Submit all requests
        futures = [executor.submit(make_request, i) for i in range(num_requests)]
        
        # Collect results
        results = []
        for future in concurrent.futures.as_completed(futures):
            result = future.result()
            results.append(result)
    
    end_time = time.time()
    total_duration = end_time - start_time
    
    print("\n" + "=" * 60)
    print(f"📊 Test Results:")
    print(f"   Total requests: {num_requests}")
    print(f"   Successful requests: {len([r for r in results if 'error' not in r])}")
    print(f"   Failed requests: {len([r for r in results if 'error' in r])}")
    print(f"   Total duration: {total_duration:.2f}s")
    print(f"   Average per request: {total_duration/num_requests:.2f}s")
    
    # Analyze thread usage
    threads_used = set()
    for result in results:
        if 'error' not in result:
            threads_used.add(result.get('thread', 'unknown'))
    
    print(f"   Threads used: {len(threads_used)}")
    print(f"   Thread names: {list(threads_used)}")
    
    return results

def test_status_endpoint():
    """
    Test the status endpoint to see current thread information.
    """
    print("\n🔍 Testing status endpoint...")
    
    try:
        response = requests.get(f"{BASE_URL}/status")
        response.raise_for_status()
        status = response.json()
        
        print(f"Current thread: {status.get('current_thread')}")
        print(f"Active threads: {status.get('active_threads')}")
        print(f"Thread names: {status.get('thread_names', [])}")
        
    except Exception as e:
        print(f"❌ Status request failed: {e}")

def main():
    """
    Main test function.
    """
    print("🧪 Thread-Safe Async Predict API Test")
    print("=" * 60)
    
    # Check if server is running
    try:
        response = requests.get(f"{BASE_URL}/")
        response.raise_for_status()
        print("✅ Server is running")
    except Exception as e:
        print(f"❌ Server is not running: {e}")
        print("Please start the server with: python app.py")
        return
    
    # Test status endpoint
    test_status_endpoint()
    
    # Test concurrent requests
    print("\n" + "=" * 60)
    results = test_concurrent_requests(num_requests=15, max_workers=8)
    
    # Final status check
    print("\n" + "=" * 60)
    test_status_endpoint()
    
    print("\n✅ Test completed!")

if __name__ == "__main__":
    main() 