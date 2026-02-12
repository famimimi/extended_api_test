"""Rate limiter for API requests."""

import asyncio
import time
from collections import deque
from typing import Optional


class RateLimiter:
    """Token bucket rate limiter for API requests."""
    
    def __init__(self, max_requests: int, window_seconds: int = 60):
        """
        Initialize rate limiter.
        
        Args:
            max_requests: Maximum number of requests allowed in the time window
            window_seconds: Time window in seconds (default: 60)
        """
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self.requests = deque()
        self.lock = asyncio.Lock()
    
    async def acquire(self) -> None:
        """Wait until a request can be made without exceeding rate limits."""
        async with self.lock:
            now = time.time()
            
            # Remove expired requests from the window
            while self.requests and self.requests[0] < now - self.window_seconds:
                self.requests.popleft()
            
            # If we've hit the limit, wait until we can make another request
            if len(self.requests) >= self.max_requests:
                sleep_time = self.requests[0] + self.window_seconds - now
                if sleep_time > 0:
                    await asyncio.sleep(sleep_time)
                    return await self.acquire()
            
            # Record this request
            self.requests.append(now)
    
    def get_remaining(self) -> int:
        """Get the number of remaining requests in the current window."""
        now = time.time()
        
        # Remove expired requests
        while self.requests and self.requests[0] < now - self.window_seconds:
            self.requests.popleft()
        
        return max(0, self.max_requests - len(self.requests))
    
    def reset(self) -> None:
        """Reset the rate limiter."""
        self.requests.clear()
