# Premios por partes: base y figura por separado

Aquí están los 11 premios de los Closet Awards divididos en **dos piezas que se imprimen por separado**:
la **base** (bloque negro con la placa, el título y la fecha) y la **figura** dorada. Así puedes pintar
cada pieza de su color y unirlas al final.

- La **base** tiene **agujeros** en la cara de arriba, escondidos debajo de la figura.
- La **figura** tiene debajo unos **tetones** (pequeños cilindros) que entran en esos agujeros.
- Los tetones son parte de la figura: se imprimen a la vez, con la misma resina y del mismo color.
  No hace falta ninguna pieza ni resina transparente.
- Una vez montado, el premio es **idéntico al original**: los agujeros quedan tapados por la figura.

Los premios originales (base y figura en una sola pieza) **no se han tocado**: siguen en `figuras/`,
`lib/` y en la Release `stl-v1`, igual que estaban.

## Qué hay en esta carpeta

| Carpeta | Qué contiene |
|---|---|
| `bases/` | `Premio_NN_<Nombre>_Base.stl`: la base de cada premio, con sus agujeros. |
| `figuras/` | `Premio_NN_<Nombre>_Figura.stl`: la figura de cada premio, con sus tetones. |
| `prueba_encaje/` | Una pieza pequeña de prueba para comprobar el encaje antes de imprimir los premios. |
| `imagenes/` | Cómo queda cada premio por partes: `00_Todos_los_premios.png` (los 11 juntos) y una lámina por premio, `NN_<Nombre>_piezas.png`, con la base (en 3/4 y desde arriba, con los agujeros), la figura (en 3/4 y desde abajo, con los tetones) y el premio montado. |
| `comprobaciones/` | Imágenes de cada premio (unión vista desde arriba, corte por los tetones, vista 3D y placa) y `informe.json` con todas las medidas. |
| `herramientas/` | Los programas que han generado todo (por si hay que repetirlo). |

## Los premios, uno a uno

Medidas en mm, ya a tamaño de impresión. Holgura en todos: **0,15 mm por lado** (el agujero es 0,3 mm más
ancho que el tetón) y el agujero es **0,6 mm más hondo** que el tetón (sitio para pegamento).

| Nº | Premio | Base | Figura | Unión | Por qué así |
|---|---|---|---|---|---|
| 01 | MVP del Año (escala 1,4) | `Premio_01_MVP_Base.stl` | `Premio_01_MVP_Figura.stl` | 2 tetones Ø2,4 × 5 (uno en cada pie), 31,5 mm entre ellos | Solo apoya en los dos pies, que son estrechos: el tetón más grueso que cabe en cada pie sin asomar. |
| 02 | Más suertud@ | `Premio_02_Suertudo_Base.stl` | `Premio_02_Suertudo_Figura.stl` | 2 tetones Ø2,0 × 4, 4 mm entre ellos | El trébol se apoya en un tallo de Ø 8,4: con un solo tetón podría girar; con dos no. |
| 03 | Más gracios@ | `Premio_03_Gracioso_Base.stl` | `Premio_03_Gracioso_Figura.stl` | 2 tetones Ø3,5 × 5, 17 mm entre ellos | Apoyo ancho (27 × 12): dos tetones a lo largo del disco. |
| 04 | Dormid@ en llamada | `Premio_04_Dormilon_Base.stl` | `Premio_04_Dormilon_Figura.stl` | 2 tetones Ø3,5 × 5, 32 mm entre ellos | La cama apoya entera (48 × 21): dos tetones centrados a lo largo. |
| 05 | Deja en visto | `Premio_05_Deja_en_visto_Base.stl` | `Premio_05_Deja_en_visto_Figura.stl` | 2 tetones Ø3,0 × **6**, 6,8 mm entre ellos | **Voladizo**: la burbuja solo apoya en su cola y su peso cae fuera del apoyo. Tetones más largos y en línea con el voladizo. **Hay que pegarla.** |
| 06 | Desaparecid@ | `Premio_06_Desaparecido_Base.stl` | — (no tiene figura) | — | Este premio no tiene figura a propósito: la base es el premio entero, idéntica al original y sin agujeros. |
| 07 | Siempre tarde | `Premio_07_Siempre_tarde_Base.stl` | `Premio_07_Siempre_tarde_Figura.stl` | 2 tetones Ø3,0 × 5 (uno en cada pata), 26 mm entre ellos | El despertador apoya en dos patas: un tetón en el centro de cada una. |
| 08 | Boca suelta | `Premio_08_Boca_suelta_Base.stl` | `Premio_08_Boca_suelta_Figura.stl` | 2 tetones Ø2,5 × **6**, 5 mm entre ellos | **Voladizo**: la burbuja solo apoya en su pico (9,5 × 8,4). Los dos tetones que caben, largos. **Hay que pegarla.** |
| 09 | Más sabi@ | `Premio_09_Sabio_Base.stl` | `Premio_09_Sabio_Figura.stl` | 2 tetones Ø3,0 × 5, 7,3 mm entre ellos | Búho sentado (apoyo 14 × 15): dos tetones lado a lado bajo el cuerpo. |
| 10 | Correa del año | `Premio_10_Correa_Base.stl` | `Premio_10_Correa_Figura.stl` | 2 tetones Ø3,0 × 5, 16,4 mm entre ellos (en diagonal) | La correa y el asa son cintas finas donde no cabe un tetón: los dos van bajo el cuerpo del perro. |
| 11 | Closet (2026 EDITION) | `Premio_11_Closet_Base.stl` | `Premio_11_Closet_Figura.stl` | 2 tetones Ø3,5 × 5, 20 mm entre ellos | Zócalo macizo de 29,8 × 15,8: dos tetones centrados a lo largo. |

