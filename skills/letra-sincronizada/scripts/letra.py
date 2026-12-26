#!/usr/bin/env python3
"""Consigue la letra de una canción con el tiempo de cada verso.

Uso:
    python letra.py <carpeta de la canción> [--artista A] [--titulo T] [--elige N] [--rehacer]
    python letra.py <carpeta de la canción> --transcribir [--idioma es] [--modelo large-v2]

Modo normal: busca la letra sincronizada en LRCLIB (https://lrclib.net, gratis y sin cuenta).
    Solo envía el artista y el título. Si la carpeta se llama «Artista - Título», los saca de ahí.
Modo --transcribir: si LRCLIB no la tiene, escucha pistas/vocals.mp3 con Whisper (stable-ts).
    Si en la carpeta hay un letra.txt con la letra correcta, no transcribe: solo la coloca en
    el tiempo (alineación), que sale mucho mejor. Guarda también el tiempo de cada palabra.

Deja en la carpeta:
    letra.lrc             versos con su minuto: [01:23.45] texto
    letra.txt             letra sin tiempos, por estrofas
    letra_palabras.json   solo con --transcribir: tiempo de cada palabra
"""
import argparse
import json
import re
import subprocess
import sys
import urllib.parse
import urllib.request
from pathlib import Path

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass


def duracion(audio: Path) -> float | None:
    try:
        r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                            "-of", "csv=p=0", str(audio)], capture_output=True, text=True)
        return float(r.stdout.strip())
    except Exception:
        return None


def marca(t: float) -> str:
    t = max(t, 0)
    return f"[{int(t // 60):02d}:{t % 60:05.2f}]"


def busca_en_lrclib(artista: str, titulo: str) -> list:
    consulta = {"track_name": titulo}
    if artista:
        consulta["artist_name"] = artista
    url = "https://lrclib.net/api/search?" + urllib.parse.urlencode(consulta)
    pet = urllib.request.Request(url, headers={"User-Agent": "karaokizador/1.0"})
    with urllib.request.urlopen(pet, timeout=30) as r:
        return json.load(r)


def desde_lrclib(carpeta: Path, artista: str, titulo: str, elige: int = 1):
    print(f"  Buscando en LRCLIB: {artista or '(sin artista)'} - {titulo}")
    try:
        resultados = busca_en_lrclib(artista, titulo)
    except Exception as e:
        sys.exit(f"[ERROR] No he podido consultar LRCLIB ({e}).")
    con_tiempos = [r for r in resultados if r.get("syncedLyrics")]
    if not con_tiempos:
        if any(r.get("plainLyrics") for r in resultados):
            mejor = next(r for r in resultados if r.get("plainLyrics"))
            (carpeta / "letra.txt").write_text(mejor["plainLyrics"].replace("\r", "").strip() + "\n",
                                               encoding="utf-8")
            sys.exit("[AVISO] LRCLIB solo tiene la letra sin tiempos: la he guardado en letra.txt. "
                     "Para ponerle tiempos, repite con --transcribir.")
        sys.exit("[AVISO] LRCLIB no tiene esta canción. Revisa artista y título, o usa --transcribir "
                 "(mejor si antes escribes la letra en letra.txt).")

    dur = duracion(carpeta / "original.mp3")
    if dur:
        con_tiempos.sort(key=lambda r: abs((r.get("duration") or 0) - dur))
    if len(con_tiempos) > 1:
        print("  Versiones con tiempos en LRCLIB (la primera es la que más se parece en duración):")
        for i, r in enumerate(con_tiempos[:6], 1):
            print(f"    {i}. {r.get('artistName')} - {r.get('trackName')} · {r.get('albumName')} "
                  f"· {r.get('duration') or 0:.0f} s")
    if elige > len(con_tiempos):
        sys.exit(f"[ERROR] --elige {elige}: solo hay {len(con_tiempos)} versiones.")
    mejor = con_tiempos[elige - 1]
    (carpeta / "letra.lrc").write_text(mejor["syncedLyrics"].replace("\r", "").strip() + "\n",
                                       encoding="utf-8")
    plano = (mejor.get("plainLyrics") or "").replace("\r", "").strip()
    if plano and not (carpeta / "letra.txt").exists():
        (carpeta / "letra.txt").write_text(plano + "\n", encoding="utf-8")

    print(f"  [hecho] letra.lrc  ·  {mejor.get('artistName')} - {mejor.get('trackName')} "
          f"({mejor.get('albumName')})")
    if dur and mejor.get("duration"):
        dif = dur - mejor["duration"]
        print(f"  Duración: tu audio {dur:.0f} s, la letra está hecha para {mejor['duration']:.0f} s "
              f"(diferencia {dif:+.1f} s).")
        if abs(dif) > 2:
            print("  [AVISO] No es la misma versión: la letra puede ir adelantada o atrasada. "
                  "Compruébalo en el vídeo y corrige con --desfase en karaoke.py.")


