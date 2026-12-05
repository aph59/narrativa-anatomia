#!/usr/bin/env python3
"""Compone poesía en PDF: verso a bandera, sin justificar y sin partir palabras.

    python3 typeset_poesia.py entrada.json salida.pdf

entrada.json:
{
  "titulo": "RIMAS", "autor": "Gustavo Adolfo Bécquer", "subtitulo": "Selección de doce rimas",
  "nota": "...", "colofon": "...",
  "poemas": [{"numero": "I", "estrofas": [[{"t": "verso", "sangria": false}, ...], ...]}]
}

Reglas:
  * A5, Crimson Text 11/16, líneas a la izquierda, sin partición de palabras
  * el verso quebrado lleva la sangría que trae el original (2 em)
  * verso más largo que la caja: se parte con sangría francesa, nunca con guion
  * separación de estrofa: 9 pt; cada poema empieza en página nueva
  * número de rima centrado, en versalitas espaciadas
  * índice de primeros versos al final, con la página real de cada poema
"""
import json
import math
import os
import sys

from reportlab.lib.pagesizes import A5
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.environ.get("NARRATIVA_FONTS", os.path.join(HERE, "..", "fonts"))

W, H = A5
M_TOP, M_BOT = 20 * mm, 22 * mm
M_IN, M_OUT = 18 * mm, 16 * mm
VERSE, LEAD = 11.0, 16.0
INDENT = 2 * VERSE          # sangría del verso quebrado
STANZA_GAP = 9.0


def register_fonts():
    pdfmetrics.registerFont(TTFont("Crimson", os.path.join(FONTS, "CrimsonText-Regular.ttf")))
    pdfmetrics.registerFont(TTFont("Crimson-It", os.path.join(FONTS, "CrimsonText-Italic.ttf")))
    pdfmetrics.registerFont(TTFont("Crimson-Semi", os.path.join(FONTS, "CrimsonText-SemiBold.ttf")))


