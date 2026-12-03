from typing import Literal

from pydantic import BaseModel, Field, field_validator


class SearchRequest(BaseModel):
    """Validated input for the web_search tool."""

    query: str = Field(min_length=1, max_length=500)
    num_results: int = Field(default=5, ge=1, le=10)
    time_range: Literal["day", "week", "month", "year"] | None = None

    model_config = {"str_strip_whitespace": True}

    @field_validator("time_range", mode="before")
    @classmethod
    def _blank_is_none(cls, v):
        # LLMs like to send "" for optional args
        if isinstance(v, str) and not v.strip():
            return None
        return v.strip().lower() if isinstance(v, str) else v


class SearchResult(BaseModel):
    title: str
    url: str
    snippet: str = ""


class SearchResponse(BaseModel):
    results: list[SearchResult] = Field(default_factory=list)
