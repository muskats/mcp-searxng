from mcp.server.mcpserver import MCPServer

from mcp_searxng.config import settings
from mcp_searxng.tools.search import web_search as run_web_search

# MCPServer sets up logging on stderr; stdout stays reserved for the protocol.
mcp = MCPServer("mcp-searxng", log_level=settings.log_level)


@mcp.tool()
async def web_search(query: str, num_results: int = 5, time_range: str | None = None) -> dict:
    """Search the web through SearXNG.

    Returns up to num_results (1-10) results, each with title, url and snippet.
    time_range limits results to the last "day", "week", "month" or "year".
    """
    return await run_web_search({"query": query, "num_results": num_results, "time_range": time_range})


def main() -> None:
    mcp.run("stdio")


if __name__ == "__main__":
    main()
