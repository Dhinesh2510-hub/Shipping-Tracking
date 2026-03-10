from fastapi import Request, HTTPException
import time
from typing import Dict

class RateLimiter:
    def __init__(self, requests_per_minute: int = 100):
        self.requests_per_minute = requests_per_minute
        self.client_requests: Dict[str, list] = {}

    async def __call__(self, request: Request):
        client_ip = request.client.host
        current_time = time.time()
        
        if client_ip not in self.client_requests:
            self.client_requests[client_ip] = []
        
        # Cleanup old requests
        self.client_requests[client_ip] = [
            t for t in self.client_requests[client_ip] 
            if current_time - t < 60
        ]
        
        if len(self.client_requests[client_ip]) >= self.requests_per_minute:
            raise HTTPException(status_code=429, detail="Too many requests")
        
        self.client_requests[client_ip].append(current_time)

rate_limiter = RateLimiter(requests_per_minute=60)
