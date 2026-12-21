# Premios en 3 partes: figura, placa y resto de la base

Aquí están los premios de los Closet Awards divididos en **tres piezas que se imprimen por separado**: los 11
de siempre y los **dos del Dúo del año** (izquierdo y derecho, premios 12 y 13, que encajan por la base como
un puzle; ver «El Dúo del año» más abajo). Cada premio tiene:

1. la **figura** dorada (la misma de `Premios_Por_Partes`, sin ningún cambio; las del Dúo solo están aquí),
2. la **placa** dorada, con el logo, la raya, el título y la fecha **perforados de lado a lado**, y
3. el **resto de la base**, en negro, con un rebaje donde encaja la placa.

Al montarlas, **el negro de la base se ve a través de las letras**: las letras se leen negras sin tener que
pintarlas. Montado, el premio tiene el mismo aspecto que el original.

Nada de lo anterior se ha tocado: `Premios_Por_Partes` (premios en 2 piezas) sigue igual, archivo por
archivo, y los premios originales siguen en `figuras/`, `lib/` y en la Release `stl-v1`.

## Qué hay en esta carpeta

| Carpeta | Qué contiene |
|---|---|
| `bases/placa/` | `Premio_NN_<Nombre>_Placa.stl`: la placa dorada de cada premio (13 archivos). |
| `bases/resto_base/` | `Premio_NN_<Nombre>_Resto_Base.stl`: la base negra sin la placa (13 archivos). |
| `figuras/` | `Premio_NN_<Nombre>_Figura.stl`: las figuras (12 archivos): las 10 de `Premios_Por_Partes/figuras/`, copia exacta (Desaparecid@ no tiene figura), y las 2 del Dúo del año, hechas aquí con el mismo programa. |
| `prueba_encaje/` | Pieza pequeña para probar el encaje antes de imprimir los premios (la misma que en `Premios_Por_Partes`). |
| `imagenes/` | `00_Todos_los_premios.png` (los 13 despiezados) y una lámina por premio, `NN_<Nombre>_piezas.png`: el resto de la base, la placa por delante y por detrás, la base despiezada, la figura y el premio montado. |
| `comprobaciones/` | `NN_<Nombre>_placa_plano.png`: plano de cada placa a escala (letras, islas, puentes y tetones). `placa_detalle_letras.png`: primer plano de las letras perforadas. `informe_placas.json`: todas las medidas y comprobaciones de las placas. |
| `herramientas/` | Los programas que han generado todo (por si hay que repetirlo). |

Las demás imágenes de `comprobaciones/` (`NN_<Nombre>_plano.png`, `_3d.png`, `_placa.png`) y
`comprobaciones/informe.json` son de la etapa anterior (unión de la figura con la base, en 2 piezas) y se han
copiado tal cual de `Premios_Por_Partes`: siguen valiendo para la figura y sus agujeros, que no cambian. Las
rutas de bases que aparecen en `informe.json` (`bases/Premio_NN_<Nombre>_Base.stl`) son las de
`Premios_Por_Partes`. Las del Dúo (`12_Duo_Izquierdo_*`, `13_Duo_Derecho_*`) se han hecho aquí, porque el
Dúo no está en `Premios_Por_Partes`; su base entera con los agujeros de la figura fue un paso intermedio y se
borró después de sacar de ella la placa y el resto de la base.

## Cómo son las piezas nuevas

**La placa.** Misma forma, tamaño y posición que la placa del premio original: por delante es idéntica
(sobresale 0,5 mm de la base, como antes). Por detrás se mete **0,7 mm** en un rebaje de la base, así que
mide **1,2 mm de grueso** (1,4 mm en el MVP, que va a escala 1,4). Todo el contenido (THE / CLOSET / AWARDS
con la estrella, la raya, el título y la fecha) atraviesa la placa de lado a lado. Detrás lleva **dos
tetones de Ø 2 mm y 2,5 mm de largo**, perpendiculares a la placa, en las dos esquinas de abajo, detrás de
oro macizo: montada, no se ven.

**Las islas y los puentes escondidos.** Algunas letras tienen un hueco cerrado (A, R, D, O, P, B, e, o, a, d,
8, 0, 6, @). Al perforarlas, el trocito de oro de dentro (por ejemplo, el centro de la O o de la A) quedaría
suelto: es una **isla**. Para que no se pierda, cada isla va sujeta con **dos puentes finos** (0,45 mm de
ancho y 0,5 mm de alto) **solo en la parte de atrás de la placa**, la que queda metida en el rebaje. Por delante
la letra es igual que en el original: los puentes quedan **0,7 mm por debajo** de la cara de la placa, casi a la
profundidad a la que estaba el fondo de las letras grabadas (0,8 mm). Hay entre 9 y 18 islas por placa (tabla de
abajo); el plano `comprobaciones/NN_<Nombre>_placa_plano.png` las enseña en dorado claro y los puentes en azul.

