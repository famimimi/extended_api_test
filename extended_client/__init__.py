"""
Extended DEX API Python Client

A Python wrapper library for the Extended perpetual DEX API.
Supports REST API and WebSocket connections for market data and trading.
"""

from .client import ExtendedClient
from .constants import *
from .exceptions import *
from .models import *

__version__ = '1.0.0'

__all__ = [
    'ExtendedClient',
]
