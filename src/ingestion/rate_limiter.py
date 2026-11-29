"""Asynchronous Token Bucket Rate Limiter for Ingestion Clients."""

import asyncio
import time
from typing import Optional


class AsyncTokenBucketRateLimiter:
    """Asynchronous Token Bucket Rate Limiter to enforce strict API call rates."""

    def __init__(self, rate_limit: float, time_period: float = 60.0, burst_capacity: Optional[int] = None):
        """
        Initialize rate limiter.

        :param rate_limit: Maximum number of tokens allowed per time_period.
        :param time_period: Window length in seconds (default: 60.0 seconds).
        :param burst_capacity: Maximum burst capacity (defaults to int(rate_limit)).
        """
        if rate_limit <= 0 or time_period <= 0:
            raise ValueError("Rate limit and time period must be positive numbers.")

        self.rate_limit = float(rate_limit)
        self.time_period = float(time_period)
        self.refill_rate = self.rate_limit / self.time_period  # tokens per second
        self.capacity = float(burst_capacity if burst_capacity is not None else rate_limit)
        self.tokens = self.capacity
        self.last_refill_timestamp = time.monotonic()
        self._lock = asyncio.Lock()

    def _refill(self) -> None:
        """Refill tokens based on elapsed monotonic time."""
        now = time.monotonic()
        elapsed = now - self.last_refill_timestamp
        self.tokens = min(self.capacity, self.tokens + elapsed * self.refill_rate)
        self.last_refill_timestamp = now

    async def acquire(self, tokens: int = 1) -> float:
        """
        Acquire tokens asynchronously, sleeping if insufficient tokens exist.

        :param tokens: Number of tokens to consume.
        :return: Seconds waited before acquiring tokens.
        """
        if tokens <= 0:
            return 0.0

        waited_seconds = 0.0
        async with self._lock:
            while True:
                self._refill()
                if self.tokens >= tokens:
                    self.tokens -= tokens
                    return waited_seconds

                needed = tokens - self.tokens
                sleep_duration = needed / self.refill_rate
                waited_seconds += sleep_duration
                await asyncio.sleep(sleep_duration)
