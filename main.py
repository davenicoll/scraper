from stealthkit import StealthSession

from proxy_manager import ProxyManager

# Create a stealth session
sr = StealthSession()

# Create a proxy manager instance (default cache duration is 5 minutes)
proxy_manager = ProxyManager()

# Force refresh the proxy list if needed
proxy_manager.refresh_proxies()

# Get a random proxy
proxy = proxy_manager.get_proxy()
if proxy:
    print(f"Using proxy: {proxy['ip']}:{proxy['port']}")

# Check how many proxies are available
# count = proxy_manager.get_proxy_count()

# print(f"Available proxies: {count}")

proxies = {"http": f"http://{proxy['ip']}:{proxy['port']}"}

# Make a GET request
response = sr.get("https://davenicoll.com")

# Print the response JSON if successful
if response:
    print(response.text)
else:
    print("Failed to fetch data")