def main():
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    data = json.load(open(sys.argv[1], encoding="utf-8"))
    register_fonts()

    c = canvas.Canvas(sys.argv[2], pagesize=A5)
    c.setTitle(data["titulo"])
    c.setAuthor(data["autor"])
    c.setCreator("Hermes · typeset_poesia.py")

    # --- portadilla ---
    y = H * 0.66
    c.setFont("Crimson-Semi", 22)
    c.drawCentredString(W / 2, y, data["titulo"].upper())
    y -= 14 * mm
    c.setFont("Crimson-It", 12.5)
    c.drawCentredString(W / 2, y, data["autor"])
    if data.get("subtitulo"):
        y -= 8 * mm
        c.setFont("Crimson", 9.5)
        c.setFillGray(0.35)
        c.drawCentredString(W / 2, y, data["subtitulo"])
        c.setFillGray(0)
    c.showPage()

    # --- créditos ---
    yy = H - 60 * mm
    c.setFont("Crimson", 8.6)
    c.setFillGray(0.2)
    for line in data.get("nota", "").split("\n"):
        c.drawString(M_IN, yy, line)
        yy -= 5 * mm
    c.showPage()

    # --- poemas ---
    pagina = 0
    indice = []

    def nueva_pagina():
        nonlocal pagina
        if pagina:
            c.showPage()
        pagina += 1
        return H - M_TOP

    def folio():
        c.setFont("Crimson", 9)
        c.setFillGray(0.3)
        c.drawCentredString(W / 2, M_BOT - 8 * mm, str(pagina))
        c.setFillGray(0)

    for poema in data["poemas"]:
        y = nueva_pagina()
        c.setFont("Crimson-Semi", 9.5)
        c.setFillGray(0.25)
        c.drawCentredString(W / 2, y, " ".join(poema["numero"]))
        c.setFillGray(0)
        y -= 14 * mm
        c.setFont("Crimson", VERSE)

        def alto_estrofa(estrofa):
            total = 0
            for verso in estrofa:
                ancho_disp = (W - M_IN - M_OUT
                              - (INDENT if verso.get("sangria") else 0))
                if c.stringWidth(verso["t"], "Crimson", VERSE) <= ancho_disp:
                    total += LEAD
                else:
                    total += LEAD * (1 + len(verso["t"]) // 42)
            return total + STANZA_GAP

        altos = [alto_estrofa(e) for e in poema["estrofas"]]
        disponible = (H - M_TOP - 14 * mm) - M_BOT
        total = sum(altos)
        minimo = max(1, math.ceil(total / disponible))

        # Reparto equilibrado: si el poema ocupa más páginas de las necesarias
        # por capacidad, se reparte con un límite menor para que la última no
        # quede con cuatro versos sueltos.
        def repartir(limite):
            cortes, usado, paginas = [0], 0.0, 1
            for k, alto in enumerate(altos):
                if usado + alto > limite and usado > 0:
                    cortes.append(k)
                    usado = alto
                    paginas += 1
                else:
                    usado += alto
            return cortes, paginas

        # Elegir el reparto con la última página más llena posible, sin pasarse
        # de una página más de las necesarias.
        def evaluar(limite):
            cortes, paginas, inicio = [0], 1, 0
            usado = 0.0
            rellenos = []
            for k, alto in enumerate(altos):
                if usado + alto > limite and usado > 0:
                    rellenos.append(usado)
                    cortes.append(k)
                    usado = alto
                    paginas += 1
                else:
                    usado += alto
            rellenos.append(usado)
            return cortes, paginas, min(rellenos)

        mejor = None
        for factor in [1.0, 0.95, 0.9, 0.85, 0.8, 0.75, 0.7, 0.65, 0.6]:
            cortes, paginas, relleno_min = evaluar(disponible * factor)
            if paginas > minimo + 1:
                continue
            clave = (-relleno_min, paginas)
            if mejor is None or clave < mejor[0]:
                mejor = (clave, cortes)
        cortes = set(mejor[1])

        for k, estrofa in enumerate(poema["estrofas"]):
            if k in cortes and k > 0:
                folio()
                y = nueva_pagina()
                c.setFont("Crimson", VERSE)
            for verso in estrofa:
                txt = verso["t"]
                x = M_IN + (INDENT if verso.get("sangria") else 0)
                ancho = W - M_IN - M_OUT - (INDENT if verso.get("sangria") else 0)
                if c.stringWidth(txt, "Crimson", VERSE) <= ancho:
                    c.drawString(x, y, txt)
                    y -= LEAD
                else:
                    palabras = txt.split()
                    linea = ""
                    for palabra in palabras:
                        prueba = (linea + " " + palabra).strip()
                        if c.stringWidth(prueba, "Crimson", VERSE) <= ancho:
                            linea = prueba
                        else:
                            c.drawString(x, y, linea)
                            y -= LEAD
                            x = M_IN + (INDENT if verso.get("sangria") else 0) + 1.2 * VERSE
                            ancho = W - M_IN - M_OUT - (x - M_IN)
                            linea = palabra
                    if linea:
                        c.drawString(x, y, linea)
                        y -= LEAD
            y -= STANZA_GAP

        folio()
        indice.append((poema["numero"], poema["estrofas"][0][0]["t"], pagina))


    # --- índice de primeros versos ---
    y = nueva_pagina()
    c.setFont("Crimson-Semi", 11)
    c.drawString(M_IN, y, "ÍNDICE DE PRIMEROS VERSOS")
    y -= 12 * mm
    for numero, primer, pag in indice:
        c.setFont("Crimson", 9.5)
        c.drawString(M_IN, y, " ".join(numero))
        c.setFont("Crimson-It", 9.5)
        corto = primer if len(primer) < 46 else primer[:44].rstrip() + "…"
        c.drawString(M_IN + 14 * mm, y, corto)
        c.setFont("Crimson", 9.5)
        c.drawRightString(W - M_OUT, y, str(pag))
        y -= 7.5 * mm
    folio()

    # --- colofón ---
    c.showPage()
    c.setFont("Crimson", 7.6)
    c.setFillGray(0.4)
    yy = M_BOT + 22 * mm
    for line in data.get("colofon", "").split("\n"):
        c.drawCentredString(W / 2, yy, line)
        yy -= 4 * mm
    c.save()
    print(f"escrito: {sys.argv[2]} | {pagina + 1} páginas")


if __name__ == "__main__":
    main()
