import pytest

from mcp_searxng.models import SearchRequest
from mcp_searxng.services.search_service import SearchService, clean_text

pytestmark = pytest.mark.anyio


class FakeClient:
    def __init__(self, payload=None, exc=None):
        self.payload = payload
        self.exc = exc

    async def search(self, query, time_range=None):
        self.time_range = time_range
        if self.exc:
            raise self.exc
        return self.payload


async def run(payload, num_results=10):
    service = SearchService(FakeClient(payload))
    resp = await service.search(SearchRequest(query="q", num_results=num_results))
    return [r.model_dump() for r in resp.results]


def test_clean_text():
    assert clean_text("<b>Fish</b> &amp; chips\n\n  here") == "Fish & chips here"
    assert clean_text(None) == ""


async def test_normalizes_results():
    results = await run({"results": [
        {"title": "<em>Py</em>thon", "url": " https://a.com ", "content": "a <br>b"},
    ]})
    assert results == [{"title": "Python", "url": "https://a.com", "snippet": "a b"}]


async def test_dedupes_and_skips_incomplete():
    results = await run({"results": [
        {"title": "A", "url": "https://a.com"},
        {"title": "A again", "url": "https://a.com"},
        {"title": "", "url": "https://b.com"},
        {"title": "no url"},
        {"title": "C", "url": None},
        "garbage",
        {"title": "D", "url": "https://d.com", "content": None},
    ]})
    assert [r["url"] for r in results] == ["https://a.com", "https://d.com"]
    assert all(r["snippet"] == "" for r in results)


async def test_snippet_trimmed():
    results = await run({"results": [{"title": "t", "url": "u", "content": "x" * 1000}]})
    assert len(results[0]["snippet"]) == 300


async def test_limits_num_results():
    items = [{"title": f"t{i}", "url": f"https://x/{i}"} for i in range(20)]
    assert len(await run({"results": items}, num_results=3)) == 3


@pytest.mark.parametrize("payload", [None, [], {}, {"results": "nope"}])
async def test_bad_payload_gives_empty(payload):
    assert await run(payload) == []


async def test_client_error_gives_empty():
    service = SearchService(FakeClient(exc=RuntimeError("boom")))
    resp = await service.search(SearchRequest(query="q"))
    assert resp.results == []


async def test_passes_time_range():
    client = FakeClient({"results": []})
    await SearchService(client).search(SearchRequest(query="q", time_range="Week"))
    assert client.time_range == "week"


def test_blank_time_range_is_none():
    assert SearchRequest(query="q", time_range=" ").time_range is None
