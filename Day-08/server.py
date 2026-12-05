from datetime import datetime
from fastmcp import FastMCP
import random

mcp = FastMCP(
    "Time Server"
)

@mcp.tool()

def current_time():

    """ Return the current data and time
    """
    return datetime.now().strftime(
        "%d-%m-%Y %H: %M: %S"
    )

@mcp.tool()

def roll_dice():

    """ Roll a six-sided dice """
    return random.randint(1,6)

import secrets
import string

@mcp.tool()

def generate_password(length: int = 12):

    """ Generate a secure password """

    albhabet = (
        string.ascii_letters + string.digits + string.punctuation
    )

    return "".join(
        secrets.choice(albhabet)
        for _ in range(length)
    )


if __name__ == "__main__":
    print("Starting mcp server...")

    mcp.run()