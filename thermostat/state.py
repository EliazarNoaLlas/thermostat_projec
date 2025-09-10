# thermostat/state.py
"""
Estados globales del termostato inteligente
Simula el estado interno de un Arduino
"""

from dataclasses import dataclass
from typing import Optional
import time


@dataclass
class SystemState:
    """Estado completo del sistema de termostato"""

    # 🔧 Control principal
    running: bool = False
    temperatura_actual: Optional[float] = None
    temperatura_objetivo: float = 22.0
    tolerancia: float = 0.5

    # 🌡️ Sensores simulados
    sensor_temperatura_activo: bool = True
    sensor_humedad_activo: bool = True
    humedad_actual: Optional[float] = None

    # 🔄 Actuadores
    calefactor_activo: bool = False
    ventilacion_activa: bool = False
    relay_calefactor: bool = False
    relay_ventilacion: bool = False

    # 💡 Indicadores LED
    led_estado: str = "apagado"  # "calefactor", "ventilacion", "optimo", "apagado"
    led_color: str = "#444444"

    # 🔔 Alertas
    buzzer_activo: bool = False
    alerta_temperatura_extrema: bool = False
    temp_min_alerta: float = 15.0
    temp_max_alerta: float = 30.0

    # 📊 Display LCD simulado
    lcd_linea1: str = "Sistema Apagado"
    lcd_linea2: str = "Temp: --°C"

    # 🌐 APIs
    usar_api: int = 2  # 1 = OpenWeather, 2 = Open-Meteo, 3 = Simulado
    api_error_count: int = 0
    ultima_actualizacion: float = 0

    # ⚡ Energía (simulación de batería)
    bateria_nivel: float = 100.0  # Porcentaje
    modo_ahorro_energia: bool = False
    tiempo_encendido: float = 0

    # 📈 Historial
    historial_temperaturas: list = None
    historial_timestamps: list = None

    def __post_init__(self):
        if self.historial_temperaturas is None:
            self.historial_temperaturas = []
        if self.historial_timestamps is None:
            self.historial_timestamps = []

    def actualizar_led(self):
        """Actualiza el estado del LED según la situación"""
        if not self.running:
            self.led_estado = "apagado"
            self.led_color = "#444444"
        elif self.alerta_temperatura_extrema:
            self.led_estado = "alerta"
            self.led_color = "#ff4444"  # Rojo parpadeante
        elif self.calefactor_activo:
            self.led_estado = "calefactor"
            self.led_color = "#ff6b35"  # Naranja
        elif self.ventilacion_activa:
            self.led_estado = "ventilacion"
            self.led_color = "#4a90e2"  # Azul
        else:
            self.led_estado = "optimo"
            self.led_color = "#50c878"  # Verde

    def actualizar_lcd(self):
        """Actualiza las líneas del LCD simulado"""
        if not self.running:
            self.lcd_linea1 = "Sistema Apagado"
            self.lcd_linea2 = "Presiona START"
        else:
            temp_str = f"{self.temperatura_actual:.1f}°C" if self.temperatura_actual else "--°C"

            if self.calefactor_activo:
                self.lcd_linea1 = "🔥 Calentando..."
            elif self.ventilacion_activa:
                self.lcd_linea1 = "💨 Enfriando..."
            else:
                self.lcd_linea1 = "✓ Temperatura OK"

            bateria_str = f"Bat:{self.bateria_nivel:.0f}%" if self.bateria_nivel < 100 else ""
            self.lcd_linea2 = f"T:{temp_str} {bateria_str}".strip()

    def agregar_medicion(self, temperatura: float):
        """Agrega una nueva medición al historial"""
        self.temperatura_actual = temperatura
        self.historial_temperaturas.append(temperatura)
        self.historial_timestamps.append(time.time())

        # Mantener solo las últimas 100 mediciones
        if len(self.historial_temperaturas) > 100:
            self.historial_temperaturas.pop(0)
            self.historial_timestamps.pop(0)

        # Verificar alerta de temperatura extrema
        self.alerta_temperatura_extrema = (
                temperatura < self.temp_min_alerta or
                temperatura > self.temp_max_alerta
        )

        self.ultima_actualizacion = time.time()

    def simular_consumo_bateria(self, delta_time: float):
        """Simula el consumo de batería según los componentes activos"""
        if not self.running:
            return

        # Consumo base del sistema (μA)
        consumo = 0.1  # Arduino en standby

        # Consumos adicionales
        if self.calefactor_activo:
            consumo += 2.0  # Relay + calefactor simulado
        if self.ventilacion_activa:
            consumo += 1.5  # Motor ventilador
        if self.buzzer_activo:
            consumo += 0.5  # Buzzer

        # Calcular descarga (muy simplificado)
        descarga = (consumo * delta_time) / 3600  # Por hora
        self.bateria_nivel = max(0, self.bateria_nivel - descarga)

        # Activar modo ahorro si batería baja
        if self.bateria_nivel < 20:
            self.modo_ahorro_energia = True
        elif self.bateria_nivel > 50:
            self.modo_ahorro_energia = False


# Instancia global del estado
state = SystemState()