En total: **11 bases y 10 figuras** (Desaparecid@ no tiene figura).

Las imágenes `comprobaciones/NN_<Nombre>_plano.png` enseñan cada unión desde arriba (la huella de la figura
en dorado, los tetones y la boca de los agujeros en rojo, y el centro de masas) y en un corte con las dos
piezas montadas. `NN_<Nombre>_3d.png` enseña el premio despiezado y montado, y `NN_<Nombre>_placa.png` la
placa de la base nueva (título y fecha).

## Paso 1 — Imprime primero la prueba de encaje (10 minutos, muy recomendable)

Cada impresora y cada resina encogen un poco distinto. Antes de gastar resina en un premio:

1. Imprime los 3 archivos de `prueba_encaje/` **planos sobre la bandeja, sin soportes**:
   `Prueba_Encaje_Base.stl` (un bloque con 6 agujeros), `Prueba_Encaje_Teton_3mm.stl` y
   `Prueba_Encaje_Teton_2mm.stl` (dos plaquitas con un tetón cada una).
2. Lava y cura las piezas como haces siempre.
3. Mete el tetón de 3 mm en los agujeros de la fila de atrás y el de 2 mm en los de la fila de delante.
   Al lado de cada agujero hay puntos grabados:
   - **1 punto** = holgura 0,10 (encaje apretado)
   - **2 puntos** = holgura 0,15 (**la que llevan los premios**)
   - **3 puntos** = holgura 0,20 (encaje suelto)
4. Si el de **2 puntos** entra empujando con el dedo, sin forzar y sin bailar: perfecto, imprime los premios
   tal cual. Si queda muy duro o muy flojo, mira «Cambiar la holgura» más abajo.

## Paso 2 — Imprimir la base

Igual que antes: **plana sobre la bandeja, de pie (la cara grande de abajo apoyada), sin soportes y sin
inclinar**. Los agujeros quedan arriba y se imprimen solos.

## Paso 3 — Imprimir la figura

Los tetones salen por debajo de la figura, así que la figura **ya no puede apoyarse plana** en la bandeja:

1. Abre el STL de la figura y déjala **de pie**, como está (los tetones hacia abajo). No la tumbes ni la
   pongas boca abajo.
2. **Súbela 3-5 mm** de la bandeja y pon **soportes automáticos** (en Chitubox o Lychee: botón de soportes
   automáticos, densidad ligera o media).
3. Lo ideal es que los soportes toquen **solo la cara plana de abajo y las puntas de los tetones**, que quedan
   escondidas al montar. Si tu laminador marca otras zonas en el aire, déjale que ponga soportes ahí también,
   como harías con el premio completo.
4. Al quitar los soportes, **lija la cara de abajo hasta dejarla plana** y quita los restos de las puntas de los
   tetones. Las puntas llevan un chaflán y el agujero es 0,6 mm más hondo, así que un resto pequeño no molesta.

> Los archivos de base y figura conservan la posición del premio original: si los abres los dos a la vez,
> aparecen montados. Para imprimir, colócalos por separado (el laminador baja cada pieza a la bandeja).

## Paso 4 — Pintar y montar

1. Pinta cada pieza por separado. Deja **sin pintar** la cara de abajo de la figura, los tetones y el interior
   de los agujeros: el pegamento agarra mejor sobre la resina limpia y los tetones entran mejor.
2. **Prueba en seco**: mete los tetones en los agujeros. La figura queda en su sitio exacto, sin poder girar.
3. Para que quede fija, saca la figura, pon **una gota de pegamento** en cada agujero (cianoacrilato o epoxi
   de 5 minutos) y vuelve a meterla apretando hasta que la cara de abajo toque la base.
