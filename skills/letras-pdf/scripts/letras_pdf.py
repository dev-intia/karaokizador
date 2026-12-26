#!/usr/bin/env python3
"""Hace un PDF de la letra para imprimir, con una columna en blanco para notas.

Uso:
    python letras_pdf.py <carpeta de canción> [<otra carpeta> …]
                         [--juntar cancionero.pdf] [--pie "Clase de canto"]

Lee letra.txt de cada carpeta (estrofas separadas por una línea en blanco); si no hay, usa
letra.lrc. Deja letra.pdf en cada carpeta. Con --juntar hace además un único PDF con todas,
en el orden en que se han dado.
"""
import argparse
import re
import sys
from pathlib import Path

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

try:
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.utils import simpleSplit
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from reportlab.pdfgen import canvas
except ImportError:
    sys.exit("[ERROR] Falta reportlab: python -m pip install reportlab")

ANCHO, ALTO = A4
CUERPO, INTERLINEA = 12, 21
X_TEXTO, ANCHO_TEXTO, X_NOTAS = 50, 300, 365


def fuentes():
    """Arial o DejaVu si están (acentos y símbolos); si no, las del propio PDF."""
    pares = [("C:/Windows/Fonts/arial.ttf", "C:/Windows/Fonts/arialbd.ttf"),
             ("/Library/Fonts/Arial.ttf", "/Library/Fonts/Arial Bold.ttf"),
             ("/System/Library/Fonts/Supplemental/Arial.ttf", "/System/Library/Fonts/Supplemental/Arial Bold.ttf"),
             ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")]
    for normal, negrita in pares:
        if Path(normal).exists() and Path(negrita).exists():
            pdfmetrics.registerFont(TTFont("Texto", normal))
            pdfmetrics.registerFont(TTFont("Negrita", negrita))
            return "Texto", "Negrita"
    return "Helvetica", "Helvetica-Bold"


def estrofas(carpeta: Path) -> list:
    txt, lrc = carpeta / "letra.txt", carpeta / "letra.lrc"
    if txt.exists():
        texto = txt.read_text(encoding="utf-8-sig").replace("\r", "")
    elif lrc.exists():
        texto = re.sub(r"\[\d+:\d+(?:\.\d+)?\]", "", lrc.read_text(encoding="utf-8-sig")).replace("\r", "")
        texto = "\n".join(l.strip() for l in texto.split("\n"))
    else:
        sys.exit(f"[ERROR] En {carpeta} no hay letra.txt ni letra.lrc (skill letra-sincronizada).")
    bloques = [[l.strip() for l in b.split("\n") if l.strip()] for b in re.split(r"\n\s*\n", texto.strip())]
    return [b for b in bloques if b]


def pinta(c, titulo: str, bloques: list, pie: str, numero: int, f_texto: str, f_negrita: str) -> int:
    pagina = 0
    y = 0

    def cabecera():
        nonlocal pagina, y
        pagina += 1
        c.setFillGray(0)
        c.setFont(f_negrita, 17)
        c.drawString(X_TEXTO, ALTO - 55, titulo + ("" if pagina == 1 else " (cont.)"))
        c.setFont(f_texto, 9)
        c.setFillGray(.4)
        if pie:
            c.drawString(X_TEXTO, ALTO - 70, pie)
        c.drawRightString(ANCHO - 40, 25, f"{numero}.{pagina}")
        c.drawString(X_NOTAS + 10, ALTO - 70, "Notas")
        c.setStrokeGray(.75)
        c.line(X_NOTAS, ALTO - 80, X_NOTAS, 45)
        c.setFillGray(0)
        y = ALTO - 100

    cabecera()
    for bloque in bloques:
        lineas = [("     " if k else "") + trozo
                  for l in bloque for k, trozo in enumerate(simpleSplit(l, f_texto, CUERPO, ANCHO_TEXTO - 10))]
        if y - INTERLINEA * min(len(lineas), 8) < 45:      # no partir estrofas cortas
            c.showPage()
            cabecera()
        for l in lineas:
            if y < 50:
                c.showPage()
                cabecera()
            c.setFont(f_texto, CUERPO)
            c.drawString(X_TEXTO, y, l)
            y -= INTERLINEA
        y -= 11
    c.showPage()
    return pagina


def main():
    p = argparse.ArgumentParser(description="PDF de letras para imprimir.")
    p.add_argument("carpetas", nargs="+", help="una o varias carpetas de canción")
    p.add_argument("--juntar", help="además, un único PDF con todas (ruta del archivo)")
    p.add_argument("--pie", default="", help="texto pequeño bajo el título (grupo, clase, fecha…)")
    a = p.parse_args()

    f_texto, f_negrita = fuentes()
    carpetas = [Path(x).expanduser().resolve() for x in a.carpetas]
    letras = [(c, estrofas(c)) for c in carpetas]

    print("\n== Letras en PDF ==")
    for n, (carpeta, bloques) in enumerate(letras, 1):
        salida = carpeta / "letra.pdf"
        c = canvas.Canvas(str(salida), pagesize=A4)
        c.setTitle(f"{carpeta.name} - letra")
        pags = pinta(c, carpeta.name, bloques, a.pie, n, f_texto, f_negrita)
        c.save()
        print(f"  [hecho] {salida}  ({pags} pág., {len(bloques)} estrofas)")

    if a.juntar:
        salida = Path(a.juntar).expanduser()
        salida.parent.mkdir(parents=True, exist_ok=True)
        c = canvas.Canvas(str(salida), pagesize=A4)
        c.setTitle(salida.stem)
        for n, (carpeta, bloques) in enumerate(letras, 1):
            pinta(c, carpeta.name, bloques, a.pie, n, f_texto, f_negrita)
        c.save()
        print(f"  [hecho] {salida}  ({len(letras)} canciones)")


if __name__ == "__main__":
    main()
