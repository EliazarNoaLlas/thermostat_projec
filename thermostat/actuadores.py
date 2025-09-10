# thermostat/actuadores.py
"""
Actuadores simulados del termostato
Reemplaza los componentes físicos de Arduino
"""

import pygame
import threading
import time
from pathlib import Path
from loguru import logger
from thermostat.state import state

# Inicializar pygame para sonidos
try:
    pygame.mixer.init(frequency=22050, size=-16, channels=2, buffer=512)
    SONIDO_DISPONIBLE = True
except:
    logger.warning("No se pudo inicializar pygame mixer para sonidos")
    SONIDO_DISPONIBLE = False


class RelaySimulado:
    """Simula un relay de Arduino para controlar dispositivos"""

    def __init__(self, nombre: str):
        self.nombre = nombre
        self.estado = False

    def activar(self):
        """Activa el relay (ON)"""
        if not self.estado:
            self.estado = True
            logger.debug(f"🔌 Relay {self.nombre} activado")

    def desactivar(self):
        """Desactiva el relay (OFF)"""
        if self.estado:
            self.estado = False
            logger.debug(f"🔌 Relay {self.nombre} desactivado")


class LEDSimulado:
    """Simula un LED RGB de estado"""

    def __init__(self):
        self.color_actual = "#444444"
        self.estado_actual = "apagado"
        self.parpadeando = False

    def set_color(self, color: str, estado: str):
        """Establece color y estado del LED"""
        self.color_actual = color
        self.estado_actual = estado

        if estado == "alerta":
            self.iniciar_parpadeo()
        else:
            self.detener_parpadeo()

    def iniciar_parpadeo(self):
        """Inicia parpadeo para alertas"""
        if not self.parpadeando:
            self.parpadeando = True
            threading.Thread(target=self._parpadear, daemon=True).start()

    def detener_parpadeo(self):
        """Detiene el parpadeo"""
        self.parpadeando = False

    def _parpadear(self):
        """Efecto de parpadeo"""
        while self.parpadeando:
            time.sleep(0.5)
            # El parpadeo se maneja en la GUI


class BuzzerSimulado:
    """Simula un buzzer de Arduino"""

    def __init__(self):
        self.activo = False
        self.hilo_sonido = None

    def activar(self, frecuencia: int = 1000, duracion: float = 0.5):
        """Activa el buzzer con frecuencia específica"""
        if not SONIDO_DISPONIBLE:
            logger.debug("🔔 Buzzer activado (sin sonido)")
            return

        self.activo = True
        if self.hilo_sonido is None or not self.hilo_sonido.is_alive():
            self.hilo_sonido = threading.Thread(
                target=self._reproducir_sonido,
                args=(frecuencia, duracion),
                daemon=True
            )
            self.hilo_sonido.start()

    def desactivar(self):
        """Desactiva el buzzer"""
        self.activo = False
        logger.debug("🔔 Buzzer desactivado")

    def _reproducir_sonido(self, frecuencia: int, duracion: float):
        """Genera y reproduce un tono"""
        try:
            # Generar onda cuadrada simple
            sample_rate = 22050
            frames = int(duracion * sample_rate)

            # Crear array de sonido
            import numpy as np
            t = np.linspace(0, duracion, frames)
            wave = np.sin(2 * np.pi * frecuencia * t) * 0.3

            # Convertir a formato pygame
            sound_array = np.array([wave, wave]).T
            sound_array = (sound_array * 32767).astype(np.int16)

            sound = pygame.sndarray.make_sound(sound_array)

            # Reproducir mientras esté activo
            while self.activo:
                sound.play()
                time.sleep(duracion + 0.1)

        except Exception as e:
            logger.error(f"Error reproduciendo sonido: {e}")


class MotorVentilador:
    """Simula un motor de ventilador controlado por PWM"""

    def __init__(self):
        self.velocidad = 0  # 0-100%
        self.funcionando = False
        self.rpm = 0

    def establecer_velocidad(self, velocidad: int):
        """Establece velocidad del ventilador (0-100%)"""
        self.velocidad = max(0, min(100, velocidad))
        self.funcionando = velocidad > 0

        if self.funcionando:
            # Simular RPM basado en velocidad
            self.rpm = int(velocidad * 20)  # 0-2000 RPM
            logger.debug(f"💨 Ventilador: {velocidad}% ({self.rpm} RPM)")
        else:
            self.rpm = 0
            logger.debug("💨 Ventilador apagado")

    def detener(self):
        """Detiene el ventilador"""
        self.establecer_velocidad(0)


