import html
import logging
import re

from mcp_searxng.clients.searxng import SearXNGClient
from mcp_searxng.models import SearchRequest, SearchResponse

log = logging.getLogger(__name__)

SNIPPET_MAX_LEN = 300
# Block-level tags become a space so words don't run together; inline tags just vanish.
_BLOCK_TAG_RE = re.compile(r"</?(?:br|p|div|li|ul|ol|tr|td|h[1-6])\b[^>]*>", re.IGNORECASE)
_TAG_RE = re.compile(r"<[^>]*>")
_WS_RE = re.compile(r"\s+")


def clean_text(text: object) -> str:
    """Strip HTML tags, decode entities and collapse whitespace."""
    if not isinstance(text, str):
        return ""
    text = _TAG_RE.sub("", _BLOCK_TAG_RE.sub(" ", text))
    text = html.unescape(text)
    return _WS_RE.sub(" ", text).strip()


class SearchService:
    def __init__(self, client: SearXNGClient):
        self.client = client

    async def search(self, request: SearchRequest) -> SearchResponse:
        """Query SearXNG and normalize the results.

        Never raises: any failure is logged and yields an empty result list.
        """
        try:
            raw = await self.client.search(request.query, time_range=request.time_range)
        except Exception as e:
            log.error("searxng request failed: %s", e)
            return SearchResponse(results=[])

        items = raw.get("results") if isinstance(raw, dict) else None
        if not isinstance(items, list):
            log.warning("unexpected searxng response shape")
            return SearchResponse(results=[])

        results: list[dict] = []
        seen: set[str] = set()
        for item in items:
            if not isinstance(item, dict):
                continue
            url = item.get("url")
            url = url.strip() if isinstance(url, str) else ""
            title = clean_text(item.get("title"))
            if not url or not title or url in seen:
                continue
            seen.add(url)

            results.append({
                "title": title,
                "url": url,
                "snippet": clean_text(item.get("content"))[:SNIPPET_MAX_LEN].rstrip(),
            })
            if len(results) >= request.num_results:
                break

        return SearchResponse(results=results)