**El resto de la base.** Es la base del premio, igual en todo, menos dos cosas que quedan tapadas por la
placa: el **rebaje** de 0,7 mm donde se asienta la placa (0,2 mm más ancho por cada lado, para que entre sin
forzar) y **dos agujeros** de Ø 2,3 mm y 3,1 mm de hondo para los tetones (0,15 mm de holgura por lado y
0,6 mm de sitio para pegamento en el fondo). El fondo del rebaje es el negro que se ve por las letras. Los
agujeros de la figura, en la cara de arriba, están **intactos**.

## Los premios, uno a uno

| Nº | Premio | Placa | Resto de la base | Figura | Islas (puentes) |
|---|---|---|---|---|---|
| 01 | MVP del Año (escala 1,4) | `Premio_01_MVP_Placa.stl` | `Premio_01_MVP_Resto_Base.stl` | `Premio_01_MVP_Figura.stl` | 14 (28) |
| 02 | Más suertud@ | `Premio_02_Suertudo_Placa.stl` | `Premio_02_Suertudo_Resto_Base.stl` | `Premio_02_Suertudo_Figura.stl` | 13 (26) |
| 03 | Más gracios@ | `Premio_03_Gracioso_Placa.stl` | `Premio_03_Gracioso_Resto_Base.stl` | `Premio_03_Gracioso_Figura.stl` | 14 (28) |
| 04 | Dormid@ en llamada | `Premio_04_Dormilon_Placa.stl` | `Premio_04_Dormilon_Resto_Base.stl` | `Premio_04_Dormilon_Figura.stl` | 18 (36) |
| 05 | Deja en visto | `Premio_05_Deja_en_visto_Placa.stl` | `Premio_05_Deja_en_visto_Resto_Base.stl` | `Premio_05_Deja_en_visto_Figura.stl` | 14 (28) |
| 06 | Desaparecid@ | `Premio_06_Desaparecido_Placa.stl` | `Premio_06_Desaparecido_Resto_Base.stl` | — (no tiene figura) | 17 (34) |
| 07 | Siempre tarde | `Premio_07_Siempre_tarde_Placa.stl` | `Premio_07_Siempre_tarde_Resto_Base.stl` | `Premio_07_Siempre_tarde_Figura.stl` | 15 (30) |
| 08 | Boca suelta | `Premio_08_Boca_suelta_Placa.stl` | `Premio_08_Boca_suelta_Resto_Base.stl` | `Premio_08_Boca_suelta_Figura.stl` | 15 (29) |
| 09 | Más sabi@ | `Premio_09_Sabio_Placa.stl` | `Premio_09_Sabio_Resto_Base.stl` | `Premio_09_Sabio_Figura.stl` | 13 (26) |
| 10 | Correa del año | `Premio_10_Correa_Placa.stl` | `Premio_10_Correa_Resto_Base.stl` | `Premio_10_Correa_Figura.stl` | 16 (32) |
| 11 | Closet (2026 EDITION) | `Premio_11_Closet_Placa.stl` | `Premio_11_Closet_Resto_Base.stl` | `Premio_11_Closet_Figura.stl` | 9 (18) |
| 12 | Dúo del año (izquierdo) | `Premio_12_Duo_Izquierdo_Placa.stl` | `Premio_12_Duo_Izquierdo_Resto_Base.stl` | `Premio_12_Duo_Izquierdo_Figura.stl` | 15 (30) |
| 13 | Dúo del año (derecho) | `Premio_13_Duo_Derecho_Placa.stl` | `Premio_13_Duo_Derecho_Resto_Base.stl` | `Premio_13_Duo_Derecho_Figura.stl` | 15 (30) |

En total: **13 placas, 13 restos de base y 12 figuras**. Desaparecid@ queda en 2 piezas (placa y resto de la
base) porque no tiene figura. En Boca suelta, el hueco de arriba de la «B» solo tiene sitio para un puente.

