# gui/app.py
"""
Aplicación principal con CustomTkinter
Interfaz moderna para el termostato inteligente
"""

import customtkinter as ctk
import tkinter as tk
from tkinter import messagebox
import threading
import time
from typing import Dict, Any
from thermostat.controller import controlador
from thermostat.state import state
from gui.widgets import (
    TemperatureDisplay, ControlPanel, SensorPanel,
    StatusPanel, GraphPanel, SettingsPanel
)
from utils.config import APP_CONFIG
from loguru import logger

# Configurar CustomTkinter
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


class ThermostatApp:
    """Aplicación principal del termostato inteligente"""

    def __init__(self):
        self.root = ctk.CTk()
        self.setup_window()
        self.create_widgets()
        self.setup_callbacks()

        # Estado de la aplicación
        self.actualizando = False
        self.ultimo_parpadeo = 0

    def setup_window(self):
        """Configura la ventana principal"""
        self.root.title("🔥 Termostato Inteligente - Simulación Arduino")
        self.root.geometry("1200x800")
        self.root.minsize(1000, 700)

        # Centrar ventana
        self.root.update_idletasks()
        x = (self.root.winfo_screenwidth() // 2) - (1200 // 2)
        y = (self.root.winfo_screenheight() // 2) - (800 // 2)
        self.root.geometry(f"1200x800+{x}+{y}")

        # Configurar grid
        self.root.grid_columnconfigure(1, weight=1)
        self.root.grid_rowconfigure(0, weight=1)

    def create_widgets(self):
        """Crea todos los widgets de la interfaz"""

        # Panel izquierdo - Controles principales
        self.panel_izquierdo = ctk.CTkFrame(self.root, width=350)
        self.panel_izquierdo.grid(row=0, column=0, padx=10, pady=10, sticky="nsew")
        self.panel_izquierdo.grid_propagate(False)

        # Panel derecho - Gráficos y datos
        self.panel_derecho = ctk.CTkFrame(self.root)
        self.panel_derecho.grid(row=0, column=1, padx=(0, 10), pady=10, sticky="nsew")

        # Título principal
        titulo = ctk.CTkLabel(
            self.panel_izquierdo,
            text="🔥 Termostato Inteligente",
            font=ctk.CTkFont(size=24, weight="bold")
        )
        titulo.pack(pady=(20, 10))

        subtitulo = ctk.CTkLabel(
            self.panel_izquierdo,
            text="Simulación Arduino + Sensores",
            font=ctk.CTkFont(size=14),
            text_color="gray"
        )
        subtitulo.pack(pady=(0, 20))

        # Display de temperatura principal
        self.temp_display = TemperatureDisplay(self.panel_izquierdo)
        self.temp_display.pack(pady=20)

        # Panel de control
        self.control_panel = ControlPanel(self.panel_izquierdo)
        self.control_panel.pack(fill="x", padx=20, pady=10)

        # Panel de sensores
        self.sensor_panel = SensorPanel(self.panel_izquierdo)
        self.sensor_panel.pack(fill="x", padx=20, pady=10)

        # Panel de estado
        self.status_panel = StatusPanel(self.panel_izquierdo)
        self.status_panel.pack(fill="x", padx=20, pady=10)

        # En el panel derecho - Gráficos
        self.graph_panel = GraphPanel(self.panel_derecho)
        self.graph_panel.pack(fill="both", expand=True, padx=20, pady=20)

        # Panel de configuración (abajo)
        self.settings_panel = SettingsPanel(self.panel_derecho)
        self.settings_panel.pack(fill="x", padx=20, pady=(0, 20))

    def setup_callbacks(self):
        """Configura los callbacks y eventos"""

        # Callback del controlador
        controlador.set_callback(self.actualizar_interfaz)

        # Eventos de botones
        self.control_panel.set_callbacks(
            encender_callback=self.toggle_sistema,
            parada_emergencia_callback=self.parada_emergencia
        )

        self.settings_panel.set_callbacks(
            temp_objetivo_callback=self.cambiar_temp_objetivo,
            tolerancia_callback=self.cambiar_tolerancia,
            api_callback=self.cambiar_api
        )

        # Evento de cierre de ventana
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)

        # Actualización periódica de la GUI
        self.actualizar_gui_periodicamente()

    def toggle_sistema(self):
        """Enciende o apaga el sistema"""
        try:
            if not state.running:
                logger.info("🚀 Iniciando sistema...")
                controlador.iniciar()
                self.control_panel.set_running(True)
                self.mostrar_notificacion("✅ Sistema iniciado", "success")
            else:
                logger.info("🛑 Deteniendo sistema...")
                controlador.detener()
                self.control_panel.set_running(False)
                self.temp_display.reset()
                self.sensor_panel.reset()
                self.status_panel.reset()
                self.mostrar_notificacion("🛑 Sistema detenido", "info")

        except Exception as e:
            logger.error(f"Error toggle sistema: {e}")
            messagebox.showerror("Error", f"Error al cambiar estado del sistema:\n{e}")

    def parada_emergencia(self):
        """Parada de emergencia del sistema"""
        logger.warning("🚨 Parada de emergencia activada")
        controlador.detener()
        self.control_panel.set_running(False)
        self.temp_display.reset()
        self.sensor_panel.reset()
        self.status_panel.set_emergency()

        messagebox.showwarning(
            "Parada de Emergencia",
            "Sistema detenido por parada de emergencia"
        )

    def cambiar_temp_objetivo(self, nueva_temp: float):
        """Cambia la temperatura objetivo"""
        controlador.cambiar_temperatura_objetivo(nueva_temp)
        self.mostrar_notificacion(f"🎯 Temperatura objetivo: {nueva_temp:.1f}°C", "info")

    def cambiar_tolerancia(self, nueva_tolerancia: float):
        """Cambia la tolerancia del sistema"""
        controlador.cambiar_tolerancia(nueva_tolerancia)
        self.mostrar_notificacion(f"📏 Tolerancia: ±{nueva_tolerancia:.1f}°C", "info")

    def cambiar_api(self, api_seleccionada: int):
        """Cambia la API de temperatura"""
        state.usar_api = api_seleccionada
        apis = {1: "OpenWeather", 2: "Open-Meteo", 3: "Simulado"}
        self.mostrar_notificacion(f"🌐 API: {apis.get(api_seleccionada, 'Desconocida')}", "info")

    def actualizar_interfaz(self, datos: Dict[str, Any]):
        """Actualiza la interfaz con nuevos datos del controlador"""
        if self.actualizando:
            return

        try:
            self.actualizando = True

            # Actualizar display principal de temperatura
            if datos.get('temperatura') is not None:
                self.temp_display.actualizar(
                    temperatura=datos['temperatura'],
                    estado=datos.get('estado', 'Desconocido')
                )

            # Actualizar panel de sensores
            self.sensor_panel.actualizar(
                temperatura=datos.get('temperatura'),
                humedad=datos.get('humedad'),
                bateria=datos.get('bateria', 100)
            )

            # Actualizar panel de estado
            self.status_panel.actualizar(
                calefactor=state.calefactor_activo,
                ventilacion=state.ventilacion_activa,
                led_color=state.led_color,
                led_estado=state.led_estado,
                buzzer=state.buzzer_activo,
                tiempo_funcionamiento=datos.get('tiempo_funcionamiento', 0)
            )

            # Actualizar gráfico
            if datos.get('temperatura') is not None:
                self.graph_panel.agregar_punto(datos['temperatura'])

        except Exception as e:
            logger.error(f"Error actualizando interfaz: {e}")
        finally:
            self.actualizando = False

    def actualizar_gui_periodicamente(self):
        """Actualización periódica de elementos de la GUI"""
        try:
            # Actualizar LED parpadeante
            if state.led_estado == "alerta":
                tiempo_actual = time.time()
                if tiempo_actual - self.ultimo_parpadeo > 0.5:
                    self.ultimo_parpadeo = tiempo_actual
                    self.status_panel.toggle_led_parpadeo()

            # Actualizar panel de configuración
            self.settings_panel.actualizar_valores(
                temp_objetivo=state.temperatura_objetivo,
                tolerancia=state.tolerancia,
                api_seleccionada=state.usar_api
            )

        except Exception as e:
            logger.error(f"Error en actualización periódica: {e}")

        # Programar siguiente actualización
        self.root.after(500, self.actualizar_gui_periodicamente)

    def mostrar_notificacion(self, mensaje: str, tipo: str = "info"):
        """Muestra notificación temporal"""
        # Implementar sistema de notificaciones toast
        logger.info(f"Notificación [{tipo}]: {mensaje}")

    def mostrar_estadisticas(self):
        """Muestra ventana con estadísticas del sistema"""
        stats = controlador.obtener_estadisticas()
        if not stats:
            messagebox.showinfo("Estadísticas", "No hay datos disponibles")
            return

        mensaje = f"""📊 Estadísticas del Sistema

🌡️ Temperatura:
   • Promedio: {stats.get('temperatura_promedio', 0):.1f}°C
   • Mínima: {stats.get('temperatura_minima', 0):.1f}°C
   • Máxima: {stats.get('temperatura_maxima', 0):.1f}°C

📈 Funcionamiento:
   • Mediciones: {stats.get('total_mediciones', 0)}
   • Tiempo activo: {stats.get('tiempo_funcionamiento', 0) / 60:.1f} min
   • Nivel batería: {stats.get('nivel_bateria', 0):.1f}%

🌐 APIs:
   • Errores: {stats.get('errores_api', 0)}
        """

        messagebox.showinfo("📊 Estadísticas", mensaje)

    def on_closing(self):
        """Maneja el cierre de la aplicación"""
        if state.running:
            if messagebox.askokcancel("Salir", "¿Desea detener el sistema y salir?"):
                controlador.detener()
                self.root.destroy()
        else:
            self.root.destroy()

    def run(self):
        """Ejecuta la aplicación"""
        logger.info("🚀 Iniciando aplicación Termostato Inteligente")

        # Crear menú
        self.crear_menu()

        # Mostrar ventana
        self.root.mainloop()

    def crear_menu(self):
        """Crea el menú de la aplicación"""
        menubar = tk.Menu(self.root)
        self.root.configure(menu=menubar)

        # Menú Sistema
        menu_sistema = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Sistema", menu=menu_sistema)
        menu_sistema.add_command(label="Iniciar", command=self.toggle_sistema)
        menu_sistema.add_command(label="Parada Emergencia", command=self.parada_emergencia)
        menu_sistema.add_separator()
        menu_sistema.add_command(label="Estadísticas", command=self.mostrar_estadisticas)
        menu_sistema.add_separator()
        menu_sistema.add_command(label="Salir", command=self.on_closing)

        # Menú Herramientas
        menu_tools = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Herramientas", menu=menu_tools)
        menu_tools.add_command(label="Test Sensores", command=self.test_sensores)
        menu_tools.add_command(label="Test Actuadores", command=self.test_actuadores)

        # Menú Ayuda
        menu_ayuda = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Ayuda", menu=menu_ayuda)
        menu_ayuda.add_command(label="Acerca de", command=self.mostrar_acerca_de)

    def test_sensores(self):
        """Prueba los sensores"""
        from thermostat.sensors import test_sensores
        threading.Thread(target=test_sensores, daemon=True).start()
        self.mostrar_notificacion("🧪 Ejecutando test de sensores...", "info")

    def test_actuadores(self):
        """Prueba los actuadores"""
        from thermostat.actuadores import test_actuadores
        threading.Thread(target=test_actuadores, daemon=True).start()
        self.mostrar_notificacion("🧪 Ejecutando test de actuadores...", "info")

    def mostrar_acerca_de(self):
        """Muestra información sobre la aplicación"""
        mensaje = """🔥 Termostato Inteligente v1.0

Simulador completo de termostato autónomo con:
• Sensores virtuales (LM35, DHT22)
• Actuadores simulados (Relay, Motor, LED, Buzzer)
• APIs de clima reales (OpenWeather, Open-Meteo)
• Control automático con histéresis
• Interfaz moderna con CustomTkinter

Desarrollado como simulación de proyecto Arduino
        """
        messagebox.showinfo("Acerca de", mensaje)


if __name__ == "__main__":
    app = ThermostatApp()
    app.run()
