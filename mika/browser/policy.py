"""Conservative URL policy for browser adapters."""
from urllib.parse import urlsplit

class BrowserPolicy:
    """Allow only explicitly approved HTTP(S) hosts; block local and credential URLs."""
    def __init__(self, allowed_hosts: set[str] | frozenset[str]) -> None:
        normalized = {host.casefold().strip(".") for host in allowed_hosts}
        if any(not host or "/" in host or ":" in host for host in normalized):
            raise ValueError("Allowed hosts must be plain host names.")
        self._allowed_hosts = frozenset(normalized)

    def validate_url(self, url: str) -> str:
        """Return normalized URL or raise ValueError when host/scheme is not allowed."""
        if not isinstance(url, str) or len(url) > 2048:
            raise ValueError("URL must be a string of at most 2048 characters.")
        parsed = urlsplit(url.strip())
        if parsed.scheme not in {"http", "https"}:
            raise ValueError("Only HTTP and HTTPS URLs are supported.")
        if parsed.username or parsed.password:
            raise ValueError("URLs containing embedded credentials are blocked.")
        host = (parsed.hostname or "").casefold().strip(".")
        if not host or host not in self._allowed_hosts:
            raise ValueError("URL host is not on the browser allowlist.")
        if host in {"localhost", "127.0.0.1", "::1"} or host.endswith(".local"):
            raise ValueError("Local network destinations are blocked.")
        return parsed.geturl()

    @property
    def allowed_hosts(self) -> frozenset[str]:
        return self._allowed_hosts