Medidas: la placa mide 60,6 × 17,2 mm, medida sobre la cara inclinada (84,8 × 24,1 en el MVP) y el resto de la base, 70 × 40 × 27 mm (98 × 56
× 37,8 en el MVP), como la base original. En el Dúo, el resto de la base del izquierdo mide 81 × 40 × 27 mm
(lleva el saliente del encaje) y el del derecho 70 × 40 × 27 (lleva la ranura).

## El Dúo del año (premios 12 y 13)

Son **dos premios** (uno para cada miembro del dúo) que se ponen uno al lado del otro y **encajan por la
base como dos piezas de puzle**. Cada uno se divide igual que los demás, en figura, placa y resto de la base:

- **Resto de la base**: el del **izquierdo** lleva el **saliente** del encaje (un cilindro con cuello, de arriba
  abajo, en su lado derecho) y el del **derecho**, la **ranura** donde entra. El encaje no se ha tocado: sigue
  con 0,2 mm de holgura por lado, como en el premio original. El saliente llega 0,01 mm más arriba que la cara
  de arriba de la base: esa lámina se queda en la base (no en la figura).
- **Placa**: la misma de los demás premios («Dúo del año» y la fecha), con 15 islas y 30 puentes ocultos.
- **Figura**: cada personaje se apoya en sus dos zapatillas, así que lleva **un tetón en cada pie**, como el MVP:
  2 tetones de Ø 2,4 × 5 mm, a 15,5 mm (izquierdo) y 16,7 mm (derecho) uno de otro, y en la base dos agujeros
  de Ø 2,7 × 5,6 mm. La boca de cada agujero queda tapada por la zapatilla (0,8 mm de margen) y a más de 3 mm
  de la ranura del encaje. El centro de masas de cada figura cae entre sus dos pies: se sostienen solas, pero
  pégalas igual (una gota de pegamento en cada agujero).

Los planos de la unión de cada figura con su base, la vista 3D y la placa están en `comprobaciones/12_Duo_*` y
`comprobaciones/13_Duo_*`. La unión de cada figura con la base (tetones, agujeros, holguras) es
la misma de `Premios_Por_Partes`: está explicada en su `LEEME.md`.

## Paso 1. Imprime primero la prueba de encaje (muy recomendable)

La prueba de `prueba_encaje/` es la misma de `Premios_Por_Partes`. Imprime sus 3 archivos **planos sobre la
bandeja y sin soportes**. El tetón de **2 mm** es el mismo que llevan las placas: si en el agujero de **2
puntos** (holgura 0,15) entra empujando con el dedo, sin forzar y sin bailar, imprime los premios tal cual. Si
queda muy duro o muy flojo, mira «Cambiar la holgura» más abajo.

## Paso 2. Imprimir el resto de la base

Igual que la base de antes: **de pie, con la cara grande de abajo apoyada en la bandeja, sin soportes**. El
rebaje y los agujeros de la placa quedan en la cara de delante, casi en vertical, y se imprimen solos (son
pequeños). Al quedar casi tumbados, los agujeros de la placa pueden salir un pelín más estrechos por arriba: si
el tetón entra duro, repasa el agujero a mano con una broca de 2,3 mm (o lija un poco el tetón).

## Paso 3. Imprimir la placa

La placa es fina (1,2 mm) y lleva los tetones detrás, así que **no se imprime pegada a la bandeja**:

1. Ponla **inclinada unos 30-45°**, con la cara de delante (la de las letras) mirando hacia arriba, y súbela
   unos 5 mm de la bandeja.
2. Pon **soportes ligeros solo en la cara de atrás** (la de los tetones) y, si hace falta, en el canto de abajo.
   La cara de delante y el interior de las letras tienen que quedar **sin soportes**.
3. Al quitar los soportes, **lija la cara de atrás hasta dejarla plana**: tiene que apoyar entera en el fondo del
   rebaje. Si queda algún resto en la punta de un tetón no pasa nada (el agujero es 0,6 mm más hondo).
4. Lava bien la placa: la resina líquida se queda en las letras. Sóplalas o pásales un pincel con alcohol antes
   de curarla.

## Paso 4. Imprimir la figura

Igual que en `Premios_Por_Partes` (ver su `LEEME.md`, «Paso 3»): de pie, como está, subida 3-5 mm y con
soportes automáticos, idealmente solo en la cara plana de abajo y en las puntas de los tetones. En las figuras
del Dúo, deja que el laminador ponga también soportes bajo las manos y el brazo levantado.

## Paso 5. Pintar y montar

1. **Resto de la base**: todo en **negro**, también el fondo del rebaje (es lo que se ve por las letras). Deja sin
   pintar el interior de los agujeros.
