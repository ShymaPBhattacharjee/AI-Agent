
import asyncio
from mcp_client import *

async def main():

    client = await connect()

    try:
        tools = await discover_tools(client)

        print("\nAvailable Tools")
        print("---------------")

        for tool in tools:
            print(f"Tool Name: {tool.name}")
            print(f"Description: {tool.description}")
            print()

        print("Executing roll_dice...")

        result = await execute_tool(client, "roll_dice")

        print("Dice Result:", result.content[0].text)

    finally:
        await disconnect(client)


if __name__ == "__main__":
    asyncio.run(main())
