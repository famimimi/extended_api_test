"""API response models."""

from dataclasses import dataclass
from typing import Any, Optional


@dataclass
class APIResponse:
    """Standard API response wrapper."""
    
    status: str
    data: Any
    error: Optional[dict] = None
    
    @property
    def is_success(self) -> bool:
        """Check if the response is successful."""
        return self.status == "SUCCESS"
    
    @classmethod
    def from_dict(cls, data: dict) -> 'APIResponse':
        """Create APIResponse from dict."""
        return cls(
            status=data.get('status', 'SUCCESS'),
            data=data.get('data'),
            error=data.get('error')
        )
