
from pathlib import Path

from fastmcp import Client


SERVER_PATH = Path(__file__).resolve().parent / "server.py"


async def connect():

    client = Client(SERVER_PATH)

    await client.__aenter__()

    print("\n[MCP] Connected successfully.")

    return client


async def disconnect(client):

    if client is not None:

        await client.__aexit__(
            None,
            None,
            None
        )

        print("[MCP] Disconnected successfully.")


async def discover_tools(client):

    tools = await client.list_tools()

    print(
        f"[MCP] Discovered {len(tools)} tools."
    )

    return tools


async def execute_tool(client, action):

    tool_name = action.get("tool_name")

    arguments = action.get("arguments", {})

    if not tool_name:

        raise ValueError(
            "MCP tool name is missing."
        )

    if not isinstance(arguments, dict):

        raise ValueError(
            "MCP tool arguments must be a dictionary."
        )

    result = await client.call_tool(

        tool_name,

        arguments

    )

    # Check MCP execution errors
    if getattr(result, "isError", False):

        error_message = "\n".join(

            item.text

            for item in result.content

            if hasattr(item, "text")

        )

        raise RuntimeError(
            error_message or "MCP tool execution failed."
        )

    # Extract readable output
    if hasattr(result, "content"):

        output = []

        for item in result.content:

            if hasattr(item, "text"):

                output.append(item.text)

        if output:

            return "\n".join(output)

    # Handle structured content
    structured_content = getattr(
        result,
        "structuredContent",
        None
    )

    if structured_content is not None:

        return str(structured_content)

    return str(result)
