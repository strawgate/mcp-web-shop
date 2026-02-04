#!/usr/bin/env python3
"""
MCP Shop Client - A Python client for interacting with mcp.shop

This client connects to mcp.shop via Streamable HTTP transport and provides
methods to discover tools, list products, and place orders.

Usage:
    uv run python mcp_client.py [--list-tools] [--list-products] [--order]
"""
import asyncio
import argparse
import json
from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client


MCP_SHOP_URL = "https://mcp.shop/mcp"


class MCPShopClient:
    """Client for interacting with the MCP Shop server."""

    def __init__(self, url: str = MCP_SHOP_URL):
        self.url = url
        self.session: ClientSession | None = None
        self.tools: list = []

    async def connect(self):
        """Connect to the MCP shop and initialize the session."""
        print(f"Connecting to {self.url}...")
        return streamablehttp_client(self.url)

    async def list_tools(self, session: ClientSession) -> list:
        """List all available tools from the MCP server."""
        result = await session.list_tools()
        self.tools = result.tools
        return self.tools

    async def call_tool(self, session: ClientSession, name: str, arguments: dict = None):
        """Call a tool on the MCP server."""
        result = await session.call_tool(name, arguments or {})
        return result

    async def list_products(self, session: ClientSession) -> list:
        """List products from the shop using available tools."""
        # Look for product-related tools
        product_tools = [t for t in self.tools if 'product' in t.name.lower()]

        if product_tools:
            result = await self.call_tool(session, product_tools[0].name)
            return self._parse_content(result.content)

        return []

    async def place_order(self, session: ClientSession, order_data: dict):
        """Place an order using the MCP shop tools."""
        # Look for order-related tools
        order_tools = [t for t in self.tools if any(
            word in t.name.lower() for word in ['order', 'purchase', 'buy', 'checkout']
        )]

        if order_tools:
            result = await self.call_tool(session, order_tools[0].name, order_data)
            return self._parse_content(result.content)

        raise ValueError("No order tool found on the MCP server")

    def _parse_content(self, content) -> any:
        """Parse MCP tool response content."""
        if not content:
            return None

        for item in content:
            if item.type == 'text':
                try:
                    return json.loads(item.text)
                except json.JSONDecodeError:
                    return item.text

        return content


async def main():
    parser = argparse.ArgumentParser(description='MCP Shop Client')
    parser.add_argument('--list-tools', action='store_true', help='List available tools')
    parser.add_argument('--list-products', action='store_true', help='List available products')
    parser.add_argument('--order', action='store_true', help='Place a test order')
    parser.add_argument('--url', default=MCP_SHOP_URL, help='MCP server URL')
    args = parser.parse_args()

    client = MCPShopClient(args.url)

    try:
        async with streamablehttp_client(args.url) as (read_stream, write_stream, _):
            async with ClientSession(read_stream, write_stream) as session:
                # Initialize the session
                await session.initialize()
                print("Connected and initialized!")

                # List tools
                tools = await client.list_tools(session)
                print(f"\nFound {len(tools)} tools:")

                if args.list_tools or not (args.list_products or args.order):
                    for tool in tools:
                        print(f"\n  Tool: {tool.name}")
                        print(f"    Description: {tool.description}")
                        if tool.inputSchema:
                            print(f"    Input Schema: {json.dumps(tool.inputSchema, indent=6)}")

                if args.list_products:
                    print("\nListing products...")
                    products = await client.list_products(session)
                    print(f"Products: {json.dumps(products, indent=2)}")

                if args.order:
                    print("\nPlacing test order...")
                    order_data = {
                        "product_id": "mcp-shirt-1",
                        "size": "M",
                        "quantity": 1,
                        "customer_name": "Test User",
                        "customer_email": "test@example.com",
                        "shipping_address": "123 Test St, Test City"
                    }
                    try:
                        result = await client.place_order(session, order_data)
                        print(f"Order result: {json.dumps(result, indent=2)}")
                    except ValueError as e:
                        print(f"Could not place order: {e}")

    except Exception as e:
        print(f"Error: {e}")
        print("\nNote: Make sure mcp.shop is accessible from your network.")
        return 1

    return 0


if __name__ == "__main__":
    exit(asyncio.run(main()))
