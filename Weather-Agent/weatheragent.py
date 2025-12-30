import os
import requests
from dotenv import load_dotenv
from fastmcp import FastMCP

load_dotenv()

#Create FastMCP server
mcp = FastMCP("Weather Agent", "Gets weather information for a specified location.")

@mcp.tool()
def get_weather(location: str) -> str:
    """Fetches weather information for a specified location using OpenWeatherMap API."""
    api_key = os.getenv('OPENWEATHER_API_KEY')
    if not api_key:
        return "API key not found. Please set the OPENWEATHER_API_KEY environment variable."    
    url = f"http://api.openweathermap.org/data/2.5/weather?q={location}&appid={api_key}&units=metric"
    response = requests.get(url)
    if response.status_code == 200:
        data = response.json()
        weather_desc = data['weather'][0]['description']
        temp = data['main']['temp']
        humidity = data['main']['humidity']
        return f"Weather in {location}: {weather_desc}, Temperature: {temp}°C, Humidity: {humidity}%"
    else:
        return f"Could not retrieve weather data for {location}. Please check the location name."