class CalefactorSimulado:
    """Simula un elemento calefactor con control de potencia"""

    def __init__(self):
        self.potencia = 0  # 0-100%
        self.funcionando = False
        self.temperatura_superficie = 20.0

    def establecer_potencia(self, potencia: int):
        """Establece potencia del calefactor (0-100%)"""
        self.potencia = max(0, min(100, potencia))
        self.funcionando = potencia > 0

        if self.funcionando:
            # Simular temperatura de superficie
            self.temperatura_superficie = 20 + (potencia * 0.8)  # 20-100°C
            logger.debug(f"🔥 Calefactor: {potencia}% ({self.temperatura_superficie:.1f}°C)")
        else:
            self.temperatura_superficie = 20.0
            logger.debug("🔥 Calefactor apagado")

    def detener(self):
        """Detiene el calefactor"""
        self.establecer_potencia(0)


class DisplayLCD:
    """Simula un display LCD 16x2"""

    def __init__(self):
        self.linea1 = "Sistema Listo   "
        self.linea2 = "Temp: --°C      "
        self.retroiluminacion = True

    def escribir_linea(self, linea: int, texto: str):
        """Escribe texto en una línea específica"""
        texto_formateado = texto.ljust(16)[:16]  # 16 caracteres máximo

        if linea == 1:
            self.linea1 = texto_formateado
        elif linea == 2:
            self.linea2 = texto_formateado

        logger.debug(f"📺 LCD L{linea}: {texto_formateado.strip()}")

    def limpiar(self):
        """Limpia el display"""
        self.linea1 = " " * 16
        self.linea2 = " " * 16

    def set_retroiluminacion(self, estado: bool):
        """Controla la retroiluminación"""
        self.retroiluminacion = estado


# Instancias globales de actuadores
relay_calefactor = RelaySimulado("Calefactor")
relay_ventilacion = RelaySimulado("Ventilacion")
led_estado = LEDSimulado()
buzzer = BuzzerSimulado()
motor_ventilador = MotorVentilador()
calefactor = CalefactorSimulado()
lcd_display = DisplayLCD()


# Funciones de control principales
def activar_calefactor():
    """Activa el sistema de calefacción"""
    relay_calefactor.activar()
    calefactor.establecer_potencia(85)  # 85% de potencia
    state.calefactor_activo = True
    state.relay_calefactor = True


def desactivar_calefactor():
    """Desactiva el sistema de calefacción"""
    relay_calefactor.desactivar()
    calefactor.detener()
    state.calefactor_activo = False
    state.relay_calefactor = False


def activar_ventilacion():
    """Activa el sistema de ventilación"""
    relay_ventilacion.activar()
    motor_ventilador.establecer_velocidad(70)  # 70% velocidad
    state.ventilacion_activa = True
    state.relay_ventilacion = True


def desactivar_ventilacion():
    """Desactiva el sistema de ventilación"""
    relay_ventilacion.desactivar()
    motor_ventilador.detener()
    state.ventilacion_activa = False
    state.relay_ventilacion = False


def actualizar_led(color: str, estado: str):
    """Actualiza el LED de estado"""
    led_estado.set_color(color, estado)


def activar_buzzer():
    """Activa el buzzer para alertas"""
    buzzer.activar(frecuencia=1500, duracion=0.3)
    state.buzzer_activo = True


def desactivar_buzzer():
    """Desactiva el buzzer"""
    buzzer.desactivar()
    state.buzzer_activo = False


def actualizar_lcd(linea1: str, linea2: str):
    """Actualiza el contenido del LCD"""
    lcd_display.escribir_linea(1, linea1)
    lcd_display.escribir_linea(2, linea2)


def test_actuadores():
    """Función de prueba para todos los actuadores"""
    print("🧪 Probando actuadores...")

    # Test LED
    print("💡 Probando LED...")
    actualizar_led("#ff0000", "alerta")
    time.sleep(1)
    actualizar_led("#00ff00", "optimo")

    # Test Buzzer
    print("🔔 Probando Buzzer...")
    activar_buzzer()
    time.sleep(1)
    desactivar_buzzer()

    # Test Calefactor
    print("🔥 Probando Calefactor...")
    activar_calefactor()
    time.sleep(2)
    desactivar_calefactor()

    # Test Ventilación
    print("💨 Probando Ventilación...")
    activar_ventilacion()
    time.sleep(2)
    desactivar_ventilacion()

    # Test LCD
    print("📺 Probando LCD...")
    actualizar_lcd("Test Sistema", "Todo OK")

    print("✅ Prueba de actuadores completada")


if __name__ == "__main__":
    test_actuadores()