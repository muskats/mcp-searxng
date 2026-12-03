import httpx


class SearXNGClient:
    """Thin wrapper around the SearXNG JSON API. Raw HTTP only, no transformation."""

    def __init__(self, base_url: str, timeout: float = 10.0, http: httpx.AsyncClient | None = None):
        self.base_url = base_url.rstrip("/")
        self._http = http or httpx.AsyncClient(timeout=timeout)

    async def search(self, query: str) -> dict:
        """Run a search and return the decoded JSON body.

        Raises httpx.HTTPError on network/HTTP failures and ValueError on bad JSON.
        """
        params = {"q": query, "format": "json", "pageno": 1}
        resp = await self._http.get(f"{self.base_url}/search", params=params)
        resp.raise_for_status()
        return resp.json()

    async def aclose(self) -> None:
        await self._http.aclose()
