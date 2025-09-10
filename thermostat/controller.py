# thermostat/controller.py
"""
Controlador principal del termostato
Implementa algoritmo de histéresis y control de actuadores
"""

import time
import threading
from typing import Callable, Optional
from thermostat.sensors import obtener_temperatura, obtener_humedad
from thermostat.state import state
from thermostat.actuadores import (
    activar_calefactor, desactivar_calefactor,
    activar_ventilacion, desactivar_ventilacion,
    actualizar_led, activar_buzzer, desactivar_buzzer
)
from loguru import logger


class ControladorTermostato:
    """Controlador principal con algoritmo de histéresis"""

    def __init__(self):
        self.callback_gui: Optional[Callable] = None
        self.hilo_control: Optional[threading.Thread] = None
        self.intervalo_lectura = 3.0  # segundos
        self.tiempo_inicio = 0

    def set_callback(self, callback: Callable):
        """Establece el callback para actualizar la GUI"""
        self.callback_gui = callback

    def algoritmo_control(self, temperatura: float) -> str:
        """
        Algoritmo de control con histéresis para evitar oscilaciones
        Rango objetivo: temperatura_objetivo ± tolerancia
        """
        temp_objetivo = state.temperatura_objetivo
        tolerancia = state.tolerancia

        temp_min = temp_objetivo - tolerancia
        temp_max = temp_objetivo + tolerancia

        # 🌡️ Zona de histéresis para evitar switching rápido
        zona_histeresis = 0.3

        estado_anterior = "manteniendo"
        if state.calefactor_activo:
            estado_anterior = "calentando"
        elif state.ventilacion_activa:
            estado_anterior = "enfriando"

        # 🔥 CALEFACCIÓN
        if temperatura < temp_min:
            if not state.calefactor_activo:
                activar_calefactor()
                desactivar_ventilacion()
                logger.info(f"🔥 Calefactor ON - T:{temperatura:.1f}°C < {temp_min:.1f}°C")
            return "🔥 Calentando..."

        # 💨 VENTILACIÓN
        elif temperatura > temp_max:
            if not state.ventilacion_activa:
                activar_ventilacion()
                desactivar_calefactor()
                logger.info(f"💨 Ventilación ON - T:{temperatura:.1f}°C > {temp_max:.1f}°C")
            return "💨 Enfriando..."

        # ✅ ZONA ÓPTIMA
        else:
            # Aplicar histéresis - no cambiar inmediatamente
            if estado_anterior == "calentando" and temperatura < (temp_objetivo + zona_histeresis):
                return "🔥 Calentando..."
            elif estado_anterior == "enfriando" and temperatura > (temp_objetivo - zona_histeresis):
                return "💨 Enfriando..."
            else:
                # Apagar ambos actuadores
                desactivar_calefactor()
                desactivar_ventilacion()
                logger.info(f"✅ Temperatura óptima - T:{temperatura:.1f}°C")
                return "✅ Temperatura óptima"

    def verificar_alertas(self, temperatura: float):
        """Verifica condiciones de alerta"""
        # Temperatura extrema
        if temperatura < state.temp_min_alerta or temperatura > state.temp_max_alerta:
            if not state.alerta_temperatura_extrema:
                state.alerta_temperatura_extrema = True
                activar_buzzer()
                logger.warning(f"⚠️ Alerta temperatura extrema: {temperatura:.1f}°C")
        else:
            if state.alerta_temperatura_extrema:
                state.alerta_temperatura_extrema = False
                desactivar_buzzer()
                logger.info("✅ Temperatura vuelve a rango normal")

        # Batería baja
        if state.bateria_nivel < 15:
            logger.warning(f"🔋 Batería baja: {state.bateria_nivel:.1f}%")

    def bucle_control(self):
        """Bucle principal de control del termostato"""
        logger.info("🚀 Iniciando bucle de control")
        self.tiempo_inicio = time.time()

        while state.running:
            try:
                inicio_ciclo = time.time()

                # 📊 Obtener mediciones
                temperatura = obtener_temperatura()
                state.agregar_medicion(temperatura)

                if state.sensor_humedad_activo:
                    humedad = obtener_humedad()
                    state.humedad_actual = humedad

                # 🎯 Ejecutar algoritmo de control
                mensaje_estado = self.algoritmo_control(temperatura)

                # ⚠️ Verificar alertas
                self.verificar_alertas(temperatura)

                # 💡 Actualizar indicadores
                state.actualizar_led()
                state.actualizar_lcd()
                actualizar_led(state.led_color, state.led_estado)

                # 🔋 Simular consumo de batería
                tiempo_transcurrido = time.time() - inicio_ciclo
                state.simular_consumo_bateria(tiempo_transcurrido)
                state.tiempo_encendido = time.time() - self.tiempo_inicio

                # 📱 Notificar a la GUI
                if self.callback_gui:
                    datos_actualizacion = {
                        'temperatura': temperatura,
                        'humedad': state.humedad_actual,
                        'estado': mensaje_estado,
                        'bateria': state.bateria_nivel,
                        'tiempo_funcionamiento': state.tiempo_encendido
                    }
                    self.callback_gui(datos_actualizacion)

                # 😴 Pausa adaptativa
                intervalo = self.intervalo_lectura
                if state.modo_ahorro_energia:
                    intervalo *= 2  # Lecturas más lentas para ahorrar batería

                time.sleep(max(0.1, intervalo - tiempo_transcurrido))

            except Exception as e:
                logger.error(f"Error en bucle de control: {e}")
                if self.callback_gui:
                    self.callback_gui({
                        'temperatura': None,
                        'estado': f"⚠️ Error: {str(e)[:50]}...",
                        'bateria': state.bateria_nivel
                    })
                time.sleep(5)  # Esperar antes de reintentar

    def iniciar(self):
        """Inicia el sistema de control"""
        if state.running:
            logger.warning("Sistema ya está ejecutándose")
            return

        state.running = True
        state.api_error_count = 0
        state.bateria_nivel = 100.0  # Reset batería en cada inicio

        self.hilo_control = threading.Thread(
            target=self.bucle_control,
            daemon=True,
            name="ThermostatController"
        )
        self.hilo_control.start()
        logger.info("✅ Sistema de control iniciado")

    def detener(self):
        """Detiene el sistema de control"""
        if not state.running:
            return

        state.running = False

        # Apagar todos los actuadores
        desactivar_calefactor()
        desactivar_ventilacion()
        desactivar_buzzer()

        # Esperar que termine el hilo
        if self.hilo_control and self.hilo_control.is_alive():
            self.hilo_control.join(timeout=2.0)

        logger.info("🛑 Sistema de control detenido")

    def cambiar_temperatura_objetivo(self, nueva_temp: float):
        """Cambia la temperatura objetivo"""
        if 15.0 <= nueva_temp <= 30.0:
            state.temperatura_objetivo = nueva_temp
            logger.info(f"🎯 Nueva temperatura objetivo: {nueva_temp:.1f}°C")
        else:
            logger.warning(f"Temperatura objetivo fuera de rango: {nueva_temp}")

    def cambiar_tolerancia(self, nueva_tolerancia: float):
        """Cambia la tolerancia del sistema"""
        if 0.1 <= nueva_tolerancia <= 2.0:
            state.tolerancia = nueva_tolerancia
            logger.info(f"📏 Nueva tolerancia: ±{nueva_tolerancia:.1f}°C")

    def obtener_estadisticas(self) -> dict:
        """Retorna estadísticas del sistema"""
        if not state.historial_temperaturas:
            return {}

        temps = state.historial_temperaturas
        return {
            'temperatura_promedio': sum(temps) / len(temps),
            'temperatura_minima': min(temps),
            'temperatura_maxima': max(temps),
            'total_mediciones': len(temps),
            'tiempo_funcionamiento': state.tiempo_encendido,
            'nivel_bateria': state.bateria_nivel,
            'errores_api': state.api_error_count
        }


# Instancia global del controlador
controlador = ControladorTermostato()