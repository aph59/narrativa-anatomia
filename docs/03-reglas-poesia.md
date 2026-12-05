# 03 · Reglas de la poesía

Categoría **poesía**. Es la que más se diferencia del relato y del ensayo: aquí
manda el verso, no la mancha.

## Lo que cambia respecto a la prosa

| Elemento | Prosa | Poesía |
|---|---|---|
| Alineación | justificada | **a bandera** (izquierda, sin justificar) |
| Partición de palabras | sí, con reglas | **nunca**: el verso no se corta con guion |
| Cuerpo | 10,5/15,5 | **11/16** (un punto más, más aire) |
| Sangría | 5 mm en la primera línea | la del **verso quebrado**, 2 em |
| Saltos de página | donde haga falta | **la estrofa no se parte**; se equilibra el reparto |
| Encabezados | autor/título | no llevan: solo folio |

## Reglas

1. **Cada verso es una línea.** No se unen ni se parten por anchura. Si un verso
   no cabe (raro: el alejandrino cabe de sobra en A5), se parte con **sangría
   francesa** de 1,2 em y sin guion: es continuación, no palabra cortada.
2. **Verso quebrado con sangría.** El original marca qué versos van sangrados
   (los de arte menor dentro de una estrofa); se respeta ese dato, no se adivina.
3. **La estrofa no se rompe entre páginas.** Si no cabe entera, pasa a la
   siguiente.
4. **Reparto equilibrado.** Si un poema ocupa dos páginas, no vale que la segunda
   lleve cuatro versos sueltos: se elige el corte que deja la página más vacía lo
   más llena posible, admitiendo como mucho una página más de las necesarias.
5. **Número de la rima** centrado, en versalitas espaciadas, con 14 mm hasta el
   primer verso. Cada poema empieza en página nueva.
6. **Índice de primeros versos** al final, con la página real de cada poema: se
   apunta la página mientras se compone, no se calcula después.
7. **Ortografía original.** Bécquer escribe `á`, `digais`, `ó`: se respeta. Es una
   edición de época, no una modernización.

## Trampas del texto digitalizado

- **Versos fundidos.** La transclusión de un escaneo puede devolver dos versos en
  un solo `span`. Extraer con un **parser HTML** (siguiendo `ws-poema-line` y los
  `<br>`), no con expresiones regulares: con regex salieron «Perfumes y armonías;
  Mientras haya en el mundo primavera,» como un solo verso.
- **Números de página dentro del texto.** El escaneo los cuela como versos
  sueltos: filtrar líneas que sean solo cifras.
- **Guiones de final de línea del escaneo** que no son del poema: se quitan.

## Estructura del libro

Portadilla (título, autor, «Selección de…») → créditos → poemas → índice de
primeros versos → colofón. Sin encabezados corrientes: en poesía el folio solo,
centrado, es lo habitual.

## Comprobación

- Contar versos por poema y compararlos con la fuente.
- Buscar versos que empiecen por minúscula y acaben en coma seguidos de mayúscula
  en la misma línea: señal de versos fundidos.
- Mirar la última página de cada poema: si tiene menos de la mitad de la caja, el
  reparto no está equilibrado.
