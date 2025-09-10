# 🔥 Termostato Inteligente en Python

Este proyecto es un **simulador de termostato autónomo inteligente** con Python + Tkinter.

## ✨ Funcionalidades
- Obtiene la **temperatura en tiempo real** desde dos APIs:
  - OpenWeather (requiere API key)
  - Open-Meteo (gratis, sin key)
- Control automático de calefactor y ventilación:
  - < 22°C → calefactor 🔥
  - > 22°C → ventilación 💨
  - ≈ 22°C → apagado ✅
- Interfaz gráfica con Tkinter:
  - Botón de encendido/apagado
  - Selector de API
  - Círculo dinámico con colores según temperatura

## 🚀 Ejecución
```bash
python main.py
