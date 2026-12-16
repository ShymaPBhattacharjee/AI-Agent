
from mcp_client import (
    connect,
    disconnect,
    discover_tools,
    execute_tool
)


async def create_tool_registry(servers):
    """
    Connect to multiple MCP servers
    and create a unified tool registry.
    """

    clients = []
    tool_registry = {}

    try:
        for server in servers:

            # Connect to MCP server
            client = await connect(server)

            clients.append(client)

            # Discover tools
            tools = await discover_tools(client)

            print(
                f"Discovered {len(tools)} tools from {server}"
            )

            # Register every discovered tool
            for tool in tools:

                tool_name = tool.name

                if tool_name in tool_registry:
                    raise ValueError(
                        f"Duplicate tool name: {tool_name}"
                    )

                tool_registry[tool_name] = {
                    "client": client,
                    "server": server
                }

        return clients, tool_registry

    except Exception:
        await close_servers(clients)
        raise


async def run_tool(tool_registry, tool_name, arguments=None):
    """
    Find the correct MCP server
    and execute the requested tool.
    """

    entry = tool_registry.get(tool_name)

    if entry is None:
        raise ValueError(
            f"Unknown tool: {tool_name}"
        )

    client = entry["client"]

    print(
        f"\nExecuting '{tool_name}' "
        f"on {entry['server']}"
    )

    result = await execute_tool(
        client,
        tool_name,
        arguments
    )

    return result


async def close_servers(clients):
    """Disconnect all connected MCP servers."""

    for client in reversed(clients):

        try:
            await disconnect(client)

            print("MCP server disconnected.")

        except Exception as error:
            print(
                f"Error disconnecting MCP server: {error}"
            )
