import requests
import openmeteo_requests
import pandas as pd
import requests_cache
from retry_requests import retry
from utils.config import API_KEY, ciudad


def get_temp_openweather():
    """Obtiene temperatura actual desde OpenWeather"""
    base_url = "http://api.openweathermap.org/data/2.5/weather"
    params = {"q": ciudad, "appid": API_KEY, "units": "metric"}
    response = requests.get(base_url, params=params, timeout=10)
    data = response.json()
    return data["main"]["temp"]


def get_temp_openmeteo():
    """Obtiene temperatura horaria desde Open-Meteo"""
    cache_session = requests_cache.CachedSession(".cache", expire_after=3600)
    retry_session = retry(cache_session, retries=5, backoff_factor=0.2)
    client = openmeteo_requests.Client(session=retry_session)

    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": -8.11599,
        "longitude": -79.02998,
        "hourly": "temperature_2m",
    }
    responses = client.weather_api(url, params=params)
    response = responses[0]
    hourly = response.Hourly()
    temps = hourly.Variables(0).ValuesAsNumpy()

    df = pd.DataFrame({
        "date": pd.date_range(
            start=pd.to_datetime(hourly.Time(), unit="s", utc=True),
            end=pd.to_datetime(hourly.TimeEnd(), unit="s", utc=True),
            freq=pd.Timedelta(seconds=hourly.Interval()),
            inclusive="left",
        ),
        "temperature_2m": temps,
    })

    return float(df.iloc[-1]["temperature_2m"])