2. **Placa**: en **dorado** por delante y por los cantos. La cara de atrás y los tetones, mejor sin pintar.
3. **Opcional, para que quede idéntica al original**: con un rotulador negro de punta fina (o un pincel fino),
   pinta el **interior de las letras**. Así las paredes de las letras y los puentes escondidos, que son de oro,
   quedan negros. Sin pintar también queda bien: el fondo negro se ve a través de las letras y las paredes quedan
   en sombra, pero mirando muy de cerca, de frente y con la luz de frente, se ven unos puntitos dorados al fondo
   de algunas letras (los puentes, 0,7 mm por debajo de la cara): lo enseña `comprobaciones/placa_detalle_letras.png`
   (abajo a la izquierda).
4. **Montar la placa**: mete los dos tetones en sus agujeros y empuja hasta que la placa apoye entera en el
   fondo del rebaje. Queda en su sitio exacto. Para fijarla, pon una **gota pequeña de pegamento** (cianoacrilato
   o epoxi) en cada agujero antes de meterla; poca, para que no se salga por las letras.
5. **Montar la figura**: igual que en `Premios_Por_Partes` (tetones en sus agujeros, una gota de pegamento en
   cada uno). **Deja en visto** y **Boca suelta** hay que pegarlas siempre (están en voladizo).
6. **Dúo del año**: monta los dos premios por separado (placa y figura en cada uno). Para juntarlos, pon el
   izquierdo sobre la mesa y **baja el derecho desde arriba** de modo que su ranura entre en el saliente del
   izquierdo. No lleva pegamento: así se pueden separar para dar cada premio a su ganador.

> Los tres archivos de cada premio conservan la posición del premio original: si los abres a la vez, aparecen
> montados. Para imprimir, colócalos por separado (el laminador baja cada pieza a la bandeja).

## Cambiar la holgura (solo si la prueba de encaje lo pide)

Hace falta un ordenador con Python (`pip install numpy scipy shapely pillow matplotlib manifold3d trimesh
rtree`). Desde la carpeta del proyecto:

- **Holgura de la placa** (0,20 si queda duro, 0,10 si queda flojo):

```
python Premios_3_Partes/herramientas/dividir_bases.py --holgura 0.20
python Premios_3_Partes/herramientas/dibujar_placas.py
python Premios_3_Partes/herramientas/dibujar_piezas.py
python Premios_3_Partes/herramientas/dibujar_piezas.py --resumen
```

- **Holgura de la figura**: se rehacen las figuras y las bases dentro de esta carpeta y después la división:

```
python Premios_3_Partes/herramientas/separar_premios.py --origen <carpeta con los premio_*.stl> --holgura 0.20
python Premios_3_Partes/herramientas/dividir_bases.py --origen Premios_3_Partes
```

  Después se borran las bases enteras que deja el primer comando (`Premios_3_Partes/bases/Premio_*_Base.stl`)
  y se repiten los dibujos de arriba.

`dividir_bases.py` lee por defecto las bases de `Premios_Por_Partes/bases/` (solo las lee, no cambia nada allí).
`--solo mvp,correa` rehace solo esos premios. `--puentes visibles` hace los puentes de lado a lado, como en las
plantillas de rotular, en vez de escondidos.

