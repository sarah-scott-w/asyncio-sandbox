import asyncio
import threading
import logging
import weakref
from typing import Optional, Any

# Set up logging
logger = logging.getLogger(__name__)

class ThreadSafeAsyncRunner:
    """
    Thread-safe async runner for synchronous SageMaker predict handlers.
    Manages event loops per thread with proper cleanup to prevent memory leaks.
    """
    
    def __init__(self):
        self._local = threading.local()
        self._loop_refs = weakref.WeakSet()  # Track all created loops for cleanup
    
    def get_loop(self) -> asyncio.AbstractEventLoop:
        """Get or create event loop for current thread with proper lifecycle management"""
        # Check if we already have a valid loop for this thread
        if hasattr(self._local, 'loop') and not self._local.loop.is_closed():
            return self._local.loop
        
        # Create new event loop for this thread
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        
        # Store reference for cleanup
        self._loop_refs.add(loop)
        self._local.loop = loop
        
        logger.debug(f"Created event loop for thread {threading.current_thread().name}")
        return loop
    
    def run_async(self, coro) -> Any:
        """Run async coroutine with proper event loop handling and cleanup"""
        loop = self.get_loop()
        
        try:
            return loop.run_until_complete(coro)
        except Exception as e:
            logger.error(f"Async operation failed: {e}")
            raise
        finally:
            # Clean up the event loop after use to prevent memory leaks
            self._cleanup_loop(loop)
    
    def _cleanup_loop(self, loop: asyncio.AbstractEventLoop):
        """Clean up event loop resources to prevent memory leaks"""
        try:
            # Cancel any pending tasks
            pending = asyncio.all_tasks(loop)
            for task in pending:
                if not task.done():
                    task.cancel()
            
            # Run the loop briefly to process cancellations
            if pending:
                loop.run_until_complete(asyncio.gather(*pending, return_exceptions=True))
            
            # Clear the loop's internal state
            loop.close()
            
            # Remove from tracking
            if loop in self._loop_refs:
                self._loop_refs.discard(loop)
                
        except Exception as e:
            logger.warning(f"Error during loop cleanup: {e}")
    
    def cleanup_all_loops(self):
        """Clean up all tracked event loops - useful for shutdown"""
        for loop in list(self._loop_refs):
            if not loop.is_closed():
                self._cleanup_loop(loop)
    
    def __del__(self):
        """Destructor to ensure cleanup"""
        self.cleanup_all_loops()

# Global instance for use across the application
async_runner = ThreadSafeAsyncRunner()
