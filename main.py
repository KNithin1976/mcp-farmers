import os
import asyncio
import httpx
from typing import Optional
from mcp.server.fastmcp import FastMCP
from dotenv import load_dotenv

# Load environment variables (API keys)
load_dotenv()

# Initialize FastMCP Server
mcp = FastMCP("AgriDataConnect")

# --- API Configuration (Replace with real keys in .env) ---
OPENWEATHER_API_KEY = os.getenv("OPENWEATHER_API_KEY")


# For market prices, we'll use a mock or a search-based tool
# In a production app, you'd use a specific API like USDA or Agmarknet

@mcp.tool()
async def get_market_prices(crop: str, location: str) -> str:
    """
    Fetch the latest market prices for a specific crop and location.
    """
    # Placeholder for actual API call to a market database
    # Example: USDA API or AgMarket APIs
    return f"Latest report for {crop} in {location}: $450/ton (Up 2% from last week). High demand in regional markets."


@mcp.tool()
async def get_climate_forecast(lat: float, lon: float) -> dict:
    """
    Fetch a 5-day farming weather forecast for specific coordinates.
    """
    if not OPENWEATHER_API_KEY:
        return {"error": "Weather API key not configured."}

    url = f"https://api.openweathermap.org/data/2.5/forecast?lat={lat}&lon={lon}&appid={OPENWEATHER_API_KEY}&units=metric"

    async with httpx.AsyncClient() as client:
        response = await client.get(url)
        data = response.json()

        # Simplify data for the LLM
        forecast = []
        for entry in data.get('list', [])[:5]:  # Next 5 data points
            forecast.append({
                "time": entry['dt_txt'],
                "temp": entry['main']['temp'],
                "condition": entry['weather'][0]['description'],
                "humidity": entry['main']['humidity']
            })
        return {"location": data.get('city', {}).get('name'), "forecast": forecast}


@mcp.tool()
async def get_farming_report(region: str) -> str:
    """
    Generates a localized farming report including soil health insights and pest warnings.
    """
    # This tool could aggregate data from multiple sources
    reports = {
        "midwest": "Soil moisture is optimal. Warning: High risk of corn borer in southern sectors. Suggested planting: Soybeans.",
        "california": "Drought conditions persisting. Recommend drip irrigation optimization. High yields expected for almonds.",
        "default": "General growing conditions stable. Ensure nitrogen levels are checked before next rain cycle."
    }
    return reports.get(region.lower(), reports["default"])


if __name__ == "__main__":
    mcp.run(transport='stdio')