#!/usr/bin/env python3
"""Hace un vídeo de karaoke con la letra de una canción.

Uso:
    python karaoke.py <carpeta de la canción> [--audio sin_voz.mp3] [--desfase SEGUNDOS]
                      [--titulo "Título · Artista"] [--palabras] [--salida karaoke.mp4]

Necesita en la carpeta el audio (por defecto sin_voz.mp3) y letra.lrc.

En pantalla: el verso que toca, en grande y en color; debajo, los dos siguientes; encima, el
anterior. En las partes instrumentales enseña lo que viene y una cuenta atrás 3-2-1.
Con --palabras (si existe letra_palabras.json) el verso se va coloreando palabra a palabra.

--desfase mueve toda la letra: positivo la retrasa, negativo la adelanta. Hace falta cuando la
letra se hizo para otra versión de la canción (otra intro, otro máster).
"""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

ADELANTO = 0.15          # el verso aparece un pelín antes de cantarse
COLOR_ACTIVO = "&H0040D0FF"   # ámbar (formato ASS: AABBGGRR)
FONDO = "0x101820"


def duracion(audio: Path) -> float:
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                        "-of", "csv=p=0", str(audio)], capture_output=True, text=True)
    try:
        return float(r.stdout.strip())
    except ValueError:
        sys.exit(f"[ERROR] No puedo leer el audio {audio}. ¿Está instalado ffmpeg?")


def lee_lrc(ruta: Path) -> list:
    """Devuelve [[segundos, texto], …]; texto vacío = silencio."""
    versos = []
    for linea in ruta.read_text(encoding="utf-8-sig").splitlines():
        marcas = re.findall(r"\[(\d+):(\d+(?:[.:]\d+)?)\]", linea)
        if not marcas:
            continue
        texto = re.sub(r"\[\d+:\d+(?:[.:]\d+)?\]", "", linea)
        texto = re.sub(r"<\d+:\d+(?:\.\d+)?>", "", texto).strip()
        for m, s in marcas:
            versos.append([int(m) * 60 + float(s.replace(":", ".")), texto])
    versos.sort(key=lambda v: v[0])
    return versos


def t_ass(t: float) -> str:
    t = max(t, 0)
    return f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}"


def limpia(texto: str) -> str:
    return texto.replace("{", "(").replace("}", ")").replace("\n", " ")


def texto_por_palabras(palabras: list, inicio_linea: float) -> str:
    """Texto con marcas \\kf para que el color avance palabra a palabra."""
    trozos, previo = [], inicio_linea
    for i, w in enumerate(palabras):
        hueco = max(0, round((w["inicio"] - previo) * 100))
        dura = max(1, round((w["fin"] - w["inicio"]) * 100))
        if hueco:
            trozos.append(f"{{\\k{hueco}}}")
        trozos.append(f"{{\\kf{dura}}}{'' if i == 0 else ' '}{limpia(w['palabra'])}")
        previo = w["fin"]
    return "".join(trozos)


def construye_ass(versos: list, dur: float, cabecera: str, por_palabras: dict) -> str:
    lineas = [(a, x) for a, x in versos if x and a < dur]
    silencios = [a for a, x in versos if not x]
    ev = []

    def pon(a, b, estilo, texto):
        if b > a:
            ev.append(f"Dialogue: 0,{t_ass(a)},{t_ass(b)},{estilo},,0,0,0,,{texto}")

    pon(0, dur, "Cab", limpia(cabecera))
    pend = 0.0
    for i, (a0, x) in enumerate(lineas):
        a = max(a0 - ADELANTO, pend)
        sig = lineas[i + 1][0] - ADELANTO if i + 1 < len(lineas) else dur
        b = min([sig] + [z for z in silencios if z > a + .5])
        if sig - b < 3 and sig < dur:
            b = sig
        if b - a > 9 and b == sig:        # verso sin final marcado y hueco largo detrás
            b = a + 6
        if a - pend > 3:                  # parte instrumental: lo que viene y cuenta atrás
            for j in range(2):
                if i + j < len(lineas):
                    pon(pend, a, f"S{j + 1}", limpia(lineas[i + j][1]))
            k = min(3, int(a - pend))
            pon(pend, a - k, "Act", "♪")
            for q in range(k):
                pon(a - k + q, a - k + q + 1, "Cnt", str(k - q))
        elif i:
            pon(a, b, "Ant", limpia(lineas[i - 1][1]))
        if a0 in por_palabras:
            pon(a, b, "Pal", texto_por_palabras(por_palabras[a0], a))
        else:
            pon(a, b, "Act", limpia(x))
        for j in (1, 2):
            if i + j < len(lineas):
                pon(a, b, f"S{j}", limpia(lineas[i + j][1]))
        pend = b
    pon(pend, dur, "Act", "♪")

    def estilo(nombre, tam, color, margen, negrita=0, secundario=None):
        return (f"Style: {nombre},Arial,{tam},{color},{secundario or color},&H00000000,&H00000000,"
                f"{negrita},0,0,0,100,100,0,0,1,0,0,8,60,60,{margen},1")

    estilos = [estilo("Cab", 34, "&H00909090", 40), estilo("Ant", 50, "&H00707070", 240),
               estilo("Act", 88, COLOR_ACTIVO, 390, -1),
               estilo("Pal", 88, COLOR_ACTIVO, 390, -1, "&H00F0F0F0"),
               estilo("Cnt", 110, COLOR_ACTIVO, 380, -1),
               estilo("S1", 60, "&H00F0F0F0", 680), estilo("S2", 54, "&H00A0A0A0", 830)]
    return ("[Script Info]\nScriptType: v4.00+\nPlayResX: 1920\nPlayResY: 1080\nWrapStyle: 0\n\n"
            "[V4+ Styles]\nFormat: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,"
            "BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,"
            "Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding\n" + "\n".join(estilos) +
            "\n\n[Events]\nFormat: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text\n" +
            "\n".join(ev) + "\n")


