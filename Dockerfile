FROM python:3.11-slim

# Unbuffered output matters for STDIO transport
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

WORKDIR /app

COPY pyproject.toml README.md LICENSE ./
COPY mcp_searxng ./mcp_searxng
RUN pip install . && rm -rf /app/*

RUN useradd --create-home --uid 1000 app
USER app

# Point this at your SearXNG instance, e.g. -e SEARXNG_URL=http://host.docker.internal:8080
ENV SEARXNG_URL=http://localhost:8080

ENTRYPOINT ["python", "-m", "mcp_searxng.server"]
