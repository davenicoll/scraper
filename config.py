from dataclasses import dataclass
from typing import Optional


@dataclass
class ProxyConfig:
    """Configuration settings for proxy management."""

    api_url: str = "https://api.proxyscrape.com/v2/"
    api_params: dict = None
    request_timeout: int = 15
    cache_duration_minutes: int = 5

    def __post_init__(self):
        if self.api_params is None:
            self.api_params = {
                "request": "getproxies",
                "protocol": "http",
                "timeout": "10000",
                "country": "all",
                "ssl": "no",
                "anonymity": "all",
            }

    @property
    def full_api_url(self) -> str:
        """Get the full API URL with parameters."""
        params = "&".join(f"{k}={v}" for k, v in self.api_params.items())
        return f"{self.api_url}?{params}"
