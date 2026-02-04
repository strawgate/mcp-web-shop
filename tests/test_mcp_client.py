"""Tests for the MCP Shop client."""
import pytest
from unittest.mock import AsyncMock, MagicMock, patch
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from mcp_client import MCPShopClient


class TestMCPShopClient:
    """Test suite for MCPShopClient."""

    def test_client_initialization(self):
        """Test that client initializes with correct URL."""
        client = MCPShopClient()
        assert client.url == "https://mcp.shop/sse"

    def test_client_custom_url(self):
        """Test that client accepts custom URL."""
        custom_url = "https://custom.mcp.shop/sse"
        client = MCPShopClient(url=custom_url)
        assert client.url == custom_url

    def test_parse_content_text(self):
        """Test parsing text content from MCP response."""
        client = MCPShopClient()

        mock_content = [MagicMock(type='text', text='{"product": "shirt"}')]
        result = client._parse_content(mock_content)
        assert result == {"product": "shirt"}

    def test_parse_content_plain_text(self):
        """Test parsing plain text content."""
        client = MCPShopClient()

        mock_content = [MagicMock(type='text', text='Hello World')]
        result = client._parse_content(mock_content)
        assert result == "Hello World"

    def test_parse_content_empty(self):
        """Test parsing empty content."""
        client = MCPShopClient()
        assert client._parse_content(None) is None
        assert client._parse_content([]) is None


class MockTool:
    """Simple mock for MCP tools."""
    def __init__(self, name: str, description: str):
        self.name = name
        self.description = description


class TestMCPShopClientTools:
    """Test tool discovery and filtering."""

    def test_find_product_tools(self):
        """Test finding product-related tools."""
        client = MCPShopClient()
        client.tools = [
            MockTool(name='list_products', description='List all products'),
            MockTool(name='get_order', description='Get order details'),
            MockTool(name='product_details', description='Get product details'),
        ]

        product_tools = [t for t in client.tools if 'product' in t.name.lower()]
        assert len(product_tools) == 2

    def test_find_order_tools(self):
        """Test finding order-related tools."""
        client = MCPShopClient()
        client.tools = [
            MockTool(name='list_products', description='List all products'),
            MockTool(name='create_order', description='Create an order'),
            MockTool(name='purchase_item', description='Purchase item'),
        ]

        order_tools = [t for t in client.tools if any(
            word in t.name.lower() for word in ['order', 'purchase', 'buy', 'checkout']
        )]
        assert len(order_tools) == 2


@pytest.mark.asyncio
class TestMCPShopClientAsync:
    """Async tests for MCP Shop client."""

    async def test_list_tools_mock(self):
        """Test listing tools with mocked session."""
        client = MCPShopClient()

        mock_session = AsyncMock()
        mock_tools = [
            MagicMock(name='tool1', description='Tool 1'),
            MagicMock(name='tool2', description='Tool 2'),
        ]
        mock_session.list_tools.return_value = MagicMock(tools=mock_tools)

        tools = await client.list_tools(mock_session)
        assert len(tools) == 2
        assert client.tools == mock_tools

    async def test_call_tool_mock(self):
        """Test calling a tool with mocked session."""
        client = MCPShopClient()

        mock_session = AsyncMock()
        mock_session.call_tool.return_value = MagicMock(
            content=[MagicMock(type='text', text='{"result": "success"}')]
        )

        result = await client.call_tool(mock_session, 'test_tool', {'arg': 'value'})
        mock_session.call_tool.assert_called_once_with('test_tool', {'arg': 'value'})
        assert result.content[0].text == '{"result": "success"}'


class TestFrontendIntegration:
    """Tests for frontend HTML file."""

    def test_html_file_exists(self):
        """Test that the HTML file exists."""
        html_path = os.path.join(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
            'docs', 'index.html'
        )
        assert os.path.exists(html_path)

    def test_html_contains_alpine(self):
        """Test that HTML includes Alpine.js."""
        html_path = os.path.join(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
            'docs', 'index.html'
        )
        with open(html_path, 'r') as f:
            content = f.read()
        assert 'alpinejs' in content.lower()

    def test_html_contains_mcp_endpoint(self):
        """Test that HTML includes the MCP endpoint."""
        html_path = os.path.join(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
            'docs', 'index.html'
        )
        with open(html_path, 'r') as f:
            content = f.read()
        assert 'mcp.shop' in content

    def test_html_contains_order_form(self):
        """Test that HTML includes order form elements."""
        html_path = os.path.join(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
            'docs', 'index.html'
        )
        with open(html_path, 'r') as f:
            content = f.read()
        assert 'quantity' in content.lower()
        assert 'size' in content.lower()
        assert 'order' in content.lower()
