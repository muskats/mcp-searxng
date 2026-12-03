import httpx
import pytest

from mcp_searxng.clients.searxng import SearXNGClient

pytestmark = pytest.mark.anyio


def make_client(handler, **kw):
    http = httpx.AsyncClient(transport=httpx.MockTransport(handler))
    return SearXNGClient("http://searx.local/", http=http, **kw)


async def test_sends_json_search_request():
    seen = {}

    def handler(request):
        seen["url"] = request.url
        return httpx.Response(200, json={"results": []})

    client = make_client(handler, language="en", safesearch=1)
    assert await client.search("hello world") == {"results": []}

    url = seen["url"]
    assert url.path == "/search"
    assert url.params["q"] == "hello world"
    assert url.params["format"] == "json"
    assert url.params["language"] == "en"
    assert url.params["safesearch"] == "1"


async def test_optional_params_omitted():
    seen = {}

    def handler(request):
        seen["params"] = request.url.params
        return httpx.Response(200, json={})

    await make_client(handler).search("x")
    assert "language" not in seen["params"]
    assert "safesearch" not in seen["params"]


async def test_http_error_raises():
    client = make_client(lambda r: httpx.Response(403, text="forbidden"))
    with pytest.raises(httpx.HTTPStatusError):
        await client.search("x")


async def test_time_range_param():
    seen = {}

    def handler(request):
        seen["params"] = request.url.params
        return httpx.Response(200, json={})

    await make_client(handler).search("x", time_range="month")
    assert seen["params"]["time_range"] == "month"