def main():
    p = argparse.ArgumentParser(description="Hace un vídeo de karaoke.")
    p.add_argument("carpeta", help="carpeta de la canción")
    p.add_argument("--audio", default="sin_voz.mp3", help="audio del vídeo, dentro de la carpeta (por defecto sin_voz.mp3)")
    p.add_argument("--letra", default="letra.lrc", help="archivo .lrc, dentro de la carpeta")
    p.add_argument("--desfase", type=float, default=0.0, help="segundos que se mueve la letra (+ retrasa, - adelanta)")
    p.add_argument("--titulo", help="texto de la cabecera (por defecto, el nombre de la carpeta)")
    p.add_argument("--palabras", action="store_true", help="colorea palabra a palabra con letra_palabras.json")
    p.add_argument("--salida", help="nombre del vídeo (por defecto karaoke.mp4)")
    a = p.parse_args()

    carpeta = Path(a.carpeta).expanduser().resolve()
    audio, letra = carpeta / a.audio, carpeta / a.letra
    for f in (audio, letra):
        if not f.exists():
            sys.exit(f"[ERROR] Falta {f}")
    salida = carpeta / (a.salida or "karaoke.mp4")
    salida.parent.mkdir(parents=True, exist_ok=True)

    print(f"\n== Vídeo karaoke ==\n  Canción: {carpeta.name}\n  Audio:   {a.audio}")
    dur = duracion(audio)
    versos = [[t + a.desfase, x] for t, x in lee_lrc(letra)]
    if not any(x for _, x in versos):
        sys.exit("[ERROR] letra.lrc no tiene versos con tiempo.")

    por_palabras = {}
    if a.palabras:
        f = carpeta / "letra_palabras.json"
        if not f.exists():
            sys.exit("[ERROR] --palabras necesita letra_palabras.json (letra.py --transcribir).")
        datos = json.loads(f.read_text(encoding="utf-8"))
        versos, por_palabras = [], {}
        for i, v in enumerate(datos):
            ini = v["inicio"] + a.desfase
            versos.append([ini, v["texto"]])
            por_palabras[ini] = [{"palabra": w["palabra"], "inicio": w["inicio"] + a.desfase,
                                  "fin": w["fin"] + a.desfase} for w in v["palabras"]]
            sig = datos[i + 1]["inicio"] if i + 1 < len(datos) else None
            if sig is None or sig - v["fin"] > 3:
                versos.append([v["fin"] + a.desfase, ""])

    ass = salida.with_suffix(".ass")
    ass.write_text(construye_ass(versos, dur, a.titulo or carpeta.name, por_palabras), encoding="utf-8")

    print("  Generando el vídeo…")
    r = subprocess.run(
        ["ffmpeg", "-nostdin", "-v", "error", "-y",
         "-f", "lavfi", "-i", f"color=c={FONDO}:s=1920x1080:r=25:d={dur}",
         "-i", str(audio), "-vf", f"ass={ass.name}",
         "-c:v", "libx264", "-preset", "veryfast", "-tune", "stillimage", "-crf", "20",
         "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "256k", "-shortest",
         "-movflags", "+faststart", str(salida)], cwd=ass.parent)
    if r.returncode != 0:
        sys.exit("[ERROR] ffmpeg no ha podido generar el vídeo.")
    n = sum(1 for _, x in versos if x)
    print(f"  [hecho] {salida}  ({dur / 60:.1f} min, {n} versos, {salida.stat().st_size // 1024} KB)")
    print("  Mira el principio, la mitad y el final: si la letra va adelantada o atrasada, "
          "repite con --desfase.")


if __name__ == "__main__":
    main()
