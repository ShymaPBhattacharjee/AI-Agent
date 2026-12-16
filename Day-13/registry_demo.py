
import asyncio

from mcp_manager import (
    create_tool_registry,
    close_servers,
    run_tool
)


async def main():

    servers = [
        "time-mcp-server/server.py",
        "weather-mcp-server/server.py"
    ]

    clients, tool_registry = await create_tool_registry(
        servers
    )

    try:

        # Display all registered tools
        print("\nAvailable Tools")
        print("---------------------")

        for tool_name, entry in tool_registry.items():

            print(
                f"{tool_name} "
                f"-> {entry['server']}"
            )

        # Execute weather tool
        result = await run_tool(
            tool_registry,
            "get_weather",
            {"city": "Delhi"}
        )

        print("\nTool Result:")
        print(result)

        # Execute time tool
        time_result = await run_tool(
            tool_registry,
            "current_time"
        )

        print("\nTime Result:")
        print(time_result)

    finally:

        await close_servers(clients)


if __name__ == "__main__":
    asyncio.run(main())
