# Manual: cómo conseguir los STL de los premios para imprimirlos

Este manual sirve **igual para todos los premios** (MVP, Más suertud@, Más gracios@, Dormid@ en llamada,
Deja en visto, Desaparecid@, Siempre tarde, Más sabi@, Boca suelta, Correa del año y Closet). No hace falta
saber de modelado 3D.

## Lo primero que hay que saber

- **Hay dos caminos.** Si solo quieres imprimir, usa la **Opción A** (descargar los STL ya hechos, 2 minutos,
  sin instalar nada). La **Opción B** (generarlos tú con OpenSCAD) solo hace falta si has cambiado algo del
  proyecto.
- **No imprimas los archivos `figura_vN.stl`** que ves dentro de `figuras/<premio>/`: son **solo la figura**,
  sin base ni placa.
- El STL de impresión de cada premio es el **premio completo** (base negra + placa con el texto grabado +
  figura, todo en una sola pieza). Pesa entre 33 y 55 MB (unos 1 MB el de Closet y el de Desaparecid@), por
  eso está en la sección **Releases** de GitHub y no dentro del código.
- Cada STL sale **de pie** (la base plana apoyada en el plato), **sin soportes ni inclinación** y como **una
  sola pieza**.

## Opción A — Descargar los STL ya hechos (la más fácil)

1. Abre la página de descargas: https://github.com/mrbudew-blip/Premios---Closet-awards-2026/releases/tag/stl-v1
   (o, en el repositorio, pulsa **Releases** en la columna de la derecha → **STL finales de los premios**).
2. Baja hasta la sección **Assets** y pulsa el nombre de cada premio que quieras (por ejemplo
   `premio_mvp.stl`). Se descarga solo ese archivo. Tienes la tabla de qué archivo es cada premio en el
   **Paso 3**, más abajo.
3. Ve directamente al **Paso 4 — Imprimir**.

Estos STL están generados desde la versión actual del repositorio y revisados: una sola pieza y sin defectos.

## Opción B — Generar los STL tú mismo

### Qué necesitas (todo gratis)

| Programa | Para qué | Dónde conseguirlo |
|---|---|---|
| **Windows 10 u 11** | Las fuentes de la placa (*Palatino Linotype* y *Bahnschrift*) vienen con Windows | — |
| **OpenSCAD** (versión «Nightly» / de desarrollo) | Une la base y la figura y crea el STL | https://openscad.org/downloads.html (sección «Development Snapshots») |
| **Un programa para abrir el STL** (el laminador de tu impresora, p. ej. Chitubox o Lychee) | Ver el premio y prepararlo para imprimir | El de tu impresora |

> **Importante:** instala OpenSCAD en la carpeta por defecto (`C:\Program Files\OpenSCAD (Nightly)`).
> Hace falta la versión *Nightly*: la normal (2021) no sabe medir el texto de la placa.
> **Mac y Linux:** el proyecto está pensado para Windows. Sin esas dos fuentes, la placa saldría con otra
> letra y el grabado podría quedar demasiado fino para imprimir. Si no tienes Windows, pídele a quien mantiene
> el repositorio que te pase los STL ya hechos.

### Paso 1 — Descargar el repositorio

1. Abre https://github.com/mrbudew-blip/Premios---Closet-awards-2026
2. Pulsa el botón verde **`< > Code`** y elige **`Download ZIP`**.
3. Cuando termine, haz clic derecho en el ZIP → **Extraer todo…** y elige una carpeta que sea fácil de
   encontrar (por ejemplo, `Documentos`). Te quedará una carpeta llamada `Premios---Closet-awards-2026-main`.

(Si usas Git, vale también `git clone https://github.com/mrbudew-blip/Premios---Closet-awards-2026.git`.)

### Paso 2 — Generar los STL

1. Abre la carpeta extraída. Dentro verás `README.md`, `lib`, `figuras`, `herramientas`…
2. Haz clic en la barra de direcciones del explorador (arriba), escribe `powershell` y pulsa **Enter**.
   Se abre una ventana azul ya situada en esa carpeta.
