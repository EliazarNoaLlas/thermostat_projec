# 🌡️ Termostato Autónomo Inteligente en Python

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://python.org)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Status](https://img.shields.io/badge/Status-Active-success.svg)]()
[![Platform](https://img.shields.io/badge/Platform-Windows%20|%20Linux%20|%20macOS-lightgrey.svg)]()

> 🔥 **Sistema de control térmico inteligente** que simula un termostato IoT real con interfaz gráfica, sensores virtuales y control automático por histéresis.

Este proyecto implementa un **simulador completo de termostato autónomo** usando **Python + Tkinter**, que replica la funcionalidad de un sistema embebido (Arduino/ESP32) pero ejecutado en PC. Incluye **APIs meteorológicas en tiempo real**, **sensores virtuales**, **actuadores simulados** y una interfaz que emula componentes físicos como LCD 16x2, LEDs RGB y buzzer.

---

## 🎯 **Características Principales**

### 🌡️ **Sensores de Temperatura**
- **🔌 Sensores Virtuales**: LM35, DS18B20, DHT22 con valores simulados realistas
- **🌐 APIs Externas**:
  - 🌍 [OpenWeather API](https://openweathermap.org/api) - Datos meteorológicos globales
  - 🌤️ [Open-Meteo API](https://open-meteo.com) - Servicio gratuito sin API Key
- **📍 Geolocalización**: Soporte para cualquier ciudad del mundo

### 🧠 **Control Inteligente**
- ⚙️ **Algoritmo de histéresis** para evitar oscilaciones
- 🔥 **Calefacción automática** cuando temperatura < 22°C
- 💨 **Ventilación automática** cuando temperatura > 22°C
- ⚠️ **Sistema de alarmas** con umbrales configurables
- 🎛️ **Parada de emergencia** para seguridad

### 🖥️ **Interfaz Gráfica Moderna**
- 📟 **Pantalla LCD 16x2 simulada** con información en tiempo real
- 🌈 **LED RGB dinámico** que cambia según el estado térmico:
  - 🔵 Azul → Frío (< 18°C)
  - 🟢 Verde → Óptimo (18-25°C)  
  - 🔴 Rojo → Caliente (> 25°C)
- 📊 **Gráfico en tiempo real** de evolución de temperatura
- 🎨 **Íconos personalizados** para cada componente
- 🎛️ **Panel de control** intuitivo

### 🔧 **Tecnologías Utilizadas**
- **Python 3.8+** - Lenguaje principal
- **Tkinter/CustomTkinter** - Interfaz gráfica moderna
- **Matplotlib** - Gráficos dinámicos en tiempo real
- **Requests** - Consultas HTTP a APIs
- **Threading** - Ejecución en segundo plano

---

## 📦 **Instalación Rápida**

### **1. Clonar el Repositorio**
```bash
git clone https://github.com/tu-usuario/termostato-autonomo.git
cd termostato-autonomo
```

### **2. Crear Entorno Virtual** (Recomendado)
```bash
python -m venv venv
# Windows
venv\Scripts\activate
# Linux/macOS  
source venv/bin/activate
```

### **3. Instalar Dependencias**
```bash
pip install -r requirements.txt
```

### **4. Configurar API Keys** (Opcional)
Edita `config.py` con tu clave de OpenWeather:
```python
APP_CONFIG = {
    "API_KEY": "tu_api_key_aqui",  # 👈 Pega tu key de OpenWeather
    "CIUDAD": "Lima,PE",            # 👈 Tu ciudad
    "TEMP_MIN": 20.0,               # 👈 Temperatura mínima deseada
    "TEMP_MAX": 24.0,               # 👈 Temperatura máxima deseada
    "HISTERESIS": 1.0               # 👈 Margen de control
}
```

### **5. Ejecutar**
```bash
python main.py
```

---

## 🗂️ **Estructura del Proyecto**

```
termostato-autonomo/
│
├── 📄 main.py                    # 🚀 Punto de entrada principal
├── ⚙️ config.py                  # 🔧 Configuración del sistema
├── 📋 requirements.txt           # 📦 Dependencias de Python
├── 📖 README.md                  # 📚 Este archivo
│
├── 🎮 controller/                # 🧠 Lógica de control
│   ├── __init__.py
│   ├── sensors.py               # 🌡️ Simulación de sensores
│   ├── actuators.py             # 🔌 Control de actuadores  
│   └── thermostat.py            # 🎯 Algoritmo principal
│
├── 🖥️ gui/                       # 🎨 Interfaz gráfica
│   ├── __init__.py
│   ├── app.py                   # 🪟 Ventana principal
│   ├── widgets.py               # 🎛️ Componentes visuales
│   ├── lcd_display.py           # 📟 Simulación LCD 16x2
│   └── led_rgb.py               # 🌈 LED RGB simulado
│
├── 🔧 utils/                     # 🛠️ Utilidades
│   ├── __init__.py  
│   ├── api_client.py            # 🌐 Cliente para APIs
│   ├── logger.py                # 📝 Sistema de logs
│   └── helpers.py               # 🎭 Funciones auxiliares
│
├── 🎨 assets/                    # 🖼️ Recursos gráficos
│   ├── icons/                   # 🔷 Íconos del sistema
│   └── images/                  # 🖼️ Imágenes adicionales
│
└── 📊 data/                      # 💾 Datos generados
    ├── logs/                    # 📜 Archivos de log
    ├── cache/                   # 💽 Caché de APIs
    └── history.csv              # 📈 Historial de temperaturas
```

---

## 🚀 **Guía de Uso**

### **🔑 Obtener API Key de OpenWeather (Gratis)**

1. 📝 **Regístrate** en [OpenWeatherMap](https://home.openweathermap.org/users/sign_up)
2. 🔑 **Obtén tu API Key** desde el [panel](https://home.openweathermap.org/api_keys)
3. ⚙️ **Pégala** en `config.py`
4. ✅ **Listo** - Tienes 60 peticiones/minuto gratis

### **🎮 Controles Principales**

| Control | Función | Descripción |
|---------|---------|-------------|
| **🟢 ON/OFF** | Encender/Apagar | Activa/desactiva el sistema de control |
| **🔴 EMERGENCY** | Parada de emergencia | Detiene todos los actuadores inmediatamente |
| **📡 SOURCE** | Fuente de datos | Cambia entre API y sensores simulados |
| **📊 GRAPH** | Gráfico | Muestra/oculta el gráfico de temperatura |

### **📊 Estados del Sistema**

| Estado | LED | Pantalla LCD | Acción |
|--------|-----|--------------|--------|
| **❄️ Frío** | 🔵 Azul | `CALEFACTOR: ON` | Calefacción activa |
| **✅ Óptimo** | 🟢 Verde | `SISTEMA: OK` | Standby |
| **🔥 Calor** | 🔴 Rojo | `VENTILADOR: ON` | Ventilación activa |
| **⚠️ Alarma** | 🟡 Parpadeo | `ALERTA TEMP!` | Buzzer + notificación |

---

## ⚙️ **Configuración Avanzada**

### **📝 Archivo `config.py` Completo**
```python
APP_CONFIG = {
    # 🌐 APIs Externas
    "API_KEY": "tu_openweather_key",
    "CIUDAD": "Cusco,PE",
    "BACKUP_API": "open-meteo",  # Fallback si falla OpenWeather
    
    # 🎯 Control Térmico  
    "TEMP_OBJETIVO": 22.0,       # Temperatura ideal
    "TEMP_MIN": 20.0,            # Mínima confortable
    "TEMP_MAX": 24.0,            # Máxima confortable
    "HISTERESIS": 1.5,           # Margen para evitar oscilaciones
    
    # ⚠️ Alarmas
    "TEMP_CRITICA_MIN": 10.0,    # Alarma por frío extremo
    "TEMP_CRITICA_MAX": 35.0,    # Alarma por calor extremo
    
    # ⏱️ Intervalos de tiempo
    "UPDATE_INTERVAL": 5,         # Segundos entre lecturas
    "API_CACHE_TIME": 300,       # Cache de API en segundos
    
    # 🎨 Interfaz
    "THEME": "dark",             # light/dark
    "WINDOW_SIZE": "800x600",
    "ENABLE_SOUND": True,        # Sonidos del buzzer
}
```

### **🔌 Sensores Disponibles**
```python
SENSORES_VIRTUALES = {
    "DS18B20": {
        "precision": 0.1,
        "rango": (-55, 125),
        "tiempo_respuesta": 0.75
    },
    "LM35": {
        "precision": 0.5, 
        "rango": (-40, 110),
        "tiempo_respuesta": 0.1
    },
    "DHT22": {
        "precision": 0.1,
        "rango": (-40, 80), 
        "tiempo_respuesta": 2.0,
        "include_humidity": True
    }
}
```

---

## 📊 **Capturas de Pantalla**

### **🖥️ Interfaz Principal**

![img.png](img.png)

### **🖥️ Verificar la temperatura**

![img_1.png](img_1.png)

### **🖥️ Verificar la temperatura simulacion**
![img_2.png](img_2.png)

### **🖥️ Estadisticas**

![img_3.png](img_3.png)


![img_4.png](img_4.png)

![img_5.png](img_5.png)
---

## 🔧 **Ejemplos de Código**

### **🌡️ Lectura de Temperatura**
```python
from controller.sensors import TemperatureSensor

# Crear sensor virtual DS18B20
sensor = TemperatureSensor(type="DS18B20")
temp = sensor.read_temperature()
print(f"Temperatura: {temp}°C")

# Usar API de OpenWeather
from utils.api_client import WeatherAPI
api = WeatherAPI()
temp_api = api.get_temperature("Lima,PE")
print(f"Temperatura API: {temp_api}°C")
```

### **🎛️ Control de Actuadores**
```python
from controller.actuators import Heater, Fan, Buzzer

# Crear actuadores
calefactor = Heater()
ventilador = Fan() 
buzzer = Buzzer()

# Control básico
if temperatura < 20:
    calefactor.turn_on()
    ventilador.turn_off()
elif temperatura > 25:
    calefactor.turn_off()
    ventilador.turn_on()
    buzzer.beep(pattern="warning")
```

### **📟 Actualizar LCD**
```python
from gui.lcd_display import LCDDisplay

lcd = LCDDisplay(rows=2, cols=16)
lcd.clear()
lcd.write(0, 0, f"Temp: {temp:.1f}°C")
lcd.write(1, 0, f"Estado: {estado}")
```

---

## 🧪 **Testing**

### **🧪 Ejecutar Tests**
```bash
python -m pytest tests/ -v
```

### **📊 Generar Reporte de Cobertura**
```bash
coverage run -m pytest
coverage report
coverage html  # Genera reporte HTML
```

---

## 🤝 **Contribuir**

¡Las contribuciones son bienvenidas! 

### **📋 Pasos para contribuir:**
1. 🍴 **Fork** el repositorio
2. 🌿 **Crea** una rama para tu feature (`git checkout -b feature/nueva-funcionalidad`)
3. 💾 **Commit** tus cambios (`git commit -m 'Añadir nueva funcionalidad'`)
4. 📤 **Push** a la rama (`git push origin feature/nueva-funcionalidad`)
5. 📨 **Abre** un Pull Request

### **🐛 Reportar Bugs**
- Usa las [GitHub Issues](https://github.com/tu-usuario/termostato-autonomo/issues)
- Incluye detalles del error y pasos para reproducirlo
- Adjunta logs si es posible

---

## 🗺️ **Roadmap**

### **✅ Versión Actual (v2.0)**
- ✅ Interfaz gráfica completa
- ✅ APIs de clima integradas
- ✅ Control por histéresis
- ✅ Sensores virtuales
- ✅ Sistema de alarmas

### **🚧 Próxima Versión (v2.1)**
- 🔄 Auto-actualización de software
- 📱 App móvil complementaria
- 🏠 Integración con Home Assistant
- 📧 Notificaciones por email/WhatsApp

### **🔮 Futuro (v3.0)**
- 🤖 **Machine Learning** para predicción de temperatura  
- 🌐 **MQTT** para control remoto IoT
- 💾 **Base de datos** para históricos extensos
- 🔋 **Simulación de consumo** energético
- 🌐 **Dashboard web** con Flask/FastAPI

---

## ❓ **FAQ (Preguntas Frecuentes)**

### **🔑 ¿Necesito API Key para usar el sistema?**
No es obligatorio. Puedes usar sensores virtuales o la API gratuita de Open-Meteo. Solo OpenWeather requiere registro.

### **💻 ¿En qué sistemas operativos funciona?**
Compatible con **Windows**, **Linux** y **macOS**. Solo necesitas Python 3.8+.

### **📊 ¿Puedo exportar los datos históricos?**
Sí, los datos se guardan automáticamente en `data/history.csv` y puedes exportarlos a Excel.

### **🔧 ¿Cómo añado un nuevo sensor?**
Edita `controller/sensors.py` y agrega tu sensor siguiendo el patrón existente:
```python
class NuevoSensor(BaseSensor):
    def read_temperature(self):
        return tu_logica_aqui()
```

---

## 📄 **Licencia**

Este proyecto está bajo la licencia **MIT**. Consulta el archivo [LICENSE](LICENSE) para más detalles.

---

## 👨‍💻 **Autor**

**Eliazar Noa Llasccanoa**  
🔗 GitHub: [@tu-usuario](https://github.com/EliazarNoaLlas)  
📧 Email: 193003@unsaac.edu.pe  
💼 LinkedIn: [eliazar-noa-llasccanoa](https://www.linkedin.com/in/eliazar-noa-llasccanoa-573447349/)

---

## 🙏 **Agradecimientos**

- 🌍 [OpenWeatherMap](https://openweathermap.org) por su excelente API gratuita
- 🌤️ [Open-Meteo](https://open-meteo.com) por el servicio meteorológico sin restricciones
- 🐍 Comunidad de **Python** por las increíbles librerías
- 🎨 [CustomTkinter](https://github.com/TomSchimansky/CustomTkinter) por la interfaz moderna

---

<div align="center">

**⭐ Si te gusta este proyecto, ¡dale una estrella en GitHub! ⭐**

[![GitHub stars](https://img.shields.io/github/stars/tu-usuario/termostato-autonomo.svg?style=social&label=Star)](https://github.com/tu-usuario/termostato-autonomo)

---

*Hecho con ❤️ y ☕ en Perú 🇵🇪*

</div>