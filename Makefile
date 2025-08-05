.PHONY: help install run test load-test clean

help: ## Show this help message
	@echo "Available commands:"
	@echo ""
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'

install: ## Install dependencies
	pip install -r requirements.txt

run: ## Start the FastAPI server with Uvicorn
	python run_server.py

run-gunicorn: ## Start the FastAPI server with Gunicorn (SageMaker-like)
	python run_server_gunicorn.py

run-gunicorn-config: ## Start with Gunicorn config file
	gunicorn -c gunicorn.conf.py src.app:app

dev: ## Start development server with reload
	uvicorn src.app:app --host 0.0.0.0 --port 8000 --reload

test: ## Run basic tests
	python scripts/test_concurrent.py

load-test: ## Run load tests (requires server to be running)
	python scripts/run_load_test.py

load-test-light: ## Run light load test
	locust --host=http://localhost:8000 --users=5 --spawn-rate=1 --run-time=30s --headless --only-summary --locustfile=locustfile.py

load-test-medium: ## Run medium load test
	locust --host=http://localhost:8000 --users=10 --spawn-rate=2 --run-time=60s --headless --only-summary --locustfile=locustfile.py

load-test-heavy: ## Run heavy load test
	locust --host=http://localhost:8000 --users=20 --spawn-rate=5 --run-time=120s --headless --only-summary --locustfile=locustfile.py

load-test-sagemaker: ## Run load test specifically for SageMaker simulation
	locust --host=http://localhost:8000 --users=50 --spawn-rate=10 --run-time=300s --headless --only-summary --locustfile=locustfile.py

clean: ## Clean up Python cache files
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
	find . -type f -name "*.pyo" -delete

check: ## Check if server is running
	@curl -s http://localhost:8000/ > /dev/null && echo "✅ Server is running" || echo "❌ Server is not running"

status: ## Show server status and worker information
	@echo "🔍 Server Status:"
	@curl -s http://localhost:8000/status 2>/dev/null | python -m json.tool || echo "❌ Server not responding"
	@echo ""
	@echo "📊 Process Information:"
	@ps aux | grep -E "(gunicorn|uvicorn)" | grep -v grep || echo "No server processes found" 