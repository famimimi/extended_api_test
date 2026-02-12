"""Main client for Extended DEX API."""

import logging
from typing import Optional

import httpx

from .auth import AuthManager
from .constants import (
    DEFAULT_RATE_LIMIT,
    DEFAULT_TIMEOUT,
    DEFAULT_USER_AGENT,
    MAINNET_REST_URL,
    TESTNET_REST_URL,
)
from .exceptions import (
    ExtendedAPIError,
    ExtendedAuthenticationError,
    ExtendedRateLimitError,
)
from .utils import RateLimiter

logger = logging.getLogger(__name__)


class ExtendedClient:
    """Main client for interacting with Extended DEX API."""
    
    def __init__(
        self,
        api_key: Optional[str] = None,
        stark_private_key: Optional[str] = None,
        testnet: bool = False,
        rate_limit: int = DEFAULT_RATE_LIMIT,
        timeout: float = DEFAULT_TIMEOUT,
        user_agent: str = DEFAULT_USER_AGENT,
    ):
        """
        Initialize Extended DEX client.
        
        Args:
            api_key: API key for authenticated endpoints
            stark_private_key: Stark private key for signing orders
            testnet: Use testnet instead of mainnet
            rate_limit: Maximum requests per minute
            timeout: Request timeout in seconds
            user_agent: User agent string
        """
        self.testnet = testnet
        self.base_url = TESTNET_REST_URL if testnet else MAINNET_REST_URL
        
        # HTTP client
        self.session = httpx.AsyncClient(
            base_url=self.base_url,
            timeout=timeout,
        )
        
        # Authentication
        self.auth = AuthManager(api_key, stark_private_key)
        
        # Rate limiting
        self.rate_limiter = RateLimiter(rate_limit, window_seconds=60)
        
        # Configuration
        self.user_agent = user_agent
        
        # Lazy-loaded API endpoints
        self._public = None
        self._account = None
        self._trading = None
        self._websocket = None
    
    @property
    def public(self):
        """Public API endpoints (no authentication required)."""
        if self._public is None:
            from .endpoints.public import PublicAPI
            self._public = PublicAPI(self)
        return self._public
    
    @property
    def account(self):
        """Account API endpoints (requires API key)."""
        if not self.auth.has_api_key():
            raise ExtendedAuthenticationError(
                "API key required for account endpoints"
            )
        
        if self._account is None:
            from .endpoints.account import AccountAPI
            self._account = AccountAPI(self)
        return self._account
    
    @property
    def trading(self):
        """Trading API endpoints (requires API key and Stark key)."""
        if not self.auth.has_api_key():
            raise ExtendedAuthenticationError(
                "API key required for trading endpoints"
            )
        
        if not self.auth.has_stark_key():
            raise ExtendedAuthenticationError(
                "Stark private key required for trading endpoints"
            )
        
        if self._trading is None:
            from .endpoints.trading import TradingAPI
            self._trading = TradingAPI(self)
        return self._trading
    
    @property
    def websocket(self):
        """WebSocket client for real-time data."""
        if self._websocket is None:
            from .endpoints.websocket import ExtendedWebSocket
            self._websocket = ExtendedWebSocket(self, self.testnet)
        return self._websocket
    
    async def request(
        self,
        method: str,
        endpoint: str,
        **kwargs
    ) -> dict:
        """
        Make an HTTP request to the Extended API.
        
        Args:
            method: HTTP method (GET, POST, etc.)
            endpoint: API endpoint path
            **kwargs: Additional arguments for httpx request
            
        Returns:
            API response data
            
        Raises:
            ExtendedRateLimitError: Rate limit exceeded
            ExtendedAPIError: API returned an error
        """
        # Wait for rate limiter
        await self.rate_limiter.acquire()
        
        # Prepare headers
        headers = kwargs.pop('headers', {})
        headers['User-Agent'] = self.user_agent
        headers.update(self.auth.get_headers())
        
        # Make request
        try:
            response = await self.session.request(
                method,
                endpoint,
                headers=headers,
                **kwargs
            )
            
            # Check for rate limiting
            if response.status_code == 429:
                raise ExtendedRateLimitError(
                    "Rate limit exceeded",
                    status_code=429,
                    response=response.json() if response.content else None
                )
            
            # Parse JSON response
            data = response.json()
            
            # Check for API errors
            if data.get('status') == 'ERROR':
                error = data.get('error', {})
                raise ExtendedAPIError(
                    error.get('message', 'Unknown API error'),
                    status_code=response.status_code,
                    response=data
                )
            
            return data
            
        except httpx.HTTPError as e:
            logger.error(f"HTTP error occurred: {e}")
            raise ExtendedAPIError(f"HTTP error: {e}")
    
    async def close(self):
        """Close the HTTP client session."""
        await self.session.aclose()
    
    async def __aenter__(self):
        """Async context manager entry."""
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit."""
        await self.close()
