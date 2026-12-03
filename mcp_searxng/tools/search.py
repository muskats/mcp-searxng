import logging

from pydantic import ValidationError

from mcp_searxng.clients.searxng import SearXNGClient
from mcp_searxng.config import settings
from mcp_searxng.models import SearchRequest
from mcp_searxng.services.search_service import SearchService

log = logging.getLogger(__name__)

_service: SearchService | None = None


def _get_service() -> SearchService:
    # One client for the lifetime of the process so connections get reused.
    global _service
    if _service is None:
        client = SearXNGClient(
            settings.searxng_url,
            timeout=settings.searxng_timeout,
            language=settings.searxng_language,
            safesearch=settings.searxng_safesearch,
        )
        _service = SearchService(client)
    return _service


async def web_search(tool_input: dict) -> dict:
    """MCP tool entry: validate input, call the service, always return {"results": [...]}."""
    try:
        request = SearchRequest.model_validate(tool_input)
    except ValidationError as e:
        log.warning("invalid web_search input: %s", e.errors(include_url=False))
        return {"results": []}

    try:
        response = await _get_service().search(request)
    except Exception:
        log.exception("web_search failed")
        return {"results": []}

    return response.model_dump()
