# 🗼 The Tower — Bot de Automatización

Bot de automatización para el juego móvil **The Tower: Tower Defense King**, usando ADB + EasyOCR sobre BlueStacks en Windows.

Automatiza el ciclo completo de juego: mejoras por tab (Ataque / Defensa / Utilidad), selección inteligente de ventajas, reclamar recompensas y detección de estado de partida.

---

## 📋 Requisitos

| Componente | Versión recomendada |
|---|---|
| Windows | 10 / 11 |
| Python | 3.10 o superior |
| BlueStacks | 5.x (modo portrait 720×1280) |
| ADB | Incluido con BlueStacks o Android SDK |
| The Tower | Última versión disponible |

---

## ⚙️ Instalación

### 1. Clonar el repositorio

```bash
git clone https://github.com/angelbarba/the-tower-bot.git
cd the-tower-bot
```

### 2. Crear entorno virtual (recomendado)

```bash
python -m venv venv
venv\Scripts\activate
```

### 3. Instalar dependencias

```bash
pip install -r requirements.txt
```

> **Nota:** EasyOCR descarga modelos (~200 MB) en el primer uso. Requiere conexión a internet.

### 4. Habilitar ADB en BlueStacks

1. Abrir BlueStacks → Configuración → Avanzado
2. Activar **Android Debug Bridge (ADB)**
3. Anotar el puerto (por defecto `5555`)

### 5. Conectar ADB

```bash
adb connect 127.0.0.1:5555
adb devices
# Debe aparecer: 127.0.0.1:5555   device
```

### 6. Configurar resolución en BlueStacks

- Resolución: **720 × 1280**
- DPI: **240**
- Orientación: **Portrait (vertical)**

---

## 🚀 Uso

```bash
python run_automation.py
```

### Controles durante la ejecución

| Tecla | Acción |
|---|---|
| `P` | Pausar / Reanudar el bot |
| `Ctrl+C` | Detener completamente |

---

## 🧠 Lógica de selección de ventajas

El bot detecta las ventajas que aparecen en pantalla mediante OCR y toma decisiones automáticas según prioridades configuradas.

### Clasificación de ventajas

| Categoría | Ejemplos |
|---|---|
| ✅ **Buenas** | velocidad de juego, oleadas requeridas, torre dorada, bonus de monedas, todos los bonus, defensa absoluta, porcentaje de defensa, regeneracion de salud |
| ❌ **Evitar** | robavida + fuerza de empuje, salud de jefe + velocidad de jefe, x12 dinero por oleada sin monedas por muertes, x8 salud de jefes, velocidad enemigos + daño aumentado |

### Orden de decisión

```
1. ¿Alguna opción es verde?       → Elegir siempre la verde
2. ¿Una buena vs una mala?        → Elegir buena, descartar mala
3. ¿Ambas son buenas?             → Elegir por lista de prioridad interna
4. ¿Ninguna clasificada?          → Elegir opción 1 (default)
```

### Prioridad entre ventajas buenas

1. velocidad de juego
2. oleadas requeridas
3. torre dorada
4. bonus de monedas / todos los bonus de monedas
5. defensa absoluta
6. porcentaje de defensa
7. regeneracion de salud

---

## 📁 Estructura del proyecto

```
the-tower-bot/
├── run_automation.py      # Bot principal
├── android_device.py      # Interfaz ADB (capturas, taps)
├── requirements.txt       # Dependencias Python
├── ventajas_log.csv       # Log de decisiones (generado en runtime, no incluido)
├── README.md
└── .gitignore
```

---

## 📊 Log de ventajas (`ventajas_log.csv`)

Cada vez que aparece una ventaja, el bot registra la decisión tomada:

```
timestamp, color_op1, texto_op1, color_op2, texto_op2, decision, razon, version
```

Ejemplo:
```
2026-03-09 15:07:32,azul,"porcentaje de defensa +4,12%",azul,"aumenta la velocidad de juego",2,velocidad,v16
```

---

## 🔧 Configuración avanzada

Las coordenadas y regiones de OCR están definidas al inicio de `run_automation.py`:

```python
# Tabs de mejoras
TAB_ATTACK  = (90,  1245)
TAB_DEFENSE = (270, 1245)
TAB_UTILITY = (450, 1245)

# Botones de mejora (4 slots)
BUTTONS = [(300,940),(600,940),(300,1075),(600,1075)]

# Regiones OCR para leer precios
PRICE_REGIONS = [(170,920,350,970),(500,920,695,970),
                 (170,1055,350,1110),(500,1055,695,1110)]

# Primeros N ciclos con clicks múltiples (para gastar monedas acumuladas)
CICLOS_MULTI_CLICK = 5
```

---

## 📦 Dependencias

```
easyocr
opencv-python
numpy
Pillow
pure-python-adb
```

---

## ⚠️ Advertencias

- Este bot es para **uso personal**. No está afiliado ni aprobado por los desarrolladores de The Tower.
- El uso de bots puede violar los términos de servicio del juego. Úsalo bajo tu propia responsabilidad.
- Funciona únicamente en **BlueStacks sobre Windows**. No probado en otros emuladores.

---

## 🐛 Problemas comunes

**ADB no detecta el dispositivo**
```bash
adb kill-server
adb start-server
adb connect 127.0.0.1:5555
```

**EasyOCR muy lento**
- Normal en CPU. La primera ejecución descarga los modelos automáticamente.
- Con GPU NVIDIA: instalar `torch` con soporte CUDA antes de instalar `easyocr`.

**El bot clickea en el lugar equivocado**
- Verificar que BlueStacks está configurado en 720×1280 portrait.
- Verificar que The Tower ocupa la pantalla completa dentro del emulador.

---

## 📜 Licencia

MIT License — libre uso y modificación.
