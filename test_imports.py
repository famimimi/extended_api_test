"""Test that all imports work correctly."""

print("Testing imports...")

# Main client
from extended_client import ExtendedClient
print("✅ ExtendedClient")

# Constants
from extended_client.constants import (
    MAINNET_REST_URL,
    ORDER_TYPE_LIMIT,
    SIDE_BUY,
)
print("✅ Constants")

# Exceptions
from extended_client.exceptions import (
    ExtendedAPIException,
    ExtendedAPIError,
    ExtendedRateLimitError,
)
print("✅ Exceptions")

# Models
from extended_client.models import (
    Market,
    OrderBook,
    Trade,
    Balance,
    Position,
    Order,
)
print("✅ Models")

# Endpoints
from extended_client.endpoints import (
    PublicAPI,
    AccountAPI,
    TradingAPI,
    ExtendedWebSocket,
)
print("✅ Endpoints")

# Utils
from extended_client.utils import (
    RateLimiter,
    retry_on_rate_limit,
)
print("✅ Utils")

print("\n🎉 All imports successful!")
