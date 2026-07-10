import requests
from typing import Dict, Any, Optional

# WMO Weather Interpretation Codes (WMOCodes) to descriptions and icons
# Reference: https://open-meteo.com/en/docs
WEATHER_CODE_MAP: Dict[int, Dict[str, str]] = {
    0: {"desc": "Clear sky", "emoji": "☀️"},
    1: {"desc": "Mainly clear", "emoji": "🌤️"},
    2: {"desc": "Partly cloudy", "emoji": "⛅"},
    3: {"desc": "Overcast", "emoji": "☁️"},
    45: {"desc": "Foggy", "emoji": "🌫️"},
    48: {"desc": "Depositing rime fog", "emoji": "🌫️"},
    51: {"desc": "Light drizzle", "emoji": "🌧️"},
    53: {"desc": "Moderate drizzle", "emoji": "🌧️"},
    55: {"desc": "Dense drizzle", "emoji": "🌧️"},
    56: {"desc": "Light freezing drizzle", "emoji": "❄️🌧️"},
    57: {"desc": "Dense freezing drizzle", "emoji": "❄️🌧️"},
    61: {"desc": "Slight rain", "emoji": "🌦️"},
    63: {"desc": "Moderate rain", "emoji": "🌧️"},
    65: {"desc": "Heavy rain", "emoji": "🌧️🌧️"},
    66: {"desc": "Light freezing rain", "emoji": "❄️🌧️"},
    67: {"desc": "Heavy freezing rain", "emoji": "❄️🌧️"},
    71: {"desc": "Slight snow fall", "emoji": "🌨️"},
    73: {"desc": "Moderate snow fall", "emoji": "❄️"},
    75: {"desc": "Heavy snow fall", "emoji": "❄️❄️"},
    77: {"desc": "Snow grains", "emoji": "❄️"},
    80: {"desc": "Slight rain showers", "emoji": "🌦️"},
    81: {"desc": "Moderate rain showers", "emoji": "🌧️"},
    82: {"desc": "Violent rain showers", "emoji": "⛈️"},
    85: {"desc": "Slight snow showers", "emoji": "🌨️"},
    86: {"desc": "Heavy snow showers", "emoji": "❄️❄️"},
    95: {"desc": "Thunderstorm", "emoji": "⛈️"},
    96: {"desc": "Thunderstorm with slight hail", "emoji": "⛈️❄️"},
    99: {"desc": "Thunderstorm with heavy hail", "emoji": "⛈️❄️"},
}

def get_coordinates(city: str) -> Optional[tuple[float, float]]:
    """
    Get latitude and longitude for a city using Nominatim Geocoding API.
    
    Args:
        city: Name of the city to look up.
        
    Returns:
        A tuple of (latitude, longitude) or None if request fails or city not found.
    """
    if not city.strip():
        return None
        
    url = f"https://nominatim.openstreetmap.org/search?q={city}&format=json&limit=1"
    headers = {
        "User-Agent": "ai-travel-planner-mvp/1.0 (vijet.gemini.antigravity)"
    }
    
    try:
        response = requests.get(url, headers=headers, timeout=5)
        response.raise_for_status()
        data = response.json()
        
        if data:
            lat = float(data[0]["lat"])
            lon = float(data[0]["lon"])
            return lat, lon
    except Exception as e:
        # Log error or print in debug context; returning None handles failure gracefully
        print(f"Error fetching coordinates for {city}: {e}")
        
    return None

def get_current_weather(city: str) -> Dict[str, Any]:
    """
    Fetches the current weather for a city.
    
    Args:
        city: Name of the city to look up.
        
    Returns:
        A dictionary containing temperature, windspeed, description, emoji, and status.
    """
    fallback_data = {
        "temperature": 22.0,
        "windspeed": 10.0,
        "description": "Information Unavailable (Fallback)",
        "emoji": "🌡️",
        "success": False,
        "error_message": ""
    }
    
    try:
        coords = get_coordinates(city)
        if not coords:
            fallback_data["error_message"] = f"Could not resolve location for '{city}'."
            return fallback_data
            
        lat, lon = coords
        weather_url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current_weather=true"
        
        response = requests.get(weather_url, timeout=5)
        response.raise_for_status()
        weather_data = response.json()
        
        if "current_weather" in weather_data:
            current = weather_data["current_weather"]
            temp = current.get("temperature", 20.0)
            wind = current.get("windspeed", 5.0)
            code = int(current.get("weathercode", 0))
            
            code_info = WEATHER_CODE_MAP.get(code, {"desc": "Unknown", "emoji": "❓"})
            
            return {
                "temperature": temp,
                "windspeed": wind,
                "description": code_info["desc"],
                "emoji": code_info["emoji"],
                "success": True,
                "error_message": ""
            }
            
        fallback_data["error_message"] = "Weather data format was unexpected."
    except Exception as e:
        fallback_data["error_message"] = f"Failed to connect to weather service: {str(e)}"
        
    return fallback_data
