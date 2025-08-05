from locust import HttpUser, task, between
import json
import time
import random

class FastAPIUser(HttpUser):
    """
    Locust user class for testing the thread-safe async FastAPI application.
    Tests both the predict endpoint and status endpoint under load.
    """
    
    # Wait between 1-3 seconds between requests
    wait_time = between(1, 3)
    
    def on_start(self):
        """Called when a user starts"""
        print(f"Starting user {getattr(self, 'user_id', 'unknown')}")
    
    @task(3)  # 75% of requests will be predict calls
    def test_predict_endpoint(self):
        """Test the predict endpoint with various payloads"""
        
        # Generate random test data
        test_data = {
            "request_id": f"load_test_{int(time.time() * 1000)}_{random.randint(1000, 9999)}",
            "input": f"test_data_{random.randint(1, 100)}",
            "parameters": {
                "param1": f"value_{random.randint(1, 50)}",
                "param2": random.choice(["option_a", "option_b", "option_c"]),
                "timestamp": time.time()
            }
        }
        
        # Make POST request to predict endpoint
        with self.client.post(
            "/predict",
            json=test_data,
            headers={"Content-Type": "application/json"},
            catch_response=True
        ) as response:
            if response.status_code == 200:
                try:
                    result = response.json()
                    # Validate response structure
                    if "request_id" in result and "results" in result:
                        response.success()
                        print(f"✅ Predict request successful: {result['request_id']}")
                    else:
                        response.failure("Invalid response structure")
                        print(f"❌ Invalid response structure: {result}")
                except json.JSONDecodeError:
                    response.failure("Invalid JSON response")
                    print(f"❌ Invalid JSON response: {response.text}")
            else:
                response.failure(f"HTTP {response.status_code}")
                print(f"❌ Predict request failed: HTTP {response.status_code}")
    
    @task(1)  # 25% of requests will be status calls
    def test_status_endpoint(self):
        """Test the status endpoint to monitor thread usage"""
        
        with self.client.get("/status", catch_response=True) as response:
            if response.status_code == 200:
                try:
                    result = response.json()
                    # Validate status response
                    if "current_thread" in result and "active_threads" in result:
                        response.success()
                        print(f"✅ Status check successful - Thread: {result['current_thread']}, Active: {result['active_threads']}")
                    else:
                        response.failure("Invalid status response structure")
                        print(f"❌ Invalid status response: {result}")
                except json.JSONDecodeError:
                    response.failure("Invalid JSON response")
                    print(f"❌ Invalid JSON status response: {response.text}")
            else:
                response.failure(f"HTTP {response.status_code}")
                print(f"❌ Status request failed: HTTP {response.status_code}")
    
    @task(1)  # 25% of requests will be health checks
    def test_health_endpoint(self):
        """Test the root health check endpoint"""
        
        with self.client.get("/", catch_response=True) as response:
            if response.status_code == 200:
                try:
                    result = response.json()
                    if "status" in result and result["status"] == "healthy":
                        response.success()
                        print(f"✅ Health check successful - Thread: {result.get('thread', 'unknown')}")
                    else:
                        response.failure("Health check failed")
                        print(f"❌ Health check failed: {result}")
                except json.JSONDecodeError:
                    response.failure("Invalid JSON response")
                    print(f"❌ Invalid JSON health response: {response.text}")
            else:
                response.failure(f"HTTP {response.status_code}")
                print(f"❌ Health check failed: HTTP {response.status_code}")

# Additional configuration for more realistic testing
class FastAPILoadTest(FastAPIUser):
    """
    Extended user class with more aggressive load testing scenarios.
    """
    
    wait_time = between(0.5, 2)  # Faster requests for stress testing
    
    @task(1)
    def test_concurrent_predict(self):
        """Test multiple predict requests in quick succession"""
        
        # Send multiple requests quickly to test thread safety
        for i in range(3):
            test_data = {
                "request_id": f"concurrent_{int(time.time() * 1000)}_{i}",
                "input": f"concurrent_test_{i}",
                "parameters": {"test_type": "concurrent", "iteration": i}
            }
            
            with self.client.post(
                "/predict",
                json=test_data,
                headers={"Content-Type": "application/json"},
                catch_response=True
            ) as response:
                if response.status_code == 200:
                    response.success()
                    print(f"✅ Concurrent request {i+1}/3 successful")
                else:
                    response.failure(f"Concurrent request {i+1}/3 failed: HTTP {response.status_code}") 