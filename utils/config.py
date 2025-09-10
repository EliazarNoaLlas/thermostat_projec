# Configuración del sistema

# 🔑 API Key de OpenWeather (regístrate gratis en https://openweathermap.org/api)
API_KEY = "13780c051a516d9861bd44a35e3e4f77"

# Ciudad a consultar
CIUDAD = "Trujillo,PE"

# utils/config.py

"""
Módulo de configuración global de la aplicación
"""

APP_CONFIG = {

    # ⚙️ Intervalo de actualización en segundos (ejemplo: 600 = 10 min)
    "UPDATE_INTERVAL": 600,

    # 🌡️ Rango de temperatura objetivo (para el termostato)
    "TEMP_MIN": 20.0,
    "TEMP_MAX": 25.0,

    # 🎨 Configuración visual
    "THEME": "dark",  # opciones: "dark", "light"
    "WINDOW_TITLE": "🌡️ Termostato IoT - Simulador",
}
