#!/usr/bin/env python3
"""Sube o baja el tono de una canción (y, si se quiere, la velocidad) sin que suene a ardilla.

Uso:
    python transponer.py <carpeta de la canción> --semitonos N [--tempo F]

    --semitonos   2 = un tono arriba, -1 = medio tono abajo, 0 = no cambia el tono
    --tempo       1 = igual; 0.9 = un 10 % más lenta; 1.1 = un 10 % más rápida

Si la canción tiene las pistas separadas (carpeta pistas/), transpone voz, bajo y resto por
separado y deja la batería sin transponer: suena mucho más natural. Si no, transpone
original.mp3 entero.

Deja una subcarpeta, por ejemplo tono_+2/, con:
    sin_voz.mp3   con_voz.mp3   y letra.lrc (con los tiempos corregidos si cambió el tempo)
"""
import argparse
import re
import subprocess
import sys
from pathlib import Path

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass


def filtro(semitonos: float, tempo: float, percusion=False, voz=False) -> str:
    """Filtro rubberband de ffmpeg para una pista."""
    op = []
    if semitonos and not percusion:
        op += [f"pitch={2 ** (semitonos / 12):.6f}", "pitchq=quality"]
        if voz:
            op.append("formant=preserved")
    if tempo != 1:
        op.append(f"tempo={tempo:.6f}")
    if percusion:
        op.append("transients=crisp")
    return "rubberband=" + ":".join(op) if (semitonos and not percusion) or tempo != 1 else "anull"


def mezcla(entradas: list, filtros: list, salida: Path):
    cmd = ["ffmpeg", "-nostdin", "-v", "error", "-y"]
    for f in entradas:
        cmd += ["-i", str(f)]
    grafo = ";".join(f"[{i}:a]{flt}[p{i}]" for i, flt in enumerate(filtros))
    grafo += ";" + "".join(f"[p{i}]" for i in range(len(entradas)))
    grafo += f"amix=inputs={len(entradas)}:normalize=0,alimiter=limit=0.95:level=disabled[m]"
    cmd += ["-filter_complex", grafo, "-map", "[m]", "-ar", "44100", "-b:a", "320k", str(salida)]
    if subprocess.run(cmd).returncode != 0:
        sys.exit("[ERROR] ffmpeg ha fallado. ¿Tu ffmpeg trae el filtro rubberband? "
                 "Compruébalo con: ffmpeg -filters | findstr rubberband  (en Mac/Linux: grep)")
    print(f"  [hecho] {salida.parent.name}/{salida.name}")


def escala_lrc(origen: Path, destino: Path, tempo: float):
    def cambia(m):
        t = (int(m.group(1)) * 60 + float(m.group(2))) / tempo
        return f"[{int(t // 60):02d}:{t % 60:05.2f}]"
    destino.write_text(re.sub(r"\[(\d+):(\d+(?:\.\d+)?)\]", cambia,
                              origen.read_text(encoding="utf-8-sig")), encoding="utf-8")
    print(f"  [hecho] {destino.parent.name}/{destino.name}")


def main():
    p = argparse.ArgumentParser(description="Cambia el tono (y el tempo) de una canción.")
    p.add_argument("carpeta", help="carpeta de la canción")
    p.add_argument("--semitonos", type=float, default=0, help="2 = un tono arriba, -1 = medio tono abajo")
    p.add_argument("--tempo", type=float, default=1.0, help="1 = igual, 0.9 = 10 %% más lenta")
    a = p.parse_args()

    carpeta = Path(a.carpeta).expanduser().resolve()
    if not carpeta.is_dir():
        sys.exit(f"[ERROR] No existe la carpeta {carpeta}")
    if a.semitonos == 0 and a.tempo == 1:
        sys.exit("[ERROR] Indica --semitonos y/o --tempo.")
    if not 0.5 <= a.tempo <= 2:
        sys.exit("[ERROR] --tempo tiene que estar entre 0.5 y 2.")

    nombre = []
    if a.semitonos:
        nombre.append(f"tono_{a.semitonos:+g}")
    if a.tempo != 1:
        nombre.append(f"tempo_{a.tempo:g}")
    destino = carpeta / "_".join(nombre)
    destino.mkdir(exist_ok=True)

    print(f"\n== Cambiar tono ==\n  Canción: {carpeta.name}\n  Cambio:  {a.semitonos:+g} semitonos, tempo ×{a.tempo:g}")
    pistas = sorted((carpeta / "pistas").glob("*.mp3"))
    if pistas:
        print(f"  Con las pistas separadas ({', '.join(f.stem for f in pistas)}); la batería no se transpone.")
        flt = {f: filtro(a.semitonos, a.tempo, percusion=f.stem == "drums", voz=f.stem == "vocals")
               for f in pistas}
        sin_voz = [f for f in pistas if f.stem != "vocals"]
        mezcla(sin_voz, [flt[f] for f in sin_voz], destino / "sin_voz.mp3")
        mezcla(pistas, [flt[f] for f in pistas], destino / "con_voz.mp3")
    else:
        original = carpeta / "original.mp3"
        if not original.exists():
            sys.exit(f"[ERROR] No hay ni pistas/ ni original.mp3 en {carpeta}")
        print("  Sin pistas separadas: se transpone la canción entera (la batería sonará algo rara).")
        mezcla([original], [filtro(a.semitonos, a.tempo)], destino / "con_voz.mp3")

    lrc = carpeta / "letra.lrc"
    if lrc.exists():
        escala_lrc(lrc, destino / "letra.lrc", a.tempo)

    print(f"\n== Listo ==\n  {destino}")
    if lrc.exists() and pistas:
        print(f'  Para el vídeo karaoke en este tono:\n    karaoke.py "{carpeta}" '
              f'--audio "{destino.name}/sin_voz.mp3" --letra "{destino.name}/letra.lrc" '
              f'--salida "{destino.name}/karaoke.mp4"')


if __name__ == "__main__":
    main()
