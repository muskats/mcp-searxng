import pytest

from mcp_searxng.tools import search as tool

pytestmark = pytest.mark.anyio


@pytest.mark.parametrize("bad", [
    {},
    {"query": ""},
    {"query": "   "},
    {"query": "ok", "num_results": 0},
    {"query": "ok", "num_results": 11},
    {"query": 123},
    {"query": "ok", "time_range": "decade"},
])
async def test_invalid_input_returns_empty(bad):
    assert await tool.web_search(bad) == {"results": []}


async def test_returns_plain_dicts(monkeypatch):
    class FakeClient:
        async def search(self, query, time_range=None):
            return {"results": [{"title": "T", "url": "https://t", "content": "s"}]}

    monkeypatch.setattr(tool, "_service", tool.SearchService(FakeClient()))
    out = await tool.web_search({"query": "x", "num_results": 1})
    assert out == {"results": [{"title": "T", "url": "https://t", "snippet": "s"}]}
