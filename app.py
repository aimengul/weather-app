from __future__ import annotations

import os

import requests
from flask import Flask, render_template, request

app = Flask(__name__)

GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
WEATHER_URL = "https://api.open-meteo.com/v1/forecast"
TIMEOUT_SECONDS = 8

WEATHER_CODES = {
    0: ("Clear sky", "☀️", "Clear skies"),
    1: ("Mainly clear", "🌤️", "Mostly clear"),
    2: ("Partly cloudy", "⛅", "Partly cloudy"),
    3: ("Overcast", "☁️", "Cloud cover"),
    45: ("Fog", "🌫️", "Low visibility"),
    48: ("Rime fog", "🌫️", "Low visibility"),
    51: ("Light drizzle", "🌦️", "Light drizzle"),
    53: ("Drizzle", "🌦️", "Drizzle"),
    55: ("Heavy drizzle", "🌧️", "Heavy drizzle"),
    56: ("Freezing drizzle", "🌧️", "Freezing drizzle"),
    57: ("Heavy freezing drizzle", "🌧️", "Freezing drizzle"),
    61: ("Light rain", "🌦️", "Light rain"),
    63: ("Rain", "🌧️", "Rain"),
    65: ("Heavy rain", "🌧️", "Heavy rain"),
    66: ("Freezing rain", "🌧️", "Freezing rain"),
    67: ("Heavy freezing rain", "🌧️", "Freezing rain"),
    71: ("Light snow", "🌨️", "Light snow"),
    73: ("Snow", "❄️", "Snowfall"),
    75: ("Heavy snow", "❄️", "Heavy snow"),
    77: ("Snow grains", "❄️", "Snow grains"),
    80: ("Rain showers", "🌦️", "Showers"),
    81: ("Rain showers", "🌧️", "Showers"),
    82: ("Heavy showers", "🌧️", "Heavy showers"),
    85: ("Snow showers", "🌨️", "Snow showers"),
    86: ("Heavy snow showers", "❄️", "Snow showers"),
    95: ("Thunderstorm", "⛈️", "Thunderstorm"),
    96: ("Thunderstorm with hail", "⛈️", "Thunderstorm and hail"),
    99: ("Thunderstorm with hail", "⛈️", "Thunderstorm and hail"),
}


class WeatherLookupError(Exception):
    """Raised when a city or its current weather cannot be retrieved."""


def get_current_weather(city: str) -> dict:
    try:
        location_response = requests.get(
            GEOCODING_URL,
            params={"name": city, "count": 1, "language": "en", "format": "json"},
            timeout=TIMEOUT_SECONDS,
        )
        location_response.raise_for_status()
        locations = location_response.json().get("results", [])
        if not locations:
            raise WeatherLookupError("We couldn't find that city. Check the spelling and try again.")

        location = locations[0]
        weather_response = requests.get(
            WEATHER_URL,
            params={
                "latitude": location["latitude"],
                "longitude": location["longitude"],
                "current": (
                    "temperature_2m,relative_humidity_2m,apparent_temperature,"
                    "is_day,precipitation,weather_code,wind_speed_10m"
                ),
                "timezone": "auto",
            },
            timeout=TIMEOUT_SECONDS,
        )
        weather_response.raise_for_status()
        current = weather_response.json()["current"]
    except WeatherLookupError:
        raise
    except (requests.RequestException, ValueError, KeyError, TypeError) as error:
        raise WeatherLookupError(
            "Weather data is temporarily unavailable. Please try again in a moment."
        ) from error

    code = current.get("weather_code", -1)
    description, icon, short_description = WEATHER_CODES.get(
        code, ("Conditions unavailable", "🌡️", "Current conditions")
    )
    if code in (0, 1) and not current.get("is_day", 1):
        icon = "🌙"

    return {
        "city": location["name"],
        "region": location.get("admin1", ""),
        "country": location.get("country", ""),
        "temperature": round(current["temperature_2m"]),
        "feels_like": round(current["apparent_temperature"]),
        "humidity": current["relative_humidity_2m"],
        "wind_speed": round(current["wind_speed_10m"]),
        "precipitation": current["precipitation"],
        "time": current["time"],
        "description": description,
        "short_description": short_description,
        "icon": icon,
    }


@app.route("/", methods=["GET", "POST"])
def index():
    city = request.form.get("city", "").strip() if request.method == "POST" else ""
    weather = None
    error = None

    if request.method == "POST":
        if not city:
            error = "Enter a city to see its weather."
        else:
            try:
                weather = get_current_weather(city)
            except WeatherLookupError as lookup_error:
                error = str(lookup_error)

    return render_template("index.html", city=city, weather=weather, error=error)


if __name__ == "__main__":
    app.run(debug=os.getenv("FLASK_DEBUG") == "1")
