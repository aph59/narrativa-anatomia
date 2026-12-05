#!/usr/bin/env python3
"""Compone un relato en PDF con criterios de libro (A5, justificado, partición).

    python3 typeset.py entrada.json salida.pdf

entrada.json:
{
  "titulo": "...", "autor": "...", "fuente": "...", "nota": "...",
  "parrafos": ["...", "..."]
}

Reglas aplicadas:
  * A5 148×210, márgenes interiores/esteriores espejados, caja ~116×170 mm
  * Crimson Text 10,5/15,5, justificado con partición (pyphen)
  * sangría de 5 mm salvo en el primer párrafo y tras un blanco o un salto
  * raya de diálogo sin sangría; incisos entre rayas respetados
  * encabezados espejados (autor en par, título en impar) y folio centrado abajo
  * control de viudas y huérfanas (mínimo dos líneas por página)
"""
import json
import os
import re
import sys

import pyphen
from reportlab.lib.pagesizes import A5
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.environ.get("NARRATIVA_FONTS", os.path.join(HERE, "..", "fonts"))

W, H = A5
M_TOP, M_BOT = 18 * mm, 20 * mm
M_IN, M_OUT = 17 * mm, 15 * mm

BODY_SIZE, LEADING = 10.5, 15.5
INDENT = 5 * mm
HY = pyphen.Pyphen(lang="es_ES")


def register_fonts():
    reg = os.path.join(FONTS, "CrimsonText-Regular.ttf")
    if not os.path.exists(reg):
        raise SystemExit(f"faltan las fuentes en {FONTS}")
    pdfmetrics.registerFont(TTFont("Crimson", reg))
    pdfmetrics.registerFont(TTFont("Crimson-It", os.path.join(FONTS, "CrimsonText-Italic.ttf")))
    pdfmetrics.registerFont(TTFont("Crimson-Bold", os.path.join(FONTS, "CrimsonText-Bold.ttf")))
    pdfmetrics.registerFont(TTFont("Crimson-Semi", os.path.join(FONTS, "CrimsonText-SemiBold.ttf")))


class Composer:
    def __init__(self, c, titulo, autor):
        self.c = c
        self.titulo = titulo
        self.autor = autor
        self.page = 0
        self.y = H - M_TOP
        self.first_on_page = True

    def margins(self, page):
        # impar (recto): margen interior a la izquierda
        if page % 2 == 1:
            return M_IN, M_OUT
        return M_OUT, M_IN

    def width(self, page):
        l, r = self.margins(page)
        return W - l - r

    def new_page(self, body=True):
        if self.page > 0:          # cierra la página en la que estábamos
            self.c.showPage()
        self.page += 1
        self.c.setPageSize(A5)
        l, r = self.margins(self.page)
        self.y = H - M_TOP
        self.first_on_page = True
        if body and self.page > 1:   # la página de apertura no lleva encabezado
            self.running_head()

    def running_head(self):
        self.c.setFont("Crimson-Semi", 7.6)
        self.c.setFillGray(0.25)
        left, right = self.margins(self.page)
        text = self.autor.upper() if self.page % 2 == 0 else self.titulo.upper()
        if self.page % 2 == 0:
            self.c.drawString(left, H - 12 * mm, text)
        else:
            self.c.drawRightString(W - right, H - 12 * mm, text)
        self.c.setFillGray(0)

    def folio(self):
        self.c.setFont("Crimson", 9)
        self.c.setFillGray(0.3)
        self.c.drawCentredString(W / 2, M_BOT - 7 * mm, str(self.page))
        self.c.setFillGray(0)

    def space_left(self):
        return self.y - (M_BOT + LEADING)

    def draw_line(self, words, x0, width, justify, last=False):
        c = self.c
        c.setFont("Crimson", BODY_SIZE)
        natural = sum(c.stringWidth(w, "Crimson", BODY_SIZE) for w in words)
        gaps = len(words) - 1
        space = c.stringWidth(" ", "Crimson", BODY_SIZE)
        if justify and not last and gaps > 0:
            space = (width - natural) / gaps
            if space < 0:
                space = 0
            if space > 2.6 * c.stringWidth(" ", "Crimson", BODY_SIZE):
                space = 2.6 * c.stringWidth(" ", "Crimson", BODY_SIZE)
        x = x0
        for i, w in enumerate(words):
            c.drawString(x, self.y, w)
            x += c.stringWidth(w, "Crimson", BODY_SIZE) + (space if i < gaps else 0)
        self.y -= LEADING

    def _splits(self, word):
        """Cortes posibles, del más largo al más corto, sin comerse la puntuación.

        pyphen recibe la palabra limpia: con la coma pegada («pulsaban,») parte
        mal y produce «ba-n,». Se separan los signos, se parte el núcleo y se
        vuelven a pegar.
        """
        m = re.match(r"^(\W*)(.*?)(\W*)$", word)
        if not m:
            return []
        pre, core, post = m.groups()
        if len(core) < 6 or "-" in core:
            return []
        partes = HY.inserted(core, hyphen="-").split("-")
        if len(partes) < 2:
            return []
        out = []
        for k in range(len(partes) - 1, 0, -1):
            cuerpo, cola = "".join(partes[:k]), "".join(partes[k:])
            # tres letras mínimo a cada lado, sin contar el guion
            if len(cuerpo) >= 4 and len(cola) >= 4:
                out.append((pre + cuerpo + "-", cola + post))
        return out

    def break_paragraph(self, text, width, first_indent):
        """Devuelve la lista de líneas (cada una, lista de palabras)."""
        avail = width - (INDENT if first_indent else 0)
        words = text.split()
        lines, cur = [], []
        c = self.c
        seguidos = 0          # cortes de palabra en líneas consecutivas
        ultimo_cortado = None  # la misma palabra no se parte dos veces seguidas
        for word in words:
            trial = cur + [word]
            if c.stringWidth(" ".join(trial), "Crimson", BODY_SIZE) <= avail:
                cur = trial
                continue
            placed = False
            if cur and seguidos < 1 and word != ultimo_cortado:      # nunca más de dos cortes seguidos
                for head, tail in self._splits(word):
                    if c.stringWidth(" ".join(cur + [head]), "Crimson", BODY_SIZE) <= avail:
                        lines.append(cur + [head])
                        cur = [tail]
                        placed = True
                        seguidos += 1
                        ultimo_cortado = word
                        break
            if not placed:
                if cur:
                    lines.append(cur)
                seguidos = 0
                cur = [word]
                # palabra más ancha que la caja: se deja pasar (no debería ocurrir)
                while c.stringWidth(cur[0], "Crimson", BODY_SIZE) > avail:
                    head, tail = self._splits(cur[0])[0]
                    lines.append([head])
                    cur = [tail]
        if cur:
            lines.append(cur)
        return lines

    def paragraph(self, text, width):
        first_indent = not self.first_on_page and not text.startswith("—")
        lines = self.break_paragraph(text, width, first_indent)
        # viudas/huérfanas: si no caben dos líneas, página nueva
        if len(lines) >= 2 and self.space_left() < 2 * LEADING + LEADING:
            self.folio()
            self.new_page()
            first_indent = not text.startswith("—")
            lines = self.break_paragraph(text, self.width(self.page), first_indent)
        for i, words in enumerate(lines):
            if self.space_left() < LEADING:
                self.folio()
                self.new_page()
            w_page = self.width(self.page)
            x0 = self.margins(self.page)[0] + (INDENT if (i == 0 and first_indent) else 0)
            self.draw_line(words, x0, w_page - (INDENT if (i == 0 and first_indent) else 0),
                           justify=True, last=(i == len(lines) - 1))
        self.first_on_page = False


