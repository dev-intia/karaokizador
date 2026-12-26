#!/usr/bin/env python3
"""Mide el tempo, la tonalidad y los acordes de una canción a partir de sus pistas separadas.

Uso:
    python analizar.py <carpeta de la canción> [--bpm 113] [--compas 4]

    --bpm      tempo aproximado, si se conoce: ayuda a no confundirlo con el doble o la mitad
    --compas   pulsos por compás (4 por defecto; 3 para un vals)

Necesita pistas/ (skill separar-pistas). Deja analisis.md en la carpeta con:
    - tempo medio y cómo cambia a lo largo de la canción (las grabaciones no van a metrónomo)
    - tonalidad más probable
    - acorde y nota del bajo cada medio compás, con el minuto

Es una ayuda para el oído, no una partitura: solo distingue acordes mayores y menores (un B7
sale como B) y el compás 1 se supone en el primer pulso detectado.
"""
import argparse
import subprocess
import sys
from pathlib import Path

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

try:
    import librosa
    import numpy as np
except ImportError:
    sys.exit("[ERROR] Falta librosa: python -m pip install librosa")

SR = 22050
NOTAS = "C C# D D# E F F# G G# A A# B".split()
SOLFEO = {"C": "Do", "D": "Re", "E": "Mi", "F": "Fa", "G": "Sol", "A": "La", "B": "Si"}
MAYOR = np.array([6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88])
MENOR = np.array([6.33, 2.68, 3.52, 5.38, 2.60, 3.53, 2.54, 4.75, 3.98, 2.69, 3.34, 3.17])


def carga(archivos: list) -> np.ndarray:
    """Mezcla varios archivos en mono con ffmpeg (no depende de qué formatos lea librosa)."""
    cmd = ["ffmpeg", "-v", "error"]
    for f in archivos:
        cmd += ["-i", str(f)]
    cmd += ["-filter_complex", f"amix=inputs={len(archivos)}:normalize=0",
            "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"]
    r = subprocess.run(cmd, capture_output=True)
    if r.returncode != 0:
        sys.exit("[ERROR] ffmpeg no ha podido leer las pistas.")
    return np.frombuffer(r.stdout, np.float32).copy()


def en_solfeo(acorde: str) -> str:
    menor = acorde.endswith("m")
    nota = acorde[:-1] if menor else acorde
    return SOLFEO[nota[0]] + ("♯" if "#" in nota else "") + (" menor" if menor else " mayor")


def minuto(t: float) -> str:
    return f"{int(t // 60)}:{t % 60:04.1f}"


