#!/usr/bin/env python3
"""Descarga una canción (o toma un archivo de audio) y la separa en pistas con Demucs.

Uso:
    python separar.py "<enlace de YouTube | artista y título | archivo de audio>"
                      [--nombre "Artista - Título"] [--seis] [--modelo htdemucs_ft]
                      [--base CARPETA]

Deja una carpeta por canción:
    <base>/<Artista - Título>/
        original.mp3
        sin_voz.mp3            (todo menos la voz: la pista para cantar encima)
        pistas/vocals.mp3  drums.mp3  bass.mp3  other.mp3  (y guitar.mp3, piano.mp3 con --seis)

<base> es, por este orden: --base, la variable de entorno KARAOKIZADOR_DIR o ~/Karaokizador.
Si un paso ya está hecho, no lo repite.
"""
import argparse
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

NOMBRES = {"vocals": "voz", "drums": "batería", "bass": "bajo", "other": "resto",
           "guitar": "guitarra", "piano": "piano"}


def carpeta_base(arg=None) -> Path:
    return Path(arg or os.environ.get("KARAOKIZADOR_DIR") or Path.home() / "Karaokizador")


def exige(programa: str):
    if not shutil.which(programa):
        sys.exit(f"[ERROR] No encuentro «{programa}». Mira docs/instalacion.md.")


def nombre_seguro(texto: str) -> str:
    texto = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "", texto)
    return re.sub(r"\s+", " ", texto).strip(" .")[:80] or "cancion"


def ejecuta(cmd, **kw) -> subprocess.CompletedProcess:
    return subprocess.run([str(c) for c in cmd], **kw)


def yt_dlp() -> list:
    """Orden base de yt-dlp. YouTube exige un motor de JavaScript: Deno o, si no está, Node."""
    cmd = [sys.executable, "-m", "yt_dlp", "--no-playlist"]
    if not shutil.which("deno") and shutil.which("node"):
        cmd += ["--js-runtimes", "node"]
    return cmd


AYUDA_YT = ("YouTube cambia a menudo y deja de aceptar las versiones viejas de yt-dlp. Actualízalo: "
            'python -m pip install -U "yt-dlp[default]"   (y mira «Descargas de YouTube» en docs/instalacion.md)')


def titulo_de_youtube(destino: str) -> str:
    r = ejecuta(yt_dlp() + ["--print", "title", destino],
                capture_output=True, text=True, encoding="utf-8", errors="replace")
    lineas = [l for l in r.stdout.splitlines() if l.strip()]
    if r.returncode != 0 or not lineas:
        sys.exit("[ERROR] No he podido leer el título del vídeo. ¿El enlace es correcto? " + AYUDA_YT)
    return lineas[0].strip()


def consigue_original(entrada: str, nombre: str | None, base: Path) -> Path:
    """Devuelve la ruta de original.mp3 dentro de la carpeta de la canción."""
    local = Path(entrada).expanduser()
    if local.is_file():
        carpeta = base / nombre_seguro(nombre or local.stem)
        original = carpeta / "original.mp3"
        if original.exists():
            print(f"  [ya estaba] {original.name}")
            return original
        carpeta.mkdir(parents=True, exist_ok=True)
        if local.suffix.lower() == ".mp3":
            shutil.copyfile(local, original)
        else:
            r = ejecuta(["ffmpeg", "-v", "error", "-y", "-i", local, "-vn", "-q:a", "0", original])
            if r.returncode != 0:
                sys.exit("[ERROR] No he podido convertir el archivo a MP3.")
        print(f"  [hecho] {original.name} (copiado de {local.name})")
        return original

    destino = entrada if re.match(r"https?://", entrada) else f"ytsearch1:{entrada}"
    if not nombre or not re.match(r"https?://", entrada):
        print("  Leyendo el título del vídeo…")
        titulo = titulo_de_youtube(destino)
        print(f"  Vídeo: {titulo}")
        nombre = nombre or titulo
    carpeta = base / nombre_seguro(nombre)
    original = carpeta / "original.mp3"
    if original.exists():
        print(f"  [ya estaba] {original.name}")
        return original
    carpeta.mkdir(parents=True, exist_ok=True)
    print("  Descargando el audio…")
    r = ejecuta(yt_dlp() + ["-x", "--audio-format", "mp3", "--audio-quality", "0",
                            "-o", str(carpeta / "original.%(ext)s"), destino])
    if r.returncode != 0 or not original.exists():
        if carpeta.exists() and not any(carpeta.iterdir()):
            carpeta.rmdir()
        sys.exit("[ERROR] Ha fallado la descarga. " + AYUDA_YT)
    print(f"  [hecho] {original.name}")
    return original


