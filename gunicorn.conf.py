"""
Gunicorn configuration file for SageMaker-like environment testing.
"""

import multiprocessing
import os
import tempfile

# Server socket
bind = "0.0.0.0:8000"
backlog = 2048

# Worker processes
workers = 4  # Number of worker processes (like SageMaker)
worker_class = "uvicorn.workers.UvicornWorker"  # Use Uvicorn worker class
worker_connections = 1000  # Maximum number of simultaneous clients per worker
max_requests = 1000  # Restart workers after this many requests
max_requests_jitter = 100  # Add randomness to restarts

# Timeout settings
timeout = 30  # Workers silent for more than this many seconds are killed
keepalive = 2  # How long to wait for requests on a Keep-Alive connection

# Logging
loglevel = "info"
accesslog = "-"  # Log to stdout
errorlog = "-"   # Log to stderr
access_log_format = '%(h)s %(l)s %(u)s %(t)s "%(r)s" %(s)s %(b)s "%(f)s" "%(a)s" %(D)s'

# Process naming
proc_name = "sagemaker-simulator"

# Preload application code in master process
preload_app = True

# Worker process settings - Use temp directory instead of /dev/shm for cross-platform compatibility
worker_tmp_dir = tempfile.gettempdir()  # Use system temp directory
worker_exit_on_app_exit = True

# Security
limit_request_line = 4094
limit_request_fields = 100
limit_request_field_size = 8190

# Performance
worker_preload_app = True
worker_abort_on_app_exit = True

def when_ready(server):
    """Called just after the server is started."""
    server.log.info("🚀 Gunicorn server started (SageMaker-like environment)")
    server.log.info(f"📊 Workers: {workers}, Worker Class: {worker_class}")
    server.log.info(f"🔗 Bind: {bind}")

def on_starting(server):
    """Called just before the master process is initialized."""
    server.log.info("🔄 Starting Gunicorn master process...")

def on_reload(server):
    """Called to reload the server."""
    server.log.info("🔄 Reloading Gunicorn server...")

def worker_int(worker):
    """Called just after a worker has been initialized."""
    worker.log.info(f"👷 Worker {worker.pid} initialized")

def pre_fork(server, worker):
    """Called just before a worker has been forked."""
    server.log.info(f"🔄 Forking worker {worker.pid}")

def post_fork(server, worker):
    """Called just after a worker has been forked."""
    server.log.info(f"✅ Worker {worker.pid} forked successfully")

def post_worker_init(worker):
    """Called just after a worker has initialized the application."""
    worker.log.info(f"🚀 Worker {worker.pid} application initialized")

def worker_abort(worker):
    """Called when a worker has received a SIGABRT signal."""
    worker.log.info(f"⚠️  Worker {worker.pid} received SIGABRT")

def pre_exec(server):
    """Called just before the server is executed."""
    server.log.info("🔄 Executing server...") 