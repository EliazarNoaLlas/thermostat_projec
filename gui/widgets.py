"""
Widgets personalizados con CustomTkinter para el termostato
Simula componentes de Arduino con interfaz moderna
Archivo corregido y completado: añade clases faltantes y métodos funcionales.
"""

import customtkinter as ctk
import tkinter as tk
from typing import Callable, Optional, Dict, Any
import time
import threading

# Matplotlib imports
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg


class TemperatureDisplay(ctk.CTkFrame):
    """Display circular de temperatura estilo termómetro"""

    def __init__(self, parent, width: int = 200, height: int = 200):
        super().__init__(parent)

        # Canvas para el círculo de temperatura
        self.canvas = tk.Canvas(
            self,
            width=width,
            height=height,
            bg="#212121",
            highlightthickness=0
        )
        self.canvas.pack(pady=10)

        # Elementos gráficos
        self.circulo_externo = None
        self.circulo_interno = None
        self.texto_temperatura = None
        self.texto_estado = None

        self.temperatura_actual = 0.0
        self.color_actual = "#444444"

        self.crear_elementos()

    def crear_elementos(self):
        """Crea los elementos gráficos del display"""
        w = int(self.canvas['width'])
        h = int(self.canvas['height'])
        centro_x, centro_y = w // 2, h // 2

        margen = 20
        self.circulo_externo = self.canvas.create_oval(
            margen, margen, w - margen, h - margen,
            outline="#666666",
            width=3,
            fill=""
        )

        inner_margin = margen + 10
        self.circulo_interno = self.canvas.create_oval(
            inner_margin, inner_margin, w - inner_margin, h - inner_margin,
            outline=self.color_actual,
            width=6,
            fill=""
        )

        self.texto_temperatura = self.canvas.create_text(
            centro_x, centro_y - 10,
            text="--°C",
            font=("Segoe UI", 22, "bold"),
            fill="white"
        )

        self.texto_estado = self.canvas.create_text(
            centro_x, centro_y + 30,
            text="Sistema apagado",
            font=("Segoe UI", 10),
            fill="#999999"
        )

    def actualizar(self, temperatura: float, estado: str = ""):
        """Actualiza la visualización de temperatura"""
        self.temperatura_actual = temperatura

        # Calcular color según temperatura
        if temperatura < 18:
            color = "#4FC3F7"  # Azul frío
        elif temperatura < 20:
            color = "#29B6F6"
        elif temperatura < 22:
            color = "#26C6DA"
        elif temperatura < 24:
            color = "#66BB6A"
        elif temperatura < 26:
            color = "#9CCC65"
        elif temperatura < 28:
            color = "#FFCA28"
        else:
            color = "#FF7043"

        self.color_actual = color

        # Actualizar elementos gráficos
        self.canvas.itemconfig(self.circulo_interno, outline=color)
        self.canvas.itemconfig(
            self.texto_temperatura,
            text=f"{temperatura:.1f}°C",
            fill=color
        )
        self.canvas.itemconfig(
            self.texto_estado,
            text=estado[:30]
        )

    def reset(self):
        """Resetea el display"""
        self.canvas.itemconfig(self.circulo_interno, outline="#444444")
        self.canvas.itemconfig(self.texto_temperatura, text="--°C", fill="white")
        self.canvas.itemconfig(self.texto_estado, text="Sistema apagado")


class ControlPanel(ctk.CTkFrame):
    """Panel de control principal"""

    def __init__(self, parent):
        super().__init__(parent)

        self.encender_callback: Optional[Callable] = None
        self.parada_callback: Optional[Callable] = None

        self._running = False

        self.crear_widgets()

    def crear_widgets(self):
        """Crea los widgets del panel de control"""

        titulo = ctk.CTkLabel(
            self,
            text="⚡ Control del Sistema",
            font=ctk.CTkFont(size=16, weight="bold")
        )
        titulo.pack(pady=(6, 12))

        # Botón principal ON/OFF
        self.btn_power = ctk.CTkButton(
            self,
            text="🔌 ENCENDER",
            font=ctk.CTkFont(size=14, weight="bold"),
            height=40,
            fg_color="#2E7D32",
            hover=True,
            command=self._on_power_click
        )
        self.btn_power.pack(fill="x", pady=8)

        # Botón de parada de emergencia
        self.btn_emergency = ctk.CTkButton(
            self,
            text="🚨 PARADA EMERGENCIA",
            font=ctk.CTkFont(size=12, weight="bold"),
            height=36,
            fg_color="#D32F2F",
            hover=True,
            command=self._on_emergency_click
        )
        self.btn_emergency.pack(fill="x", pady=(6, 10))

        # Estado del sistema
        self.label_estado = ctk.CTkLabel(
            self,
            text="🔴 Sistema Apagado",
            font=ctk.CTkFont(size=13),
            text_color="#FF5722"
        )
        self.label_estado.pack(pady=6)

    def set_callbacks(self, encender_callback: Callable, parada_emergencia_callback: Callable):
        """Establece los callbacks de los botones"""
        self.encender_callback = encender_callback
        self.parada_callback = parada_emergencia_callback

    def _on_power_click(self):
        """Maneja el click del botón de encendido"""
        # Alterna estado local y llama callback
        try:
            if not self._running:
                # Encender
                if self.encender_callback:
                    self.encender_callback()
                self.set_running(True)
            else:
                # Apagar
                if self.encender_callback:
                    self.encender_callback()
                self.set_running(False)
        except Exception as ex:
            # No lanzar excepción a la GUI
            print(f"Error _on_power_click: {ex}")

    def _on_emergency_click(self):
        """Maneja la parada de emergencia"""
        try:
            if self.parada_callback:
                self.parada_callback()
            # Mostrar estado local
            self.set_running(False)
            self.label_estado.configure(text="🚨 Parada Emergencia", text_color="#F44336")
        except Exception as ex:
            print(f"Error _on_emergency_click: {ex}")

    def set_running(self, running: bool):
        """Actualiza la interfaz del panel según el estado de ejecución"""
        self._running = running
        if running:
            self.btn_power.configure(text="🛑 APAGAR", fg_color="#C62828")
            self.label_estado.configure(text="🟢 Sistema En marcha", text_color="#22C55E")
        else:
            self.btn_power.configure(text="🔌 ENCENDER", fg_color="#2E7D32")
            self.label_estado.configure(text="🔴 Sistema Apagado", text_color="#FF5722")


