import json
from datetime import datetime, timedelta, timezone
from urllib.parse import urlencode
from urllib.request import urlopen

API = "https://api.open-meteo.com/v1/forecast"
HOUR = timedelta(hours=1)
MAX_RAIN = 40
MIN_TEMP = 35
MAX_TEMP = 95

def fetch_forecast(lat, lon, days):
    query = urlencode({
        "latitude": lat,
        "longitude": lon,
        "hourly": "precipitation_probability,temperature_2m",
        "temperature_unit": "fahrenheit",
        "timezone": "auto",
        "forecast_days": min(max(days, 1), 16),
    })
    try:
        with urlopen(f"{API}?{query}", timeout=10) as response:
            data = json.load(response)
        tz = timezone(timedelta(seconds=data["utc_offset_seconds"]))
        hourly = data["hourly"]
        rows = zip(hourly["time"], hourly["precipitation_probability"], hourly["temperature_2m"])
        return {
            datetime.fromisoformat(stamp).replace(tzinfo=tz): (rain, temp)
            for stamp, rain, temp in rows
            if rain is not None and temp is not None
        }
    except (OSError, ValueError, KeyError):
        return None

def summarize(forecast, interval):
    hours = [v for h, v in forecast.items() if h < interval.end and h + HOUR > interval.start]
    if not hours:
        return None
    return max(r for r, _ in hours), sum(t for _, t in hours) / len(hours)

def is_good(forecast, interval):
    summary = summarize(forecast, interval)
    if summary is None:
        return True
    rain, temp = summary
    return rain < MAX_RAIN and MIN_TEMP <= temp <= MAX_TEMP