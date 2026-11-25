# Sistema de Reconocimiento Facial para Control de Acceso

Prototipo local para pruebas en casa, con el objetivo de escalar a un edificio residencial.

## Características

- **Base de datos local SQLite** (`data/acceso.db`) para residentes y logs
- **Procesamiento 100% local y offline** (funciona sin internet)
- Compatible con **Windows y Linux**
- **Panel de administración web** (agregar/quitar residentes, ver logs y fotos)
- Registro de múltiples fotos por residente (webcam o subida de imágenes)
- Reconocimiento en tiempo real desde webcam
- **Saludo por voz**: dice “bienvenido <nombre>” cuando reconoce a un residente
- **Anti-spoofing básico** (requiere parpadeo para conceder acceso)
- Guarda **fotos de ingreso** con fecha y hora exacta
- Simulación de desbloqueo de puerta (fácil de conectar a hardware real)

## Requisitos

- Python 3.8+
- Webcam
- **Windows o Linux**

### Instalación de dependencias

#### Linux (Ubuntu/Debian)
```bash
sudo apt update
sudo apt install python3 python3-pip python3-venv cmake build-essential espeak-ng
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

#### Windows
```bash
# Instala Python 3.8+ desde python.org (marca "Add to PATH")
# Instala CMake desde cmake.org y Visual Studio Build Tools si es necesario
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

> `face_recognition` necesita `dlib`. En Windows a veces es más fácil instalar un wheel precompilado o usar conda.

## Uso

### 1. Panel de Administración (recomendado)

```bash
python3 admin.py          # Linux
python admin.py           # Windows
```

Abre en el navegador: **http://127.0.0.1:5000**

- Ver residentes y eliminarlos
- Agregar nuevos subiendo fotos
- Ver historial de accesos y las fotos guardadas

### 2. Registrar residentes (alternativa con webcam)

```bash
python3 enroll.py         # Linux
python enroll.py          # Windows
```

### 3. Iniciar sistema de acceso en vivo

```bash
python3 recognize.py      # Linux
python recognize.py       # Windows
```

- Detecta caras en tiempo real
- Requiere un parpadeo para confirmar que es una persona real
- Saluda por voz: **“bienvenido <nombre>”**
- Guarda foto del ingreso con timestamp
- Presiona **Q** para salir

## Estructura

```
acceso-facial-casa/
├── database.py        # Base de datos local SQLite
├── admin.py           # Panel web de administración
├── enroll.py          # Registro con webcam
├── recognize.py       # Sistema de acceso en vivo
├── requirements.txt
├── .gitignore
├── data/
│   ├── acceso.db      # Base de datos (se crea automáticamente)
│   └── fotos/
├── logs/
│   └── fotos/         # Fotos de cada acceso
└── templates/         # Plantillas del panel
```

## Ajustes

- `TOLERANCE` en `recognize.py` (0.4 más estricto, 0.6 más permisivo)
- Cooldown de desbloqueo y de saludo
- Umbral de parpadeo (`EAR_THRESHOLD`)

## Privacidad

Todo se procesa y almacena localmente en tu computadora.

## Escalado a edificio

Una vez validado en casa:
1. Raspberry Pi o servidor central por puerta
2. Panel web ya incluido para administración
3. Integrar con intercomunicador o app como backup
4. Mejorar anti-spoofing si es necesario