class SensorPanel(ctk.CTkFrame):
    """Panel que muestra lecturas de sensores (temp, humedad, batería)"""

    def __init__(self, parent):
        super().__init__(parent)
        self.crear_widgets()

    def crear_widgets(self):
        self.label_title = ctk.CTkLabel(self, text="🔎 Sensores", font=ctk.CTkFont(size=14, weight="bold"))
        self.label_title.pack(anchor="w", pady=(6, 4))

        self.lbl_temp = ctk.CTkLabel(self, text="Temp: -- °C", font=ctk.CTkFont(size=12))
        self.lbl_temp.pack(anchor="w", pady=2)

        self.lbl_hum = ctk.CTkLabel(self, text="Humedad: -- %", font=ctk.CTkFont(size=12))
        self.lbl_hum.pack(anchor="w", pady=2)

        self.lbl_batt = ctk.CTkLabel(self, text="Batería: -- %", font=ctk.CTkFont(size=12))
        self.lbl_batt.pack(anchor="w", pady=2)

    def actualizar(self, temperatura: Optional[float] = None, humedad: Optional[float] = None, bateria: float = 100):
        if temperatura is not None:
            self.lbl_temp.configure(text=f"Temp: {temperatura:.1f} °C")
        if humedad is not None:
            self.lbl_hum.configure(text=f"Humedad: {humedad:.1f} %")
        self.lbl_batt.configure(text=f"Batería: {bateria:.1f} %")

    def reset(self):
        self.lbl_temp.configure(text="Temp: -- °C")
        self.lbl_hum.configure(text="Humedad: -- %")
        self.lbl_batt.configure(text="Batería: -- %")


class StatusPanel(ctk.CTkFrame):
    """Panel que muestra el estado de actuadores: calefactor, ventilación, LED, buzzer"""

    def __init__(self, parent):
        super().__init__(parent)
        self.crear_widgets()
        self._led_parpadeo = False

    def crear_widgets(self):
        self.label_title = ctk.CTkLabel(self, text="⚙ Estado del Sistema", font=ctk.CTkFont(size=14, weight="bold"))
        self.label_title.pack(anchor="w", pady=(6, 4))

        # Indicadores simples
        self.lbl_calef = ctk.CTkLabel(self, text="Calefactor: OFF", font=ctk.CTkFont(size=12))
        self.lbl_calef.pack(anchor="w", pady=2)

        self.lbl_vent = ctk.CTkLabel(self, text="Ventilación: OFF", font=ctk.CTkFont(size=12))
        self.lbl_vent.pack(anchor="w", pady=2)

        self.lbl_led = ctk.CTkLabel(self, text="LED: --", font=ctk.CTkFont(size=12))
        self.lbl_led.pack(anchor="w", pady=2)

        self.lbl_buzz = ctk.CTkLabel(self, text="Buzzer: OFF", font=ctk.CTkFont(size=12))
        self.lbl_buzz.pack(anchor="w", pady=2)

    def actualizar(self, calefactor: bool, ventilacion: bool, led_color: str, led_estado: str, buzzer: bool, tiempo_funcionamiento: float = 0):
        self.lbl_calef.configure(text=f"Calefactor: {'ON' if calefactor else 'OFF'}")
        self.lbl_vent.configure(text=f"Ventilación: {'ON' if ventilacion else 'OFF'}")
        self.lbl_led.configure(text=f"LED: {led_estado} ({led_color})")
        self.lbl_buzz.configure(text=f"Buzzer: {'ON' if buzzer else 'OFF'}")

    def reset(self):
        self.lbl_calef.configure(text="Calefactor: OFF")
        self.lbl_vent.configure(text="Ventilación: OFF")
        self.lbl_led.configure(text="LED: --")
        self.lbl_buzz.configure(text="Buzzer: OFF")

    def toggle_led_parpadeo(self):
        # Simple toggle visual para parpadeo
        self._led_parpadeo = not self._led_parpadeo
        color = "#FF0000" if self._led_parpadeo else "#CCCCCC"
        self.lbl_led.configure(text_color=color)


