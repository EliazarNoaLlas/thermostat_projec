import time
from thermostat.sensors import get_temp_openweather, get_temp_openmeteo
from thermostat.state import State


def run_thermostat(callback=None):
    """Bucle principal del termostato"""
    while State.running:
        try:
            if State.usar_api == 1:
                temp = get_temp_openweather()
            else:
                temp = get_temp_openmeteo()
        except Exception as e:
            if callback:
                callback(None, f"⚠️ Error obteniendo temperatura: {e}")
            time.sleep(5)
            continue

        # Control del sistema
        if temp < State.temp_ideal:
            State.ventilacion = False
            State.calefactor = True
            estado = "🔥 Calefactor encendido"
        elif temp > State.temp_ideal:
            State.calefactor = False
            State.ventilacion = True
            estado = "💨 Ventilación encendida"
        else:
            State.calefactor = State.ventilacion = False
            estado = "✅ Temperatura ideal"

        # Notificar a la GUI
        if callback:
            callback(temp, estado)

        time.sleep(5)