def desde_whisper(carpeta: Path, idioma: str, modelo: str):
    voz = carpeta / "pistas" / "vocals.mp3"
    if not voz.exists():
        sys.exit(f"[ERROR] Falta {voz}. Separa antes las pistas (skill separar-pistas).")
    try:
        import stable_whisper
    except ImportError:
        sys.exit("[ERROR] Falta stable-ts: python -m pip install stable-ts")

    texto = carpeta / "letra.txt"
    print(f"  Cargando el modelo de Whisper «{modelo}» (la primera vez se descarga)…")
    m = stable_whisper.load_model(modelo)
    if texto.exists():
        print("  Colocando letra.txt en el tiempo (alineación). Paciencia: sin tarjeta gráfica es lento.")
        lineas = [l.strip() for l in texto.read_text(encoding="utf-8").splitlines() if l.strip()]
        res = m.align(str(voz), "\n".join(lineas), language=idioma, original_split=True)
    else:
        print("  Transcribiendo la voz. Paciencia: sin tarjeta gráfica es lento.")
        res = m.transcribe(str(voz), language=idioma, word_timestamps=True, vad=True, regroup=True)

    versos = []
    for seg in res.segments:
        palabras = [{"palabra": w.word.strip(), "inicio": round(w.start, 3), "fin": round(w.end, 3)}
                    for w in seg.words if w.word.strip()]
        if palabras:
            versos.append({"inicio": round(seg.start, 3), "fin": round(seg.end, 3),
                           "texto": seg.text.strip(), "palabras": palabras})
    if not versos:
        sys.exit("[ERROR] Whisper no ha encontrado voz en la pista.")

    (carpeta / "letra_palabras.json").write_text(
        json.dumps(versos, ensure_ascii=False, indent=1), encoding="utf-8")
    lrc = []
    for i, v in enumerate(versos):
        lrc.append(f"{marca(v['inicio'])} {v['texto']}")
        sig = versos[i + 1]["inicio"] if i + 1 < len(versos) else None
        if sig is None or sig - v["fin"] > 3:      # silencio largo: línea vacía
            lrc.append(marca(v["fin"]))
    (carpeta / "letra.lrc").write_text("\n".join(lrc) + "\n", encoding="utf-8")
    if not texto.exists():
        texto.write_text("\n".join(v["texto"] for v in versos) + "\n", encoding="utf-8")
        print("  [AVISO] La letra es la que ha entendido Whisper: repásala. Si la corriges en "
              "letra.txt, borra letra.lrc y repite para alinearla.")
    print(f"  [hecho] letra.lrc y letra_palabras.json ({len(versos)} versos)")


def main():
    p = argparse.ArgumentParser(description="Consigue la letra sincronizada de una canción.")
    p.add_argument("carpeta", help="carpeta de la canción (la que crea separar.py)")
    p.add_argument("--artista")
    p.add_argument("--titulo")
    p.add_argument("--transcribir", action="store_true", help="usar Whisper sobre la pista de voz")
    p.add_argument("--idioma", default="es", help="idioma de la canción para Whisper: es, en, ca… (por defecto es)")
    p.add_argument("--modelo", default="large-v2", help="modelo de Whisper (medium es más rápido y algo peor)")
    p.add_argument("--elige", type=int, default=1, help="número de la versión de LRCLIB a usar (ver la lista que imprime)")
    p.add_argument("--rehacer", action="store_true", help="sobrescribe letra.lrc si ya existe")
    a = p.parse_args()

    carpeta = Path(a.carpeta).expanduser()
    if not carpeta.is_dir():
        sys.exit(f"[ERROR] No existe la carpeta {carpeta}")
    print(f"\n== Letra sincronizada ==\n  Canción: {carpeta.name}")
    if (carpeta / "letra.lrc").exists() and not a.rehacer:
        sys.exit("  [ya estaba] letra.lrc. Usa --rehacer para sustituirla.")

    if a.transcribir:
        desde_whisper(carpeta, a.idioma, a.modelo)
    else:
        artista, titulo = a.artista, a.titulo
        if not titulo:
            partes = re.split(r"\s+[-–—]\s+", carpeta.name, maxsplit=1)
            if len(partes) == 2:
                artista, titulo = artista or partes[0], partes[1]
            else:
                titulo = carpeta.name
        titulo = re.sub(r"\s*[\(\[].*?[\)\]]", "", titulo).strip() or titulo
        desde_lrclib(carpeta, artista or "", titulo, max(1, a.elige))


if __name__ == "__main__":
    main()