def main():
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    data = json.load(open(sys.argv[1], encoding="utf-8"))
    register_fonts()

    c = canvas.Canvas(sys.argv[2], pagesize=A5)
    c.setTitle(data["titulo"])
    c.setAuthor(data["autor"])
    c.setSubject("Edición de práctica · dominio público")
    c.setCreator("Hermes · typeset.py")

    # --- portadilla ---
    c.setPageSize(A5)
    y = H * 0.68
    c.setFont("Crimson-Semi", 19)
    for line in data.get("titulo_lineas", [data["titulo"]]):
        c.drawCentredString(W / 2, y, line)
        y -= 11 * mm
    c.setFont("Crimson-It", 12)
    c.drawCentredString(W / 2, y - 6 * mm, data["autor"])
    y -= 6 * mm
    if data.get("rubrica"):
        c.setFont("Crimson-Semi", 8.6)
        c.drawCentredString(W / 2, y - 9 * mm, " ".join(data["rubrica"].upper()))
        y -= 9 * mm
    if data.get("fecha"):
        c.setFont("Crimson-It", 9.2)
        c.setFillGray(0.35)
        c.drawCentredString(W / 2, y - 6 * mm, data["fecha"])
        c.setFillGray(0)
    c.setFont("Crimson", 8)
    c.setFillGray(0.45)
    c.drawCentredString(W / 2, M_BOT + 6 * mm, data.get("coleccion", ""))
    c.setFillGray(0)
    c.showPage()

    # --- créditos ---
    c.setPageSize(A5)
    yy = H - 60 * mm
    c.setFont("Crimson", 8.6)
    c.setFillGray(0.2)
    for line in data.get("nota", "").split("\n"):
        c.drawString(M_IN, yy, line)
        yy -= 5 * mm
    c.showPage()

    # --- cuerpo ---
    comp = Composer(c, data["titulo"], data["autor"])
    comp.new_page()
    for i, par in enumerate(data["parrafos"]):
        if par.strip() == "" or par.strip() == "***":
            comp.y -= LEADING * 0.6
            continue
        comp.paragraph(par, comp.width(comp.page))
    comp.folio()

    # --- colofón ---
    c.showPage()
    c.setFont("Crimson", 7.6)
    c.setFillGray(0.4)
    colofon = data.get("colofon", "")
    yy = M_BOT + 20 * mm
    for line in colofon.split("\n"):
        c.drawCentredString(W / 2, yy, line)
        yy -= 4 * mm
    c.save()
    print("escrito:", sys.argv[2], "| páginas de cuerpo:", comp.page)


if __name__ == "__main__":
    main()
