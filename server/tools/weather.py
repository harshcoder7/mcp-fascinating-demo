"""Weather simulation tool for MCP demo."""
import random
from datetime import datetime, timedelta
from typing import Dict, List

# Weather conditions with their characteristics
WEATHER_CONDITIONS = {
    "sunny": {"icon": "☀️", "temp_range": (20, 30), "humidity_range": (30, 50)},
    "partly_cloudy": {"icon": "⛅", "temp_range": (15, 25), "humidity_range": (40, 60)},
    "cloudy": {"icon": "☁️", "temp_range": (10, 20), "humidity_range": (50, 70)},
    "rainy": {"icon": "🌧️", "temp_range": (8, 18), "humidity_range": (70, 90)},
    "stormy": {"icon": "⛈️", "temp_range": (10, 20), "humidity_range": (80, 95)},
    "snowy": {"icon": "❄️", "temp_range": (-5, 5), "humidity_range": (60, 80)},
}

CITIES = {
    "london": {"base_temp": 15, "conditions_bias": ["cloudy", "rainy", "partly_cloudy"]},
    "new york": {"base_temp": 18, "conditions_bias": ["sunny", "partly_cloudy", "cloudy"]},
    "tokyo": {"base_temp": 20, "conditions_bias": ["sunny", "partly_cloudy", "rainy"]},
    "sydney": {"base_temp": 22, "conditions_bias": ["sunny", "partly_cloudy"]},
    "paris": {"base_temp": 16, "conditions_bias": ["cloudy", "rainy", "partly_cloudy"]},
    "moscow": {"base_temp": 5, "conditions_bias": ["snowy", "cloudy", "partly_cloudy"]},
    "dubai": {"base_temp": 35, "conditions_bias": ["sunny", "sunny", "partly_cloudy"]},
}


def simulate_weather(city: str, days: int = 3) -> Dict:
    """
    Generate realistic weather forecasts for a city.

    Args:
        city: City name (e.g., "London", "New York", "Tokyo")
        days: Number of days to forecast (1-7)

    Returns:
        Dictionary containing city info and daily forecasts
    """
    # Normalize city name
    city_lower = city.lower()

    # Use default city if not found
    if city_lower not in CITIES:
        city_lower = "london"
        city_info = CITIES[city_lower]
        city_display = city.title()
        note = f"City '{city}' not in database, showing data for London as example"
    else:
        city_info = CITIES[city_lower]
        city_display = city.title()
        note = None

    # Limit days to reasonable range
    days = max(1, min(days, 7))

    # Generate forecast
    forecast: List[Dict] = []
    current_date = datetime.now()

    for day_num in range(days):
        date = current_date + timedelta(days=day_num)

        # Select condition based on city bias
        condition = random.choice(city_info["conditions_bias"])
        weather_data = WEATHER_CONDITIONS[condition]

        # Generate temperature with city base and random variation
        temp_min, temp_max = weather_data["temp_range"]
        temperature = city_info["base_temp"] + random.randint(temp_min, temp_max) // 2

        # Generate humidity
        humid_min, humid_max = weather_data["humidity_range"]
        humidity = random.randint(humid_min, humid_max)

        # Wind speed
        wind_speed = random.randint(5, 30)

        # Precipitation chance
        precip_chance = {
            "sunny": random.randint(0, 10),
            "partly_cloudy": random.randint(10, 30),
            "cloudy": random.randint(20, 50),
            "rainy": random.randint(60, 90),
            "stormy": random.randint(80, 100),
            "snowy": random.randint(70, 95),
        }[condition]

        forecast.append({
            "date": date.strftime("%Y-%m-%d"),
            "day_of_week": date.strftime("%A"),
            "condition": condition.replace("_", " ").title(),
            "icon": weather_data["icon"],
            "temperature_c": temperature,
            "temperature_f": int(temperature * 9/5 + 32),
            "humidity_percent": humidity,
            "wind_speed_kmh": wind_speed,
            "wind_speed_mph": int(wind_speed * 0.621371),
            "precipitation_chance": precip_chance,
        })

    result = {
        "city": city_display,
        "country": "Various",
        "forecast_days": days,
        "generated_at": datetime.now().isoformat(),
        "forecast": forecast,
    }

    if note:
        result["note"] = note

    return result