def main():
    p = argparse.ArgumentParser(description="Tempo, tonalidad y acordes de una canción.")
    p.add_argument("carpeta", help="carpeta de la canción")
    p.add_argument("--bpm", type=float, default=120, help="tempo aproximado de partida")
    p.add_argument("--compas", type=int, default=4, help="pulsos por compás")
    a = p.parse_args()

    carpeta = Path(a.carpeta).expanduser().resolve()
    pistas = {f.stem: f for f in (carpeta / "pistas").glob("*.mp3")}
    if "drums" not in pistas or "bass" not in pistas:
        sys.exit(f"[ERROR] Faltan las pistas en {carpeta / 'pistas'} (skill separar-pistas).")

    print(f"\n== Analizar canción ==\n  Canción: {carpeta.name}\n  Leyendo pistas…")
    bateria = carga([pistas["drums"]])
    bajo = carga([pistas["bass"]])
    armonia = carga([f for n, f in pistas.items() if n not in ("drums", "vocals")])

    # Pulso
    fuerza = librosa.onset.onset_strength(y=bateria + .5 * armonia, sr=SR, hop_length=256)
    tempo, pulsos = librosa.beat.beat_track(onset_envelope=fuerza, sr=SR, hop_length=256,
                                            start_bpm=a.bpm, tightness=400, units="time")
    if len(pulsos) < 16:
        sys.exit("[ERROR] No he encontrado un pulso claro en esta canción.")
    bpm = 60 / float(np.median(np.diff(pulsos)))
    tramos = []
    idx = np.arange(len(pulsos))
    for i in range(0, len(pulsos) - 16, 32):
        j = min(i + 32, len(pulsos))
        pend = np.polyfit(idx[i:j], pulsos[i:j], 1)[0]
        tramos.append((pulsos[i], 60 / pend))

    # Tonalidad
    croma = librosa.feature.chroma_cqt(y=armonia, sr=SR, hop_length=512,
                                       fmin=librosa.note_to_hz("C2"), n_octaves=5)
    croma_bajo = librosa.feature.chroma_cqt(y=bajo, sr=SR, hop_length=512,
                                            fmin=librosa.note_to_hz("C1"), n_octaves=3)
    media = croma.mean(1)
    candidatas = []
    for r in range(12):
        candidatas.append((float(np.corrcoef(media, np.roll(MAYOR, r))[0, 1]), NOTAS[r]))
        candidatas.append((float(np.corrcoef(media, np.roll(MENOR, r))[0, 1]), NOTAS[r] + "m"))
    candidatas.sort(reverse=True)

    # Acordes cada medio compás
    plantillas = {}
    for r in range(12):
        for sufijo, intervalos in (("", (0, 4, 7)), ("m", (0, 3, 7))):
            v = np.zeros(12)
            v[[(r + i) % 12 for i in intervalos]] = 1
            plantillas[NOTAS[r] + sufijo] = v / np.linalg.norm(v)
    nombres = list(plantillas)
    matriz = np.array([plantillas[k] for k in nombres])
    cuadros = librosa.time_to_frames(pulsos, sr=SR, hop_length=512)
    medio = max(1, a.compas // 2)
    acordes = []
    for i in range(0, len(cuadros) - medio, medio):
        c = croma[:, cuadros[i]:cuadros[i + medio]].mean(1)
        b = croma_bajo[:, cuadros[i]:cuadros[i + medio]].mean(1)
        if not np.isfinite(c).all() or np.linalg.norm(c) < 1e-6:
            acordes.append((pulsos[i], "-", "-"))
            continue
        mezcla = c / np.linalg.norm(c) + .5 * b / (np.linalg.norm(b) + 1e-9)
        acordes.append((pulsos[i], nombres[int(np.argmax(matriz @ mezcla))], NOTAS[int(np.argmax(b))]))

    # Informe
    por_fila = 8                       # 8 medios compases = 4 compases por fila
    md = [f"# Análisis de {carpeta.name}", "",
          "Hecho con la skill analizar-cancion. Es una ayuda para el oído: compruébalo tocando.", "",
          "## Tempo", "",
          f"- Tempo medio: **{bpm:.1f} BPM** (duración {len(bateria) / SR / 60:.1f} min, {len(pulsos)} pulsos)",
          f"- Varía entre {min(t for _, t in tramos):.1f} y {max(t for _, t in tramos):.1f} BPM:", "",
          "| Desde | BPM |", "|---|---|"]
    md += [f"| {minuto(t)} | {v:.1f} |" for t, v in tramos]
    md += ["", "## Tonalidad", "",
           f"- Más probable: **{candidatas[0][1]}** ({en_solfeo(candidatas[0][1])})",
           f"- Otras posibles: {', '.join(f'{k} ({en_solfeo(k)})' for _, k in candidatas[1:3])}",
           "- La relativa (p. ej. Do mayor y La menor) comparte notas: decide por el acorde en que descansa la canción.",
           "", "## Acordes", "",
           f"Un acorde cada medio compás (compás de {a.compas}); tras la barra, la nota del bajo. "
           "Cada fila son 4 compases.", "",
           "| Minuto | " + " | ".join(f"{i // 2 + 1}{'' if i % 2 == 0 else '½'}" for i in range(por_fila)) + " |",
           "|---|" + "---|" * por_fila]
    for i in range(0, len(acordes), por_fila):
        fila = acordes[i:i + por_fila]
        celdas = [k if k == n or k == n + "m" else f"{k}/{n}" for _, k, n in fila]
        celdas += [""] * (por_fila - len(celdas))
        md.append(f"| {minuto(fila[0][0])} | " + " | ".join(celdas) + " |")
    salida = carpeta / "analisis.md"
    salida.write_text("\n".join(md) + "\n", encoding="utf-8")

    print(f"  Tempo medio: {bpm:.1f} BPM (entre {min(t for _, t in tramos):.1f} y {max(t for _, t in tramos):.1f})")
    print(f"  Tonalidad:   {candidatas[0][1]} ({en_solfeo(candidatas[0][1])}); "
          f"otras: {candidatas[1][1]}, {candidatas[2][1]}")
    print(f"  [hecho] {salida}")


if __name__ == "__main__":
    main()
