from fastmcp import FastMCP

mcp = FastMCP("Weather Server")

@mcp.tool()
def get_weather(city: str):
    
    """
    Return weather information for a city.
    """
    weather_data = {
        "Delhi": "Sunny, 32℃",
        "Paris": "Cloudy, 9℃",
        "Sydney": "Rainy, 29℃",
        "London": "Partly Cloudy, 15℃"
    }
    
    return weather_data.get(
        city,
        "Weather data not available"
    )
    
if __name__ == "__main__":
    print("Starting weather MCP Server")
    
    mcp.run(
        transport = "http",
        host = "127.0.0.1",
        port = 8000
    )
    