- **Dúo del año** (cualquiera de las dos holguras): no está en `Premios_Por_Partes`, así que el primer comando
  de arriba se lo salta (lo avisa). Se rehace desde sus premios completos, `premio_duo_izq.stl` y
  `premio_duo_der.stl` (salen de `figuras/duo/premio_izq.scad` y `premio_der.scad` con
  `herramientas\vistas.ps1 ... -Stl`, en `salida\stl\`):

```
python Premios_3_Partes/herramientas/separar_premios.py --origen salida/stl --solo duo_izq,duo_der --holgura 0.15
python Premios_3_Partes/herramientas/dividir_bases.py --origen Premios_3_Partes --solo duo_izq,duo_der --holgura 0.15
python Premios_3_Partes/herramientas/dibujar_comprobaciones.py --solo duo_izq,duo_der
python Premios_3_Partes/herramientas/dibujar_placas.py --solo duo_izq,duo_der
python Premios_3_Partes/herramientas/dibujar_piezas.py --solo duo_izq,duo_der
python Premios_3_Partes/herramientas/dibujar_piezas.py --resumen
```

  (cambia los 0.15 por la holgura que quieras) y después se borran sus bases enteras
  (`Premios_3_Partes/bases/Premio_12_Duo_Izquierdo_Base.stl` y `Premio_13_Duo_Derecho_Base.stl`).

## Cómo se ha hecho y qué se ha comprobado

**División.** Se parte de la base de cada premio de `Premios_Por_Partes` (que es la del premio original con los
agujeros de la figura). La placa original sobresale 0,5 mm de la cara inclinada del bloque y sus letras están
grabadas en perpendicular a esa cara. Cortando la base con un plano paralelo a la cara, a media altura de la
placa, sale el **dibujo exacto** de la placa (contorno y letras): su contorno coincide con el de
`lib/base_premio.scad` con un error de 0,0001 mm². La placa nueva es ese dibujo con el grosor de la placa más
0,7 mm hacia dentro, los puentes y los tetones; el resto de la base es la base menos el rebaje y los dos agujeros.

**Comprobaciones hechas en los 13 premios** (resultados en `comprobaciones/informe_placas.json`):

1. **Tres piezas por premio** en sus carpetas (Desaparecid@: placa y resto de la base). Las 10 figuras de los
   11 premios de siempre son idénticas, byte a byte, a las de `Premios_Por_Partes`. Las 2 del Dúo pasan las
   mismas comprobaciones que allí (`comprobaciones/informe.json`): figura y base en una pieza cada una, sin
   choques al montarlas, holgura medida 0,15 mm, ningún tetón asoma fuera de la figura y nada cambia fuera de
   los agujeros tapados.
2. **Cada archivo es una sola pieza cerrada**, sin aristas defectuosas (`herramientas/revisar_stl.py`).
3. **Placa idéntica por delante**: la parte que asoma por delante de la cara de la base coincide con la placa
   original (diferencia 0,0000 mm³).
4. **Letras perforadas**: entre el 94,7 % y el 96,9 % de la superficie de las letras atraviesa la placa limpia;
   el resto es donde los puentes escondidos cruzan por detrás.
5. **Negro detrás de las letras**: bajo el 100 % de las letras está el fondo negro del rebaje.
6. **Tetones y agujeros**: holgura medida 0,15 mm por lado y 0,6 mm libres en el fondo. Cada tetón, con la boca de
   su agujero, queda detrás de oro macizo (al menos 0,3 mm de margen hasta la letra o el borde más cercanos), así
   que montado no se ve. Pared de al menos 1,2 mm alrededor de cada agujero nuevo.
7. **La placa encaja**: cara de atrás apoyada en el fondo del rebaje, cara de delante a 0,5 mm (como el original)
   y ningún choque entre la placa, el resto de la base y la figura (0,0000 mm³).
8. **Resto de la base**: comparado con la base de antes, solo le falta el rebaje y los dos agujeros; los agujeros
   de la figura, el plinto y todo lo demás están intactos.
9. **Montado = original**: las tres piezas juntas, comparadas con el STL del premio original: por delante de la
   cara de la base no sobra ni falta nada. Por dentro solo cambia lo que queda escondido: el rebaje, los agujeros y
   el fondo de las letras, ahora más hondo (se ve el negro de la base). Lo único que se añade es la parte de
   arriba de los puentes escondidos, 0,1 mm (0,22 en el MVP) por encima de donde estaba el fondo de las letras
   grabadas: entre 0,5 y 2 mm³ por premio, todo dentro de las letras.
10. **Los originales no se han tocado**: todos los archivos de `Premios_Por_Partes` tienen la misma huella (md5)
    que antes de empezar.
11. **Dúo del año**: las tres piezas de cada uno, montadas, comparadas con su premio completo
    (`premio_duo_izq.stl` / `premio_duo_der.stl`): por delante de la cara de la base y por encima de ella no
    sobra ni falta nada. Las piezas de los dos premios, puestos uno junto al otro, no chocan, y el encaje entre
    los dos restos de base mantiene 0,2 mm de holgura en toda su altura. Al añadir el Dúo a las herramientas,
    las placas y los restos de base de los otros 11 premios se han vuelto a generar y salen idénticos byte a
    byte.

**Puntos delicados (ya estaban en el diseño original).** Algunos trocitos de oro del dibujo de la placa miden
menos de 0,4 mm (el mínimo recomendado): sobre todo la isla de dentro del hueco de arriba del **8** de la fecha
(0,26 mm²), el centro de la **@** y alguna esquina de letra. En la placa original eran igual de pequeños. Al
imprimir, trata la placa con cuidado al quitar los soportes y al lavarla.
