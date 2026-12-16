
from pathlib import Path
from fastmcp import Client


async def connect(server):
    """Connect to an MCP server."""

    server_path = Path(server)

    if not server_path.exists():
        raise FileNotFoundError(
            f"MCP server file not found: {server_path.resolve()}"
        )

    client = Client(server_path)

    await client.__aenter__()

    print(f"Connected to: {server_path}")

    return client


async def disconnect(client):
    """Disconnect from an MCP server."""

    await client.__aexit__(None, None, None)


async def discover_tools(client):
    """Retrieve all tools from an MCP server."""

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
