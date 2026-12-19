
import sys
from pathlib import Path
from fastmcp import Client
from fastmcp.client.transports import StdioTransport


async def connect(server):
    """Connect to either a local STDIO or HTTP MCP server."""

    # HTTP MCP server
    if server.startswith(("http://", "https://")):

        client = Client(server)

        await client.__aenter__()

        print(f"Connected to HTTP server: {server}")

        return client

    # Local STDIO MCP server
    server_path = Path(server).resolve()

    if not server_path.exists():
        raise FileNotFoundError(
            f"MCP server file not found: {server_path}"
        )

    transport = StdioTransport(
        command=sys.executable,
        args=[str(server_path)]
    )

    client = Client(transport)

    await client.__aenter__()

    print(f"Connected to STDIO server: {server_path}")

    return client


async def disconnect(client):
    """Disconnect from an MCP server."""

    await client.__aexit__(None, None, None)


async def discover_tools(client):
    """Discover tools from an MCP server."""

    return await client.list_tools()


async def execute_tool(client, tool_name, arguments=None):
    """Execute a tool on an MCP server."""

    if arguments is None:
        arguments = {}

    result = await client.call_tool(
        tool_name,
        arguments
    )

    return result
