# Instalación

Hace falta instalar cuatro cosas, una sola vez: Python, ffmpeg, Deno y las librerías. Ocupa unos 3 GB (casi todo es el programa que separa las pistas).

Si usas un asistente de IA con acceso a tu ordenador (Claude Code, Codex…), puedes pedirle: «instala lo que pide docs/instalacion.md y ejecuta comprobar.py». Si prefieres hacerlo tú, estos son los pasos.

## 1. Descargar este repositorio

Con git:

```bash
git clone https://github.com/dev-intia/karaokizador.git
cd karaokizador
```

Sin git: en la página del repositorio, botón verde **Code → Download ZIP**, y descomprime.

## 2. Python (3.10 o posterior)

- **Windows**: abre *Terminal* (o *PowerShell*) y escribe `winget install Python.Python.3.12`. O descárgalo de https://www.python.org/downloads/ y, al instalar, marca **«Add python.exe to PATH»**.
- **Mac**: `brew install python` (si no tienes Homebrew: https://brew.sh).
- **Linux** (Ubuntu/Debian): `sudo apt install python3 python3-pip python3-venv`.

Comprueba: `python --version` (en Mac y Linux, `python3 --version`).

## 3. ffmpeg

- **Windows**: `winget install Gyan.FFmpeg` y **cierra y vuelve a abrir la terminal**.
- **Mac**: `brew install ffmpeg`.
- **Linux**: `sudo apt install ffmpeg`.

Comprueba: `ffmpeg -version`.

## 4. Deno (para las descargas de YouTube)

YouTube exige a los programas de descarga un pequeño motor de JavaScript. El recomendado es Deno:

- **Windows**: `winget install DenoLand.Deno` y vuelve a abrir la terminal.
- **Mac**: `brew install deno`.
- **Linux**: `curl -fsSL https://deno.land/install.sh | sh`.

Si ya tienes Node.js instalado, no hace falta: las herramientas lo usan en su lugar. Y si solo vas a trabajar con archivos de audio que ya tienes, puedes saltarte este paso.

## 5. Las librerías

Desde la carpeta del repositorio:

```bash
python -m pip install -r requirements.txt
```

Tarda unos minutos. Con eso funciona todo menos dos cosas opcionales, que puedes instalar más adelante:

```bash
python -m pip install -r requirements-opcional.txt
```

- `librosa`: para la skill *analizar-cancion* (tempo, tono y acordes).
- `stable-ts`: para sacar la letra con Whisper cuando no está en LRCLIB.

En Mac y Linux, si `pip` se queja de «externally-managed-environment», crea antes un entorno propio y actívalo cada vez que vayas a usar las herramientas:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

## 6. Comprobar

```bash
python comprobar.py
```

Te dice qué está bien y qué falta, con la orden para arreglarlo.

## Problemas frecuentes

| Problema | Solución |
|---|---|
| «python no se reconoce como un comando» (Windows) | Reinstala Python marcando «Add python.exe to PATH», o usa `py` en lugar de `python`. |
| «No encuentro ffmpeg» justo después de instalarlo | Cierra la terminal y ábrela de nuevo. |
| Falla la descarga de YouTube (error 403 o «No supported JavaScript runtime») | YouTube cambia a menudo y rechaza las versiones viejas: `python -m pip install -U "yt-dlp[default]"`. Comprueba también que tienes Deno o Node (paso 4). Conviene actualizar cada pocos meses. |
| Demucs falla al guardar o leer audio | Comprueba que `ffmpeg -version` funciona en esa misma terminal. Si sigue fallando: `python -m pip install -U demucs soundfile`. |
| El cambio de tono dice que falta `rubberband` | Tu ffmpeg es una versión recortada. En Windows instala la de `winget install Gyan.FFmpeg`; en Mac, la de Homebrew. |
| Va muy lento | Es normal sin tarjeta gráfica. Con una NVIDIA, instala PyTorch con CUDA siguiendo https://pytorch.org/get-started/locally/ y Demucs y Whisper la usarán solos. |
| La primera vez tarda mucho más | Demucs y Whisper descargan sus modelos la primera vez (de cientos de MB a 3 GB). Solo pasa una vez. |
