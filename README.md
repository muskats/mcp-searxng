# mcp-searxng: Model Context Protocol Web Search Server

## Overview

`mcp-searxng` is an experimental Model Context Protocol (MCP) server. It is designed to provide experimental free web search functionality for large language models (LLMs). It wraps the open SearXNG search engine, transforming its output into a structured format consumable by MCP clients like LM Studio.

The application adheres strictly to the Model Context Protocol (MCP) specification, communicating exclusively via standard input/output (STDIO) to ensure deterministic and minimal interactions with LLM runtimes.

**Goal:** To provide a standardized `web_search` tool that accepts a search query and returns structured results (title, URL, snippet), all while utilizing open-source tools only.

## Prerequisites & Requirements

This project requires several components to function correctly:

1.  **Python Environment:** Python 3.10 or newer.
2.  **Docker:** Docker is required for containerizing the search service.
3.  **SearXNG Instance:** A running SearXNG instance must be accessible. The MCP server expects to communicate with this backend via its HTTP API endpoints. **The SearXNG container/service must be operational before testing.**

### Technical Constraints & Architecture Rules

*   **Communication:** All communication between the LLM client (e.g., LM Studio) and the search service happens over **STDIO**.
*   **Output Integrity:** The MCP server *must only* write valid JSON structures to STDOUT for protocol messages. Logging must be directed exclusively to STDERR.
*   **Security/Reliability**: The system is designed to be resilient, to fail safely, and to handle input validation rigorously. It gracefully returns `{ "results": [] }` upon failure, ensuring the calling MCP layer remains stable.

## Deployment (Docker)

The service is containerized for maximum portability and ease of use.

### 1. Enable JSON output in SearXNG

SearXNG only serves HTML by default and answers `403` to `format=json`. Add `json` to the formats in its `settings.yml`:

```yaml
search:
  formats:
    - html
    - json
```

### 2. Get the image

Pull a released image:

```sh
docker pull ghcr.io/muskats/mcp-searxng:latest
docker tag ghcr.io/muskats/mcp-searxng:latest mcp-searxng
```

or build it yourself:

```sh
docker build -t mcp-searxng .
```

### 3. Run it

The server talks MCP over STDIO, so it needs `-i`:

```sh
docker run -i --rm -e SEARXNG_URL=http://host.docker.internal:8080 mcp-searxng
```

On Linux add `--add-host=host.docker.internal:host-gateway` if SearXNG runs on the host. You can also put both containers on the same Docker network and use the SearXNG container name instead.

### LM Studio

Add this to `mcp.json` (Program → Install → Edit mcp.json):

```json
{
  "mcpServers": {
    "searxng": {
      "command": "docker",
      "args": ["run", "-i", "--rm", "-e", "SEARXNG_URL=http://host.docker.internal:8080", "mcp-searxng"]
    }
  }
}
```

### Configuration

| Variable | Default | Description |
| --- | --- | --- |
| `SEARXNG_URL` | `http://localhost:8080` | Base URL of the SearXNG instance |
| `SEARXNG_TIMEOUT` | `10` | Request timeout in seconds |
| `SEARXNG_LANGUAGE` | *(instance default)* | Search language, e.g. `en` or `de-DE` |
| `SEARXNG_SAFESEARCH` | *(instance default)* | `0` off, `1` moderate, `2` strict |
| `LOG_LEVEL` | `INFO` | Log level (logs go to stderr) |

### Tool

`web_search(query, num_results=5, time_range=None)`

- `num_results`: 1–10
- `time_range`: optional, one of `day`, `week`, `month`, `year`

Returns `{"results": [{"title", "url", "snippet"}]}`. On any error it returns `{"results": []}`.

### Running without Docker

```sh
pip install -e '.[dev]'
SEARXNG_URL=http://localhost:8080 mcp-searxng   # or: python -m mcp_searxng.server
pytest
```

## Development Context and Implementation Details

This project was developed using a local agent workflow as a test.

### LLM Model

**Gemma**

*   **Generation:** 4
*   **Size**: E4B 

### Hardware

**Lenovo Legion Slim 5 16APH8**
*   **CPU:** AMD Ryzen 7 7840HS w/ Radeon 780M Graphics (3.80 GHz)
*   **RAM:** 16.0 GB RAM
*   **GPU:** NVIDIA GeForce RTX 4070 Laptop GPU (8 GB)

### Development Tools & Ecosystem:

*   **Local LLM Serving:** LM Studio v0.4.12 (used as the local server).
*   **IDE/Editor:** VS Codium.
*   **Agent Framework:** The development process utilized an agent system incorporating Continune and Gemma agents to guide development, enforce architectural boundaries, and validate adherence to the Model Context Protocol (MCP) at every stage.

The structured separation of concerns (Entrypoint → MCP Tool Layer → Service Layer → HTTP Client Layer) was enforced by these tools and the model guidelines provided in `instructions.md`.

## Disclaimer

This project is provided for experimental purposes.

The software is provided "as is", without warranty of any kind, express or implied, including but not limited to:
- correctness of results
- reliability of operation
- fitness for any particular purpose

The author is not responsible for:
- any decisions made based on the output of this software
- inaccuracies or omissions in search results
- failures or downtime of external services (e.g., SearXNG)
- any damages arising from the use of this software

This project depends on third-party tools and services (including but not limited to SearXNG, LM Studio, and LLM models). The behavior and output of these systems are outside the control of the author. All third-party tools are used without endorsement and remain subject to their respective licenses and terms.

Use of this software is entirely at your own risk.

This software is not intended for use in:
- safety-critical systems
- financial decision-making

## Licensing

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.
