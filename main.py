# main.py
"""
🔥 Termostato Inteligente - Simulación Completa
Punto de entrada del programa con interfaz moderna CustomTkinter
"""

from gui.app import ThermostatApp

if __name__ == "__main__":
    app = ThermostatApp()
    app.run()