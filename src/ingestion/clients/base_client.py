"""Resilient Asynchronous Base HTTP Client with Exponential Backoff and Rate Limiting."""

import asyncio
import logging
import random
from typing import Any, Dict, Optional
import httpx

from src.ingestion.rate_limiter import AsyncTokenBucketRateLimiter

logger = logging.getLogger("weatherstream.ingestion")


class BaseAPIClient:
    """Base HTTP client providing connection pooling, token bucket throttling, and retries."""

    def __init__(
        self,
        base_url: str,
        rate_limiter: Optional[AsyncTokenBucketRateLimiter] = None,
        max_retries: int = 3,
        backoff_factor: float = 1.5,
        timeout: float = 15.0,
        default_headers: Optional[Dict[str, str]] = None,
    ):
        self.base_url = base_url.rstrip("/")
        self.rate_limiter = rate_limiter
        self.max_retries = max_retries
        self.backoff_factor = backoff_factor
        self.timeout = timeout
        self.default_headers = default_headers or {}
        self._client: Optional[httpx.AsyncClient] = None

    async def _get_client(self) -> httpx.AsyncClient:
        """Lazily initialize shared AsyncClient session."""
        if self._client is None or self._client.is_closed:
            self._client = httpx.AsyncClient(
                base_url=self.base_url,
                headers=self.default_headers,
                timeout=httpx.Timeout(self.timeout),
                follow_redirects=True,
            )
        return self._client

    async def aclose(self) -> None:
        """Close the underlying HTTP client session."""
        if self._client and not self._client.is_closed:
            await self._client.aclose()
            self._client = None

    async def __aenter__(self):
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.aclose()

    async def get_json(
        self,
        endpoint: str,
        params: Optional[Dict[str, Any]] = None,
        headers: Optional[Dict[str, str]] = None,
    ) -> Dict[str, Any]:
        """
        Execute GET request with rate-limiting, retries, and exponential backoff.

        :param endpoint: Relative or absolute API path.
        :param params: Query string parameters.
        :param headers: Additional request headers.
        :return: Decoded JSON dictionary.
        """
        client = await self._get_client()
        url = endpoint if endpoint.startswith("http") else f"{self.base_url}/{endpoint.lstrip('/')}"
        merged_headers = {**self.default_headers, **(headers or {})}

        attempt = 0
        while True:
            attempt += 1

            # 1. Enforce Token Bucket Rate Limiting
            if self.rate_limiter:
                waited = await self.rate_limiter.acquire(1)
                if waited > 0:
                    logger.debug(f"Rate limiter delayed request by {waited:.3f}s for {url}")

            try:
                response = await client.get(url, params=params, headers=merged_headers)

                # 2. Check for Rate Limit (HTTP 429)
                if response.status_code == 429:
                    retry_after = response.headers.get("Retry-After")
                    delay = float(retry_after) if retry_after and retry_after.isdigit() else (self.backoff_factor ** attempt)
                    delay += random.uniform(0.1, 0.5)  # Add jitter
                    logger.warning(f"HTTP 429 encountered from {url}. Backing off for {delay:.2f}s (Attempt {attempt}/{self.max_retries})")
                    if attempt >= self.max_retries:
                        response.raise_for_status()
                    await asyncio.sleep(delay)
                    continue

                # 3. Check for Server Errors (5xx)
                if response.status_code >= 500:
                    if attempt >= self.max_retries:
                        response.raise_for_status()
                    delay = (self.backoff_factor ** attempt) + random.uniform(0.1, 0.5)
                    logger.warning(f"Server error {response.status_code} from {url}. Retrying in {delay:.2f}s (Attempt {attempt}/{self.max_retries})")
                    await asyncio.sleep(delay)
                    continue

                # 4. Standard Success / Client Error (4xx) Check
                response.raise_for_status()
                return response.json()

            except (httpx.ConnectError, httpx.ReadTimeout, httpx.WriteTimeout, httpx.PoolTimeout) as net_err:
                if attempt >= self.max_retries:
                    logger.error(f"Network error persisted after {attempt} attempts for {url}: {net_err}")
                    raise
                delay = (self.backoff_factor ** attempt) + random.uniform(0.1, 0.5)
                logger.warning(f"Transient network error ({type(net_err).__name__}) on {url}. Retrying in {delay:.2f}s")
                await asyncio.sleep(delay)
