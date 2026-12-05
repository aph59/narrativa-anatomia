# Narrativa: composición y publicación en PDF

Cómo se compone un relato para publicarlo —cuento, novela corta— y qué hay que
comprobar antes de darlo por bueno. Categoría **separada** de la académica y de la
didáctica: aquí manda la mancha de texto, no la cita ni el índice.

Incluye un compositor propio (`scripts/typeset.py`) que hace lo que un procesador
de textos no hace: justificar con partición de palabras, espejar márgenes, cuidar
viudas y huérfanas y no romper la raya de diálogo.

## Ejemplo incluido

*El almohadón de plumas*, de Horacio Quiroga (1917, dominio público en España desde
2018). Compuesto en A5 con Crimson Text: 7 páginas — portadilla, créditos, cuatro
de relato y colofón.

## Índice

| Documento | Contenido |
|---|---|
| [`docs/01-reglas-narrativa.md`](docs/01-reglas-narrativa.md) | Formato, reglas de composición, créditos y cotejo |
| [`docs/02-reglas-ensayo.md`](docs/02-reglas-ensayo.md) | Lo que añade el ensayo: rúbrica, fecha, citas, notas y limpieza del OCR |
| [`docs/03-reglas-poesia.md`](docs/03-reglas-poesia.md) | Poesía: verso a bandera, quebrados, estrofa entera y reparto equilibrado |
| [`scripts/typeset.py`](scripts/typeset.py) | Compositor de PDF (A5, justificado, partición, folios) |
| [`ejemplos/quiroga.json`](ejemplos/quiroga.json) | Entrada de ejemplo con el cuento completo |
| [`ejemplos/el-almohadon-de-plumas.pdf`](ejemplos/el-almohadon-de-plumas.pdf) | Resultado compuesto (cuento) |
| [`ejemplos/larra.json`](ejemplos/larra.json) · [`ejemplos/vuelva-usted-manana.pdf`](ejemplos/vuelva-usted-manana.pdf) | Ensayo de Larra y su resultado |
| [`ejemplos/becquer.json`](ejemplos/becquer.json) · [`ejemplos/rimas-becquer.pdf`](ejemplos/rimas-becquer.pdf) | Doce rimas de Bécquer y su resultado |

## Uso

```bash
python3 scripts/typeset.py ejemplos/quiroga.json salida.pdf
```

Depende de `reportlab` y `pyphen`. La fuente va en `fonts/` (Crimson Text, OFL).

## La idea en una línea

Un relato publicado se reconoce por la mancha: sangría de 5 mm en la primera
línea, raya de diálogo sin sangría, márgenes espejados, folio centrado y ninguna línea con
huecos. Lo demás —portada, créditos, colofón— es lo que lo convierte en edición y
no en un documento suelto.