class GraphPanel(ctk.CTkFrame):
    """Panel que muestra gráfico de temperatura en tiempo real"""

    def __init__(self, parent, max_points: int = 120):
        super().__init__(parent)
        self.max_points = max_points
        self.data = []
        self.times = []
        self.crear_widgets()

    def crear_widgets(self):
        self.fig = Figure(figsize=(5, 3), dpi=100)
        self.ax = self.fig.add_subplot(111)
        self.ax.set_title("Temperatura (°C)")
        self.ax.set_xlabel("T")
        self.ax.set_ylabel("°C")
        self.line, = self.ax.plot([], [], '-o', markersize=3)

        self.canvas_fig = FigureCanvasTkAgg(self.fig, master=self)
        self.canvas_fig.get_tk_widget().pack(fill="both", expand=True)

    def agregar_punto(self, temp: float):
        if temp is None:
            return
        now = time.time()
        self.times.append(now)
        self.data.append(temp)
        # Mantener tamaño
        if len(self.data) > self.max_points:
            self.data = self.data[-self.max_points:]
            self.times = self.times[-self.max_points:]

        # Actualizar gráfico
        self.line.set_data(range(len(self.data)), self.data)
        self.ax.relim()
        self.ax.autoscale_view()
        self.canvas_fig.draw_idle()


class SettingsPanel(ctk.CTkFrame):
    """Panel de configuración: temperatura objetivo, tolerancia, selección API"""

    def __init__(self, parent):
        super().__init__(parent)
        self._callbacks: Dict[str, Callable] = {}
        self.crear_widgets()

    def crear_widgets(self):
        title = ctk.CTkLabel(self, text="⚙ Configuración", font=ctk.CTkFont(size=14, weight="bold"))
        title.pack(anchor="w", pady=(6, 6))

        # Slider temperatura objetivo
        self.temp_obj_label = ctk.CTkLabel(self, text="Temperatura objetivo: 22.0 °C")
        self.temp_obj_label.pack(anchor="w")
        self.temp_obj_slider = ctk.CTkSlider(self, from_=15.0, to=30.0, number_of_steps=150, command=self._on_temp_obj_change)
        self.temp_obj_slider.set(22.0)
        self.temp_obj_slider.pack(fill="x", pady=6)

        # Slider tolerancia
        self.tol_label = ctk.CTkLabel(self, text="Tolerancia: ±1.0 °C")
        self.tol_label.pack(anchor="w")
        self.tol_slider = ctk.CTkSlider(self, from_=0.2, to=3.0, number_of_steps=28, command=self._on_tolerancia_change)
        self.tol_slider.set(1.0)
        self.tol_slider.pack(fill="x", pady=6)

        # Selección de API
        self.api_var = tk.IntVar(value=3)  # 1:OpenWeather,2:OpenMeteo,3:Simulado
        frame_api = ctk.CTkFrame(self)
        frame_api.pack(fill="x", pady=(6, 6))
        ctk.CTkLabel(frame_api, text="API: ").pack(side="left")
        ctk.CTkRadioButton(frame_api, text="OpenWeather", variable=self.api_var, value=1, command=self._on_api_change).pack(side="left", padx=4)
        ctk.CTkRadioButton(frame_api, text="Open-Meteo", variable=self.api_var, value=2, command=self._on_api_change).pack(side="left", padx=4)
        ctk.CTkRadioButton(frame_api, text="Simulado", variable=self.api_var, value=3, command=self._on_api_change).pack(side="left", padx=4)

    def _on_temp_obj_change(self, val: float):
        self.temp_obj_label.configure(text=f"Temperatura objetivo: {val:.1f} °C")
        cb = self._callbacks.get('temp_objetivo')
        if cb:
            cb(float(val))

    def _on_tolerancia_change(self, val: float):
        self.tol_label.configure(text=f"Tolerancia: ±{val:.1f} °C")
        cb = self._callbacks.get('tolerancia')
        if cb:
            cb(float(val))

    def _on_api_change(self):
        cb = self._callbacks.get('api')
        if cb:
            cb(int(self.api_var.get()))

    def set_callbacks(self, temp_objetivo_callback: Callable, tolerancia_callback: Callable, api_callback: Callable):
        self._callbacks['temp_objetivo'] = temp_objetivo_callback
        self._callbacks['tolerancia'] = tolerancia_callback
        self._callbacks['api'] = api_callback

    def actualizar_valores(self, temp_objetivo: float, tolerancia: float, api_seleccionada: int):
        # Actualiza sliders sin disparar callbacks
        self.temp_obj_slider.set(temp_objetivo)
        self.temp_obj_label.configure(text=f"Temperatura objetivo: {temp_objetivo:.1f} °C")
        self.tol_slider.set(tolerancia)
        self.tol_label.configure(text=f"Tolerancia: ±{tolerancia:.1f} °C")
        self.api_var.set(api_seleccionada)


# EOF
