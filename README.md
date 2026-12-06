# Weather, Now

## Bio

A small Flask weather app for checking current conditions by city. Enter a city to see its temperature, feels-like temperature, humidity, wind speed, precipitation, and a weather icon. City names are resolved with the Open-Meteo Geocoding API, and current conditions come from the Open-Meteo Forecast API.

## Quickstart

Requires Python 3.10 or later and an internet connection.

1. Clone the repository and move into the project directory.
2. Create and activate a virtual environment:

   **macOS / Linux**
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

   **Windows PowerShell**
   ```powershell
   py -m venv .venv
   .venv\Scripts\Activate.ps1
   ```

3. Install dependencies:
   ```bash
   python -m pip install -r requirements.txt
   ```
4. Start the app:
   ```bash
   python app.py
   ```
5. Open [http://127.0.0.1:5000](http://127.0.0.1:5000) and search for a city.

## Tests

Run the test suite from the repository root:

```bash
python -m unittest discover -s tests
```

The tests cover the search page, successful and invalid searches, and mapping API responses to the displayed weather. API responses are mocked, so the test suite does not require network access.

## Environment Variables

| Variable | Description | Default |
| --- | --- | --- |
| `FLASK_DEBUG` | Set to `1` to enable Flask debug mode when running `python app.py`. | Debug mode off |

For example, on macOS or Linux:

```bash
FLASK_DEBUG=1 python app.py
```

## Notes

- Open-Meteo is used without an API key. The app needs an internet connection to look up cities and retrieve weather.
- The search uses the first geocoding result for a city name. If a location is ambiguous, try including a more specific city name.
- Temperatures are shown in Celsius and wind speed in km/h. The displayed time is the location's local time.
- External API requests have an 8-second timeout; unavailable services and unknown cities are shown as in-page errors.
- This project runs Flask's development server for local use. Use a production WSGI server and appropriate deployment configuration before hosting it publicly.
