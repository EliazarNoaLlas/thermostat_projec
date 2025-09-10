import tkinter as tk
from tkinter import ttk
from thermostat.state import State


def create_api_selector(frame, status_label):
    api_var = tk.IntVar(value=State.usar_api)

    def cambiar_api():
        State.usar_api = api_var.get()
        status_label.config(
            text=f"API cambiada a {'OpenWeather' if State.usar_api == 1 else 'Open-Meteo'}"
        )

    ttk.Label(frame, text="Selecciona API:").pack(pady=5)
    ttk.Radiobutton(frame, text="OpenWeather", variable=api_var, value=1, command=cambiar_api).pack()
    ttk.Radiobutton(frame, text="Open-Meteo", variable=api_var, value=2, command=cambiar_api).pack()
