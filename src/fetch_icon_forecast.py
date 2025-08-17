# fetch_icon_dwd.py
import pandas as pd
import openmeteo_requests
import requests_cache
from retry_requests import retry
from pathlib import Path

# Baltic 1 location (approx.)
LAT, LON = 54.6139, 12.6667

def main():
    # Cache + retries
    cache_session = requests_cache.CachedSession('.cache', expire_after=3600)
    retry_session = retry(cache_session, retries=3, backoff_factor=0.2)
    client = openmeteo_requests.Client(session=retry_session)

    # Use the DWD ICON endpoint
    url = "https://api.open-meteo.com/v1/dwd-icon"
    params = {
        "latitude": LAT,
        "longitude": LON,
        "hourly": [
            "wind_speed_10m",
            "wind_speed_80m",
            "wind_speed_120m",
            "wind_direction_120m",
            "temperature_120m",
            "surface_pressure"
        ],
        "forecast_days": 4,          # up to 10 possible on this endpoint
        "timezone": "UTC",           # or "Europe/Berlin" if you prefer local time
        "wind_speed_unit": "ms",     # m/s is better for wind power work
        "cell_selection": "sea"      # prefer a sea grid-cell (offshore)
    }

    responses = client.weather_api(url, params=params)
    r = responses[0]
    hourly = r.Hourly()

    # Build a proper hourly time index
    time_index = pd.date_range(
        start=pd.to_datetime(hourly.Time(), unit="s", utc=True),
        end=pd.to_datetime(hourly.TimeEnd(), unit="s", utc=True),
        freq=pd.Timedelta(seconds=hourly.Interval()),
        inclusive="left"
    )

    df = pd.DataFrame({
        "time": time_index,
        "wind_speed_10m": hourly.Variables(0).ValuesAsNumpy(),
        "wind_speed_80m": hourly.Variables(1).ValuesAsNumpy(),
        "wind_speed_120m": hourly.Variables(2).ValuesAsNumpy(),
        "wind_direction_120m": hourly.Variables(3).ValuesAsNumpy(),
        "temperature_120m": hourly.Variables(4).ValuesAsNumpy(),
        "surface_pressure": hourly.Variables(5).ValuesAsNumpy()
    })

    out = Path("data/icon_dwd_hourly.csv")
    out.parent.mkdir(exist_ok=True)
    df.to_csv(out, index=False)
    print(f"Saved {len(df)} rows -> {out}")

if __name__ == "__main__":
    main()
