import tkinter as tk
from tkinter import ttk
import threading
from thermostat.controller import run_thermostat
from thermostat.state import State
from gui.display import Display
from gui.widgets import create_api_selector


def start_app():
    root = tk.Tk()
    root.title("🔥 Termostato Inteligente")
    root.geometry("350x500")
    root.configure(bg="#111827")

    frame = ttk.Frame(root)
    frame.pack(expand=True, fill="both", padx=10, pady=10)

    status_label = ttk.Label(frame, text="Sistema apagado")
    status_label.pack(pady=10)

    canvas, circle, temp_text = Display.setup_canvas(frame)

    def callback(temp, estado):
        if temp is not None:
            Display.update(canvas, circle, temp_text, status_label, temp, estado)
        else:
            status_label.config(text=estado)

    def toggle():
        if not State.running:
            State.running = True
            start_button.config(text="Apagar")
            threading.Thread(
                target=run_thermostat,
                kwargs={"callback": callback},
                daemon=True,
            ).start()
        else:
            State.running = False
            start_button.config(text="Encender")
            status_label.config(text="Sistema apagado")

    start_button = ttk.Button(frame, text="Encender", command=toggle)
    start_button.pack(pady=10)

    # Selector de API
    create_api_selector(frame, status_label)

    root.mainloop()
