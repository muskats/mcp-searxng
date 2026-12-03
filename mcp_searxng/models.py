from pydantic import BaseModel, Field


class SearchRequest(BaseModel):
    """Validated input for the web_search tool."""

    query: str = Field(min_length=1, max_length=500)
    num_results: int = Field(default=5, ge=1, le=10)

    model_config = {"str_strip_whitespace": True}


class SearchResult(BaseModel):
    title: str
    url: str
    snippet: str = ""


class SearchResponse(BaseModel):
    results: list[SearchResult] = Field(default_factory=list)
