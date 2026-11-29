"""Unit tests for AsyncTokenBucketRateLimiter."""

import asyncio
import time
import pytest
from src.ingestion.rate_limiter import AsyncTokenBucketRateLimiter


@pytest.mark.asyncio
async def test_rate_limiter_instant_acquire():
    """Verify immediate token acquisition when capacity is available."""
    limiter = AsyncTokenBucketRateLimiter(rate_limit=10, time_period=1.0)
    waited = await limiter.acquire(1)
    assert waited == 0.0


@pytest.mark.asyncio
async def test_rate_limiter_throttles_burst():
    """Verify that exceeding token capacity causes an async delay."""
    # 2 tokens per 0.2 seconds = 10 tokens/sec
    limiter = AsyncTokenBucketRateLimiter(rate_limit=2, time_period=0.2, burst_capacity=2)

    # Consume both tokens immediately
    await limiter.acquire(2)

    start = time.monotonic()
    # Acquiring 1 more must wait for refill
    waited = await limiter.acquire(1)
    elapsed = time.monotonic() - start

    assert waited > 0.0
    assert elapsed >= 0.08  # roughly 0.1s for 1 token


def test_rate_limiter_invalid_parameters():
    """Verify rejection of non-positive configurations."""
    with pytest.raises(ValueError):
        AsyncTokenBucketRateLimiter(rate_limit=0)

    with pytest.raises(ValueError):
        AsyncTokenBucketRateLimiter(rate_limit=10, time_period=-1)
