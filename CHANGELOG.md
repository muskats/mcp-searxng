# Changelog

## 0.2.0

First usable release.

- Real MCP server over STDIO (mcp SDK 2.x), replacing the FastAPI HTTP endpoint
- Real SearXNG client instead of mock data
- `web_search` respects `num_results`, dedupes by URL, strips HTML and entities, and trims snippets to 300 chars
- New optional `time_range` argument (`day`, `week`, `month`, `year`)
- Configuration via env: `SEARXNG_URL`, `SEARXNG_TIMEOUT`, `SEARXNG_LANGUAGE`, `SEARXNG_SAFESEARCH`, `LOG_LEVEL`
- Errors and invalid input return `{"results": []}` and never crash the server
- Logs go to stderr only
- Docker image runs `python -m mcp_searxng.server` as a non-root user
- pyproject with current dependencies, plus tests and CI

## 0.1.0

Initial experimental version.