def separa(original: Path, modelo: str) -> Path:
    pistas = original.parent / "pistas"
    if (pistas / "vocals.mp3").exists():
        print(f"  [ya estaban] pistas en {pistas}")
        return pistas
    print(f"  Separando pistas con Demucs ({modelo}). Sin tarjeta gráfica tarda varios minutos…")
    with tempfile.TemporaryDirectory() as tmp:
        r = ejecuta([sys.executable, "-m", "demucs", "-n", modelo, "--mp3", "--mp3-bitrate", "320",
                     "--filename", "{stem}.{ext}", "-o", tmp, original])
        hechas = sorted((Path(tmp) / modelo).glob("*.mp3"))
        if r.returncode != 0 or not hechas:
            sys.exit("[ERROR] Demucs ha fallado. Mira el mensaje de arriba y docs/instalacion.md.")
        pistas.mkdir(exist_ok=True)
        for f in hechas:
            shutil.move(str(f), pistas / f.name)
    print(f"  [hecho] {len(hechas)} pistas")
    return pistas


def mezcla_sin_voz(pistas: Path) -> Path:
    salida = pistas.parent / "sin_voz.mp3"
    if salida.exists():
        print(f"  [ya estaba] {salida.name}")
        return salida
    resto = [f for f in sorted(pistas.glob("*.mp3")) if f.stem != "vocals"]
    cmd = ["ffmpeg", "-v", "error", "-y"]
    for f in resto:
        cmd += ["-i", f]
    cmd += ["-filter_complex", f"amix=inputs={len(resto)}:normalize=0", "-b:a", "320k", salida]
    if ejecuta(cmd).returncode != 0:
        sys.exit("[ERROR] No he podido mezclar la pista sin voz.")
    print(f"  [hecho] {salida.name}")
    return salida


def main():
    p = argparse.ArgumentParser(description="Descarga una canción y la separa en pistas.")
    p.add_argument("entrada", help="enlace de YouTube, «artista título» para buscar, o un archivo de audio")
    p.add_argument("--nombre", help='nombre de la carpeta, mejor «Artista - Título»')
    p.add_argument("--seis", action="store_true", help="separa también guitarra y piano (modelo htdemucs_6s)")
    p.add_argument("--modelo", help="modelo de Demucs (por defecto htdemucs_ft, el de más calidad)")
    p.add_argument("--base", help="carpeta donde se guardan las canciones")
    a = p.parse_args()

    exige("ffmpeg")
    modelo = a.modelo or ("htdemucs_6s" if a.seis else "htdemucs_ft")
    base = carpeta_base(a.base)

    print(f"\n== Separar pistas ==\n  Entrada: {a.entrada}")
    original = consigue_original(a.entrada, a.nombre, base)
    pistas = separa(original, modelo)
    mezcla_sin_voz(pistas)

    print(f"\n== Listo ==\n  Carpeta de la canción: {original.parent}")
    print("    original.mp3   la canción completa")
    print("    sin_voz.mp3    para cantar encima")
    for f in sorted(pistas.glob("*.mp3")):
        print(f"    pistas/{f.name:<12} {NOMBRES.get(f.stem, f.stem)}")


if __name__ == "__main__":
    main()
