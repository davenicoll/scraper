import json
import os
import random
from datetime import datetime, timedelta
from typing import Dict, List, Optional

import requests
from bs4 import BeautifulSoup

from config import ProxyConfig


class ProxyManager:
    def __init__(self, config: Optional[ProxyConfig] = None):
        self.config = config or ProxyConfig()
        self.cache_duration = timedelta(minutes=self.config.cache_duration_minutes)
        self.cache_file = "proxy_cache.json"
        self.proxies: List[Dict[str, str]] = []
        self.last_update: Optional[datetime] = None
        self._load_cache()

    def _load_cache(self) -> None:
        """Load proxies from cache file if it exists and is not expired."""
        if not os.path.exists(self.cache_file):
            return

        try:
            with open(self.cache_file, "r") as f:
                cache_data = json.load(f)
                self.proxies = cache_data["proxies"]
                self.last_update = datetime.fromisoformat(cache_data["last_update"])
        except (json.JSONDecodeError, KeyError):
            self.proxies = []
            self.last_update = None

    def _save_cache(self) -> None:
        """Save current proxies to cache file."""
        cache_data = {
            "proxies": self.proxies,
            "last_update": datetime.now().isoformat(),
        }
        with open(self.cache_file, "w") as f:
            json.dump(cache_data, f)

    def _is_cache_valid(self) -> bool:
        """Check if the current cache is still valid."""
        if not self.last_update:
            return False
        return datetime.now() - self.last_update < self.cache_duration

    def _test_proxy(self, proxy: Dict[str, str]) -> bool:
        """Test if a proxy is working by making a request to Google."""
        try:
            proxy_url = f"{proxy['ip']}:{proxy['port']}"
            response = requests.get(
                "https://www.google.com",
                proxies={"http": proxy_url},
                timeout=self.config.request_timeout,
            )
            return response.status_code == 200
        except (requests.RequestException, requests.Timeout):
            return False

    def _scrape_proxies(self) -> List[Dict[str, str]]:
        """Get proxies from ProxyScrape API."""
        try:
            response = requests.get(self.config.full_api_url)
            response.raise_for_status()

            # The API returns one proxy per line in the format ip:port
            proxy_lines = response.text.strip().split("\n")
            proxies = []

            for line in proxy_lines:
                if ":" in line:
                    ip, port = line.strip().split(":")
                    proxies.append({"ip": ip, "port": port})

            return proxies
        except Exception as e:
            print(f"Error fetching proxies from API: {e}")
            return []

    def get_proxy(self) -> Optional[Dict[str, str]]:
        """Get a random working proxy from the list."""
        if not self._is_cache_valid():
            self.proxies = self._scrape_proxies()
            self.last_update = datetime.now()
            self._save_cache()

        if not self.proxies:
            return None

        # Try up to 10 times to find a working proxy
        for _ in range(10):
            if not self.proxies:
                return None

            proxy = random.choice(self.proxies)
            if self._test_proxy(proxy):
                return proxy
            else:
                self.invalidate_proxy(proxy)

        return None

    def invalidate_proxy(self, proxy: Dict[str, str]) -> None:
        """Remove a proxy from the list if it fails to work."""
        self.proxies = [p for p in self.proxies if p != proxy]
        self._save_cache()

    def refresh_proxies(self) -> None:
        """Force refresh the proxy list."""
        self.proxies = self._scrape_proxies()
        self.last_update = datetime.now()
        self._save_cache()

    def get_proxy_count(self) -> int:
        """Get the current number of available proxies."""
        return len(self.proxies)
