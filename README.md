# MCP Web Shop

A web frontend for ordering from [mcp.shop](https://mcp.shop) using the Model Context Protocol (MCP).

## Features

- Alpine.js-based frontend that connects directly to mcp.shop via SSE
- Real-time tool discovery and product listing
- Order placement through MCP tools
- Python client for testing and CLI usage

## Quick Start

### Web Frontend

The site is deployed to GitHub Pages. Visit your deployed site to use the web interface.

To run locally, simply open `docs/index.html` in a browser.

### Python Client

```bash
# Install dependencies
uv sync

# List available tools
uv run python mcp_client.py --list-tools

# List products
uv run python mcp_client.py --list-products

# Place a test order
uv run python mcp_client.py --order
```

## Development

### Prerequisites

- Python 3.11+
- [uv](https://github.com/astral-sh/uv) package manager

### Setup

```bash
# Install dependencies
uv sync --all-extras --dev

# Run tests
uv run pytest -v
```

### Project Structure

```
mcp-web-shop/
├── docs/
│   └── index.html       # Alpine.js web frontend
├── tests/
│   └── test_mcp_client.py
├── .github/
│   └── workflows/
│       ├── deploy-pages.yml  # GitHub Pages deployment
│       └── test.yml          # CI test workflow
├── mcp_client.py        # Python MCP client
├── pyproject.toml       # Project configuration
└── pytest.ini           # Pytest configuration
```

## GitHub Pages Deployment

This project uses the modern GitHub Pages deployment method via GitHub Actions:

1. Push to `main`, `master`, or `claude/*` branches triggers deployment
2. The workflow uploads the `docs/` directory as an artifact
3. GitHub Pages deploys the artifact automatically

To enable GitHub Pages:
1. Go to your repository Settings > Pages
2. Under "Build and deployment", select "GitHub Actions" as the source

## How It Works

The frontend connects to mcp.shop using Server-Sent Events (SSE) for the MCP transport:

1. **Connection**: Opens an SSE connection to `https://mcp.shop/sse`
2. **Initialization**: Sends MCP initialization message
3. **Tool Discovery**: Lists available tools via `tools/list`
4. **Product Listing**: Calls product-related tools to display items
5. **Order Placement**: Calls order tools with customer details

## License

MIT
