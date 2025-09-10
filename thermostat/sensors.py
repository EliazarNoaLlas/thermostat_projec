# thermostat/sensors.py
"""
Sensores simulados para el termostato
Incluye APIs reales y sensores virtuales tipo Arduino
"""

import requests
import openmeteo_requests
import pandas as pd
import requests_cache
from retry_requests import retry
import random
import time
import math
from utils.config import API_KEY, CIUDAD
from thermostat.state import state
from loguru import logger


class SensorLM35:
    """Simulación del sensor de temperatura LM35"""

    def __init__(self):
        self.temperatura_base = 22.0
        self.ruido_max = 0.3  # Ruido del sensor
        self.ultimo_valor = self.temperatura_base

    def leer_temperatura(self) -> float:
        """Simula la lectura de temperatura con variaciones realistas"""
        # Simular deriva natural de temperatura
        deriva = random.uniform(-0.1, 0.1)
        ruido = random.uniform(-self.ruido_max, self.ruido_max)

        # Aplicar inercia térmica
        nuevo_valor = self.ultimo_valor + deriva + ruido

        # Limitar valores realistas
        nuevo_valor = max(10.0, min(40.0, nuevo_valor))

        self.ultimo_valor = nuevo_valor
        return round(nuevo_valor, 1)


class SensorDHT22:
    """Simulación del sensor de temperatura y humedad DHT22"""

    def __init__(self):
        self.temperatura_base = 22.0
        self.humedad_base = 60.0

    def leer_datos(self) -> tuple[float, float]:
        """Retorna (temperatura, humedad)"""
        # Temperatura con pequeña variación
        temp = self.temperatura_base + random.uniform(-0.5, 0.5)

        # Humedad inversamente correlacionada con temperatura
        humedad_variacion = -(temp - 22.0) * 2 + random.uniform(-5, 5)
        humedad = max(30, min(90, self.humedad_base + humedad_variacion))

        return round(temp, 1), round(humedad, 1)


# Instancias de sensores simulados
sensor_lm35 = SensorLM35()
sensor_dht22 = SensorDHT22()


def get_temp_openweather() -> float:
    """Obtiene temperatura desde OpenWeather API"""
    try:
        base_url = "http://api.openweathermap.org/data/2.5/weather"
        params = {
            "q": CIUDAD,
            "appid": API_KEY,
            "units": "metric"
        }

        response = requests.get(base_url, params=params, timeout=10)
        response.raise_for_status()

        data = response.json()
        temperatura = float(data["main"]["temp"])

        logger.info(f"Temperatura OpenWeather: {temperatura}°C")
        return temperatura

    except Exception as e:
        logger.error(f"Error OpenWeather API: {e}")
        state.api_error_count += 1
        raise


def get_temp_openmeteo() -> float:
    """Obtiene temperatura desde Open-Meteo API (gratis)"""
    try:
        cache_session = requests_cache.CachedSession(".cache", expire_after=3600)
        retry_session = retry(cache_session, retries=3, backoff_factor=0.2)
        client = openmeteo_requests.Client(session=retry_session)

        url = "https://api.open-meteo.com/v1/forecast"
        params = {
            "latitude": -8.11599,  # Trujillo, PE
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

        temperatura = float(df.iloc[0]["temperature_2m"])  # Temperatura actual
        logger.info(f"Temperatura Open-Meteo: {temperatura}°C")
        return temperatura

    except Exception as e:
        logger.error(f"Error Open-Meteo API: {e}")
        state.api_error_count += 1
        raise


def get_temp_simulado() -> float:
    """Temperatura simulada con variaciones realistas"""
    # Simular ciclo de temperatura diario
    hora_actual = time.localtime().tm_hour

    # Temperatura base según hora del día
    temp_base = 18 + 8 * math.sin((hora_actual - 6) * math.pi / 12)

    # Añadir variación aleatoria
    variacion = random.uniform(-2, 2)

    # Influencia del sistema de calefacción/ventilación
    if state.calefactor_activo:
        temp_base += random.uniform(0.5, 1.5)
    elif state.ventilacion_activa:
        temp_base -= random.uniform(0.5, 1.0)

    temperatura = max(10, min(35, temp_base + variacion))
    return round(temperatura, 1)


def obtener_temperatura() -> float:
    """
    Obtiene temperatura según la fuente configurada
    1 = OpenWeather, 2 = Open-Meteo, 3 = Simulado
    """
    try:
        if state.usar_api == 1:
            return get_temp_openweather()
        elif state.usar_api == 2:
            return get_temp_openmeteo()
        else:  # API 3 = Simulado
            return get_temp_simulado()

    except Exception as e:
        logger.warning(f"Fallo API, usando simulación: {e}")
        return get_temp_simulado()


def obtener_humedad() -> float:
    """Obtiene humedad del sensor DHT22 simulado"""
    _, humedad = sensor_dht22.leer_datos()
    return humedad


def test_sensores():
    """Prueba todos los sensores disponibles"""
    print("🧪 Probando sensores...")

    # Sensor LM35
    temp_lm35 = sensor_lm35.leer_temperatura()
    print(f"LM35: {temp_lm35}°C")

    # Sensor DHT22
    temp_dht, hum_dht = sensor_dht22.leer_datos()
    print(f"DHT22: {temp_dht}°C, {hum_dht}%")

    # APIs
    for api_num, api_name in [(1, "OpenWeather"), (2, "Open-Meteo"), (3, "Simulado")]:
        state.usar_api = api_num
        try:
            temp = obtener_temperatura()
            print(f"{api_name}: {temp}°C ✓")
        except:
            print(f"{api_name}: Error ✗")


if __name__ == "__main__":
    test_sensores()