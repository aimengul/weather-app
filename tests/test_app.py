import unittest
from unittest.mock import Mock, patch

from app import WeatherLookupError, app, get_current_weather


class WeatherPageTests(unittest.TestCase):
    def setUp(self):
        app.config["TESTING"] = True
        self.client = app.test_client()

    def test_home_page_renders_search(self):
        response = self.client.get("/")

        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Search a city', response.data)

    def test_search_renders_current_weather(self):
        weather = {
            "city": "Oslo",
            "region": "Oslo County",
            "country": "Norway",
            "temperature": 12,
            "feels_like": 10,
            "humidity": 72,
            "wind_speed": 8,
            "precipitation": 0.0,
            "time": "2026-12-06T14:00",
            "description": "Partly cloudy",
            "short_description": "Partly cloudy",
            "icon": "⛅",
        }
        with patch("app.get_current_weather", return_value=weather):
            response = self.client.post("/", data={"city": "Oslo"})

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Oslo", response.data)
        self.assertIn(b"12", response.data)
        self.assertIn(b"Partly cloudy", response.data)

    def test_unknown_city_error_is_shown(self):
        with patch("app.get_current_weather", side_effect=WeatherLookupError("City not found.")):
            response = self.client.post("/", data={"city": "Nowhere"})

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"City not found.", response.data)

    def test_blank_city_is_rejected(self):
        response = self.client.post("/", data={"city": "  "})

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Enter a city", response.data)

    def test_weather_lookup_maps_api_responses(self):
        location_response = Mock()
        location_response.json.return_value = {
            "results": [{
                "name": "Oslo",
                "admin1": "Oslo County",
                "country": "Norway",
                "latitude": 59.91,
                "longitude": 10.75,
            }]
        }
        weather_response = Mock()
        weather_response.json.return_value = {
            "current": {
                "temperature_2m": 12.4,
                "relative_humidity_2m": 72,
                "apparent_temperature": 10.8,
                "is_day": 1,
                "precipitation": 0.0,
                "weather_code": 2,
                "wind_speed_10m": 8.2,
                "time": "2026-12-06T14:00",
            }
        }

        with patch("app.requests.get", side_effect=[location_response, weather_response]):
            result = get_current_weather("Oslo")

        self.assertEqual(result["temperature"], 12)
        self.assertEqual(result["description"], "Partly cloudy")
        self.assertEqual(result["icon"], "⛅")


if __name__ == "__main__":
    unittest.main()