3. Pega este comando y pulsa **Enter**:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File herramientas\exportar_todos.ps1
```

4. Espera. Va escribiendo `Exportando <premio> ...` y `listo: …` por cada premio. Tarda **alrededor de
   1 minuto por premio** (unos 10-15 minutos en total). No cierres la ventana.
5. Cuando ponga **`Terminado`**, los archivos están en la carpeta **`salida\stl\`**.

Si solo quieres **algunos** premios, añade `-Solo` con los nombres de carpeta separados por comas:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File herramientas\exportar_todos.ps1 -Solo mvp,correa
```

## Paso 3 — Qué archivo es cada premio (vale para A y B)

Se llaman `premio_<carpeta>.stl` (en la Opción B salen en `salida\stl\`):

| Premio | Archivo | Escala |
|---|---|---|
| MVP del Año | `premio_mvp.stl` | 1,4 (premio grande: 98 × 56 × 183,5 mm) |
| Más suertud@ | `premio_suertudo.stl` | 1 |
| Más gracios@ | `premio_gracioso.stl` | 1 |
| Dormid@ en llamada | `premio_dormilon.stl` | 1 |
| Deja en visto | `premio_deja_en_visto.stl` | 1 |
| Desaparecid@ | `premio_desaparecido.stl` | 1 (solo la base, sin figura, a propósito) |
| Siempre tarde | `premio_siempre_tarde.stl` | 1 |
| Más sabi@ | `premio_sabio.stl` | 1 |
| Boca suelta | `premio_boca_suelta.stl` | 1 |
| Correa del año | `premio_correa.stl` | 1 |
| Closet (2026 EDITION) | `premio_closet.stl` | 1 (placa distinta: solo «2026 EDITION») |

Las medidas exactas de cada uno están en `figuras/INDICE.md`.

## Paso 4 — Imprimir (vale para A y B)

1. Abre el STL en el laminador **sin escalarlo ni girarlo**: ya viene a tamaño real, en milímetros y de pie.
2. Comprueba que cabe en tu plato. Impresora de referencia: **Elegoo Saturn 4 Ultra 16K** (plato
   ≈ 211 × 118 mm, altura máxima 220 mm). Todos los premios caben; el más alto es el MVP (183,5 mm).
3. Los modelos están diseñados para imprimirse **de pie, sin inclinarlos y sin soportes**: apoya la base
   plana en el plato. Si tu laminador pone soportes por su cuenta, es cosa de tu receta habitual.
4. Imprime en resina del color que prefieras. El texto de la placa y el logo van **grabados 0,8 mm hacia
   dentro** (en hueco), para poder pintarlos con pincel fino.

## Si algo falla (Opción B)

| Síntoma | Qué hacer |
|---|---|
| «No encuentro OpenSCAD» | Instala OpenSCAD Nightly en la carpeta por defecto (ver arriba) y repite el paso 2. |
| «No se puede cargar el archivo… la ejecución de scripts está deshabilitada» | Usa el comando tal cual está escrito arriba (lleva `-ExecutionPolicy Bypass`). |
| Sale `FALLO: no se ha generado el archivo` | Comprueba que extrajiste **todo** el ZIP (no ejecutes desde dentro del ZIP) y que la carpeta no tiene una ruta muy larga. |
| Salen avisos `Fontconfig error` | Son normales; ignóralos. |
| Aparece un `AVISO` sobre letras pequeñas | Avisa de que el título de la placa queda por debajo de 3,4 mm; no impide generar el STL. |
| La placa sale con otra letra | Faltan las fuentes *Palatino Linotype* y *Bahnschrift* (Windows las trae de serie). |

## Para quien quiera revisar un STL

```powershell
python herramientas\revisar_stl.py salida\stl\premio_mvp.stl
```

Debe decir **Piezas sueltas: 1** y **Aristas defectuosas: 0** (necesita Python con `numpy`).