4. **Deja en visto** y **Boca suelta** son figuras en voladizo: su peso cae fuera del apoyo y, sin pegamento,
   se inclinarían un poco. Pégalas siempre y sujétalas rectas hasta que el pegamento agarre.

## Cambiar la holgura (solo si la prueba de encaje lo pide)

Si con 0,15 mm el encaje queda duro, usa 0,20; si queda flojo, 0,10. Hay que regenerar los archivos en un
ordenador con Python (`pip install numpy scipy shapely matplotlib manifold3d trimesh rtree`). Desde la carpeta
del proyecto:

```
python Premios_Por_Partes/herramientas/separar_premios.py --origen <carpeta con los premio_*.stl> --holgura 0.20
python Premios_Por_Partes/herramientas/dibujar_comprobaciones.py
python Premios_Por_Partes/herramientas/dibujar_piezas.py
python Premios_Por_Partes/herramientas/dibujar_piezas.py --resumen
```

`--origen` es la carpeta con los STL completos de los premios (`premio_mvp.stl`, `premio_correa.stl`...): los de
la Release `stl-v1` o los que genera `herramientas\exportar_todos.ps1` en `salida\stl\`. Si cambias un premio
original, se vuelve a exportar con `exportar_todos.ps1` y se repiten estos comandos. `--solo mvp,correa`
rehace solo esos premios. Las posiciones y medidas de los tetones de cada premio están explicadas en
`herramientas/anclajes.py`.

## Cómo se ha hecho y qué se ha comprobado

**Separación.** Se parte del STL final de cada premio (Release `stl-v1`, generado en Windows con las fuentes
reales de la placa). La cara de arriba de la base está en z = 26,99 mm (37,786 en el MVP, escala 1,4). La
base es todo lo que queda por debajo de ese plano: sale **idéntica** a la del premio, con su placa, título y
fecha. La figura es todo lo que queda por encima (cortada 0,001 mm más arriba para evitar caras coincidentes:
1 micra, muy por debajo de lo que imprime la resina).

**Tetones y agujeros.** En cada premio se ha medido la huella de la figura sobre la base (las zonas donde
toca), la distancia al borde en cada punto y el centro de masas de la figura; con eso se han elegido
número, diámetro, largo y posición de los tetones (ver la tabla y `herramientas/anclajes.py`). Todos los
tetones llevan la punta achaflanada (entran guiados) y la raíz redondeada (no se parten por ahí); los
agujeros llevan un chaflán en la boca. La boca de cada agujero queda siempre **dentro de la huella**, con
0,8 mm de margen como mínimo, así que no se ve al montar.

**Comprobaciones hechas en los 11 premios** (resultados en `comprobaciones/informe.json`):

1. Existen la base y la figura de cada premio (Desaparecid@: solo base, porque no tiene figura).
2. La base conserva título, fecha y logo: comparada con el premio original, lo único que le falta es el hueco
   de los agujeros (volumen idéntico al de los agujeros; nada más cambia). Imagen de cada placa en
   `comprobaciones/`.
3. La figura conserva toda su geometría: los vértices que el programa simplificó (triángulos coplanares
   sobrantes) están sobre la superficie nueva con un error máximo de **0,1 micras**; el número de asas y
   ventanas (genus) es el mismo que en el original (MVP 3, Correa 1, el resto 0).
4. Tetones y agujeros bien colocados: **montaje virtual** de cada premio (figura sobre su base, en la posición
   original): **cero choques** entre piezas; cada tetón queda dentro de su agujero con **0,15 mm** de holgura
   medida y 0,6 mm libres en el fondo; ningún tetón asoma fuera de la figura.
5. Estabilidad: 2 tetones en cada figura, separados lo máximo posible, así que no puede girar ni torcerse; la
   cara plana de la figura apoya en la base y no deja que se incline. En 8 figuras el centro de masas cae
   dentro del apoyo (se sostienen solas); en Deja en visto y Boca suelta cae fuera (voladizo): necesitan
   pegamento, como se explica arriba.
6. Imprimibles por separado: todas las piezas (21 archivos) son **una sola pieza cerrada**, sin aristas
   defectuosas (`herramientas/revisar_stl.py`); pared mínima entre dos agujeros 1,25 mm, entre un agujero y el
   borde de la base 5,9 mm.
7. Montadas, base + figura reproducen el premio original: fuera de los agujeros (tapados por la figura) la
   única diferencia es la lámina de 1 micra del corte.
8. Los originales no se han modificado: todos los archivos del repositorio fuera de esta carpeta tienen la
   misma huella (md5) que antes de empezar.
