#!/usr/bin/env python3
"""Comprueba que está instalado todo lo que necesitan las skills de Karaokizador.

Uso:  python comprobar.py
"""
import importlib
import os
import shutil
import subprocess
import sys
from pathlib import Path

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

faltan_necesarios = []


def linea(ok: bool, nombre: str, detalle: str, arreglo: str = "", necesario: bool = True):
    print(f"  [{'OK' if ok else ('FALTA' if necesario else 'opcional')}] {nombre:<12} {detalle}")
    if not ok:
        if arreglo:
            print(f"{'':10}→ {arreglo}")
        if necesario:
            faltan_necesarios.append(nombre)


def modulo(nombre: str, paquete: str, para: str, necesario: bool = True):
    try:
        m = importlib.import_module(nombre)
        linea(True, paquete, f"{getattr(m, '__version__', '')}  ({para})".strip())
    except Exception:
        linea(False, paquete, f"({para})", f"python -m pip install {paquete}", necesario)


print("\n== Karaokizador: comprobación ==\n")
v = sys.version_info
linea(v >= (3, 10), "Python", f"{v.major}.{v.minor}.{v.micro}", "Instala Python 3.10 o posterior (docs/instalacion.md)")

if shutil.which("ffmpeg") and shutil.which("ffprobe"):
    filtros = subprocess.run(["ffmpeg", "-hide_banner", "-filters"], capture_output=True, text=True).stdout
    linea(True, "ffmpeg", "instalado")
    linea(" rubberband " in filtros, "rubberband", "(cambio de tono)",
          "Tu ffmpeg no trae Rubber Band: instala la versión completa (docs/instalacion.md)", necesario=False)
    linea(" ass " in filtros, "libass", "(letra en el vídeo)",
          "Tu ffmpeg no trae libass: instala la versión completa (docs/instalacion.md)")
else:
    linea(False, "ffmpeg", "", "Instala ffmpeg y vuelve a abrir la terminal (docs/instalacion.md)")

motor = shutil.which("deno") or shutil.which("node")
linea(bool(motor), "Deno o Node", "(lo pide YouTube para descargar)" if not motor else Path(motor).stem,
      "Instala Deno (docs/instalacion.md, «Descargas de YouTube»). Sin él solo podrás usar archivos de audio propios.",
      necesario=False)

print()
modulo("yt_dlp", "yt-dlp", "descargar canciones")
modulo("demucs", "demucs", "separar pistas")
modulo("numpy", "numpy", "cálculo")
modulo("reportlab", "reportlab", "letras en PDF")
modulo("librosa", "librosa", "analizar-cancion", necesario=False)
modulo("stable_whisper", "stable-ts", "letra con Whisper", necesario=False)

base = Path(os.environ.get("KARAOKIZADOR_DIR") or Path.home() / "Karaokizador")
print(f"\n  Las canciones se guardan en: {base}")
if faltan_necesarios:
    print(f"\n  Falta: {', '.join(faltan_necesarios)}. Arréglalo y vuelve a ejecutar esta comprobación.\n")
    sys.exit(1)
print("\n  Todo lo necesario está instalado.\n")
