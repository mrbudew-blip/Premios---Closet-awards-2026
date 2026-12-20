# Plan de acción · Crear con Claude los .STL de los premios

**Objetivo:** obtener un `.STL` por premio (10–15 en total), cada uno = **base común + figura propia**, listos para importar en el programa de tu **Elegoo Saturn 4 Ultra 16K**. La impresión la gestionas tú; este plan termina cuando tienes el `.STL` aprobado.

---

## 1. La idea en seis líneas

1. **Claude no dibuja en un programa 3D: escribe código que genera el modelo.** Ese código se abre en un programa gratuito (**OpenSCAD**) y se exporta a `.STL`.
2. **Claude puede comprobar su propio trabajo:** genera capturas (frontal, lateral, 3/4, superior), las mira y corrige antes de enseñártelas. Tú opinas sobre el resultado.
3. **La base es un componente reutilizable** (un único archivo). Recibe título, fecha y escala; la figura se coloca sola encima.
4. **Una figura = una carpeta = una conversación con Claude = un `.STL`.** Nunca se mezclan figuras en un mismo modelo; las juntas tú en tu laminador.
5. **El proceso de crear una figura (sección 5) es siempre el mismo.** Una vez lo has hecho con el MVP, lo repites tal cual con las demás.
6. **El MVP del año es el primero:** misma base, `escala` mayor.

## 2. Decisiones ya tomadas

| Tema | Decisión |
|---|---|
| Nº de figuras | 10–15, cada una con su propio STL |
| Primera figura | **El MVP del año** (antes hay que hacer la base, que es común) |
| Impresora | Elegoo Saturn 4 Ultra 16K: plato ≈ **211,68 × 118,37 mm**, altura máx. **220 mm**, píxel XY **14 × 19 µm**. *(Cifras que dan la mayoría de fuentes; alguna da 218,88 × 122,88, que parece el dato del modelo 12K. Compruébalo en tu laminador.)* |
| Impresión | La haces tú. El STL sale **de pie**: base plana apoyada en z = 0, sin soportes ni inclinación; eso lo decides en tu laminador. |
| Herramientas | Solo gratuitas: OpenSCAD (modelar y exportar) y el laminador de tu impresora (solo para revisar el STL). |

**Qué esperar del estilo** *(norma del usuario desde el MVP v4/v5)*: las figuras son **estatuillas de premio de oro pulido, como un Oscar**: superficies lisas, una sola pieza continua sin formas de bola o tubo, sin cara ni detalles pequeños, y una pose con actitud propia de cada premio. Si la figura sostiene algo (como la copa del MVP), va esculpido igual: liso y del mismo oro. Criterio completo en `CLAUDE.md` → "Dirección artística". *(El estilo anterior, juguete chibi, queda descartado.)*

**Herramientas añadidas con el MVP v4** (todas gratuitas): **Python** con numpy/scipy/scikit-image para esculpir las figuras como una sola superficie continua, y **Blender** para sacar las fotos en oro. OpenSCAD sigue haciendo la base y montando el premio.

**Herramienta de modelado:** recomiendo **OpenSCAD Nightly** (`OpenSCAD.OpenSCAD.Nightly` en winget) en vez de la estable: la estable de winget es la 2021.01, muy lenta con formas redondeadas; la Nightly trae el motor "Manifold", mucho más rápido, y aquí vamos a iterar mucho. Si da problemas, se vuelve a la estable.

---

## 3. Estructura de carpetas

```
Closet_Awards/
├─ CLAUDE.md                 ← reglas del proyecto (Claude las lee en cada sesión)
├─ PLAN_PREMIOS_3D.md        ← este documento
├─ lib/
│  └─ base_premio.scad       ← LA BASE (componente reutilizable)
├─ figuras/
│  ├─ INDICE.md              ← una línea por figura: título, escala, medidas, versión final
│  ├─ mvp/
│  │  ├─ figura_v1.scad, figura_v2.scad …    (no se sobrescribe nada)
│  │  ├─ premio.scad          ← base + figura (lo que se exporta)
│  │  └─ refs/                ← tus imágenes de referencia
│  ├─ dormilon/ …             ← una carpeta por premio
│  └─ quejica/ …
└─ salida/
   ├─ stl/                    ← premio_mvp.stl, premio_dormilon.stl …
   └─ previews/               ← capturas PNG de cada versión
```

**Cómo funciona el componente** (para que lo entiendas; no tienes que escribirlo):

```
base_premio(titulo="Mejor Persona", fecha="28/12/2026", escala=1) {
    figura();     // se coloca sola sobre la cara superior, centrada
}
```
- El título se ajusta solo al ancho de la placa; la fecha se puede cambiar.
- Si algún día cambias la base (más baja, otro bisel…), editas **solo** `lib/base_premio.scad` y vuelves a exportar cada figura.
- Figura y base salen fusionadas en **un único sólido** (la figura se hunde ~0,2 mm en la base para que no haya junta).

---

## 4. Preparación (una sola vez, antes de la primera figura)

**4.1 Instalar OpenSCAD Nightly** (Claude lo hace con `winget`, con tu permiso).

**4.2 Crear la estructura de carpetas y el `CLAUDE.md`** (contenido propuesto en el apéndice A).

**4.3 Crear la base** (sesión propia, ≈ 1–2 h):
1. Le das a Claude la foto de la base y le pides `lib/base_premio.scad`: zócalo bajo con bisel + bloque troncopiramidal con **placa frontal inclinada** + cara superior plana para la figura.
2. Medidas de la primera versión (todas editables): **70 × 40 × 27 mm**; placa ligeramente en relieve (0,5 mm) y texto **grabado** (0,4 mm) en serif negrita (`Liberation Serif Bold`, viene con OpenSCAD) tanto en el título como en la fecha, para que los trazos finos aguanten en resina. Con tu plato caben varias bases a la vez; si quieres más por tanda, se hace más pequeña. *(Estado: primera versión hecha en `lib/base_premio.scad`, pendiente de tu visto bueno.)*
3. Se prueba con tres títulos (corto, medio y largo). **Consejo:** en la placa caben ~20 caracteres por línea y 2 líneas como máximo con letra legible; un título largo como "El que siempre se duerme en las llamadas" conviene abreviarlo en la placa ("Siempre dormido") y dejar la versión larga para la presentación.
4. Se exporta la base sola a STL y la abres en tu laminador para ver tamaño y aspecto.
5. Claude anota en `CLAUDE.md` la **zona libre** de la cara superior: **50 × 22 mm** a escala 1 (ya anotada).

**Base v2 (diciembre 2026):** la placa pasa al formato «The Closet Awards» (logo THE / CLOSET / AWARDS, raya vertical, título y fecha), con todo grabado 0,8 mm hacia dentro para pintarlo. Referencia: `lib/ref/placa_closet_awards.webp`; detalles en `CLAUDE.md`.

**Hecho cuando:** la base se parece a la foto, los 3 títulos se leen bien y el STL se abre sin problemas en tu laminador.

---

## 5. EL PROCESO PARA CREAR UNA FIGURA (se repite para cada premio)

> Una conversación **nueva** por figura, abierta **dentro de la carpeta del proyecto**. Así Claude lee `CLAUDE.md` y reutiliza la base en lugar de reinventarla.

| # | Paso | Qué haces tú | Qué hace Claude | Resultado |
|---|---|---|---|---|
| **1** | **Definir la figura** (≈ 5 min) | Decides: título de la placa, concepto, **accesorio distintivo** (almohada, megáfono, reloj…), 1–2 imágenes de referencia, escala (1 normal; MVP más grande) | — | El "brief" relleno (apéndice B) |
| **2** | **Abrir la sesión** | Nueva conversación en `Closet_Awards`, pegas la plantilla del apéndice B y adjuntas las referencias | Lee `CLAUDE.md` y la base | Contexto cargado |
| **3** | **Concepto y silueta** | Lees 5–6 líneas y confirmas o corriges | Describe pose, proporciones y accesorio **antes** de modelar | Acuerdo sobre qué se va a hacer |
| **4** | **Bloqueo de volúmenes** | Opinas **solo de pose y proporciones** | Modela con formas simples (esferas, cilindros…) y entrega **4 vistas + tabla de medidas** | `figura_v1.scad` |
| **5** | **Refinar (rondas)** | Feedback concreto, 1 grupo de cambios por mensaje | Cambia los parámetros, guarda `v2`, `v3`… y vuelve a enseñar las 4 vistas | Proporciones y pose aprobadas |
| **6** | **Detalles** | Pides cara, accesorio, textura mínima… | Añade detalle respetando los grosores mínimos | Figura "terminada" |
| **7** | **Integrar con la base** | Revisas que se lee bien el título y la figura queda centrada | Coloca la figura con `base_premio(...)`, comprueba que no invade el borde ni tapa la placa | `premio.scad` |
| **8** | **Verificación técnica** | Lees el informe | Comprueba la lista de abajo y te dice qué cumple y qué no, con medidas | Informe de comprobación |
| **9** | **Exportar** | — | Genera `salida/stl/premio_<nombre>.stl` sin avisos | El `.STL` |
| **10** | **Revisión en tu laminador** | Importas el STL, comprueba tamaño y aspecto. Si algo no cuadra: captura y vuelves al paso 5 | Corrige según tu captura | STL aprobado |
| **11** | **Cierre** | — | Anota la figura en `figuras/INDICE.md` y añade a `CLAUDE.md` lo aprendido (qué grosores y trucos funcionaron) | La siguiente figura sale mejor y más rápido |

**Lista de comprobación del paso 8** (valores prudentes; con tu Saturn 4 Ultra 16K se podrían afinar, pero estas piezas se tocan y se pasan de mano en mano):
- [ ] Cabe en la **zona libre** de la base y no sobresale del borde.
- [ ] **Pared mínima 1,2 mm**; cualquier parte que se agarre (brazos, orejas, antenas) **≥ 1,5 mm**.
- [ ] Detalles grabados ≥ 0,4 mm de ancho y ≈ 0,4–0,5 mm de profundidad.
- [ ] Todas las piezas se solapan ≥ 0,2 mm con la vecina: **un solo sólido**, nada flotante.
- [ ] Pose estable, sin voladizos exagerados (los soportes los pones tú en el laminador, pero cuantos menos, mejor).
- [ ] Medidas finales en mm dentro del volumen de tu plato (≈ 211 × 118 × 220 mm).
- [ ] El STL se exporta sin avisos.

**Normas de diseño** para que cada premio se distinga de los demás: una **silueta distinta** y **un accesorio propio** por figura. Si dos se parecen de lejos, se cambia la pose de una.

### Cómo dar feedback (paso 5 en adelante)
- **Con números o proporciones relativas**, no adjetivos: "cabeza un 25 % más grande", "brazos 3 mm más cortos", "gira el cuerpo 15° hacia la derecha". Funciona mucho mejor que "más simpático".
- Si no sabes qué falla: *"compara con la referencia y dime las 3 diferencias principales"*.
- **Captura con anotaciones** (círculo o flecha sobre la imagen) cuando señales algo concreto.
- **Un grupo de cambios por mensaje**, no diez a la vez.
- Pide siempre que te diga **qué variable controla cada cosa**: así puedes tocar valores tú mismo en OpenSCAD.
- **Nunca se sobrescriben versiones**: si una idea no funciona, vuelves atrás en segundos.
- Si tras ~5 rondas la figura se enreda: *"conserva la mejor versión y vuelve a hacer el bloqueo de volúmenes"*; suele ser más rápido que seguir parcheando.
- Para ver el modelo en 3D tú mismo: abre el `.scad` en OpenSCAD, pulsa F5 y gira con el ratón.

### Caso especial: el MVP del año (primera figura)
- Mismo proceso, con `escala` mayor (propongo **1.4**, ajustable). Al ser más grande admite más detalle (corona, laurel, trofeo…).
- Hay que tener en cuenta el plato: a 1.4, la huella pasa de ≈ 70 × 35 mm a ≈ 98 × 49 mm, que cabe de sobra en 118 mm de fondo. Claude comprobará la altura total contra los 220 mm.
- Como la base aún no existe, el orden es **4.1 → 4.2 → 4.3 → proceso 5 con el MVP**.

---

## Apéndice A · Contenido inicial de `CLAUDE.md` (histórico: la versión vigente es el propio `CLAUDE.md`)

```
# Closet Awards — figuras para premios, impresión en resina
- Objetivo: un STL por premio (base común + figura propia). La impresión la hace el usuario.
- Impresora: Elegoo Saturn 4 Ultra 16K — plato ≈ 211.68 x 118.37 mm, altura máx 220 mm.
- Todo se modela en OpenSCAD (.scad). Unidades: mm. Salida: STL en salida/stl/.
- La base vive en lib/base_premio.scad:  base_premio(titulo, fecha, escala) { figura(); }
  NUNCA reescribir la base dentro de una figura; si hay que cambiarla, se cambia en lib/.
- Cada figura va en figuras/<nombre>/ con module figura(): pies en z=0, centrada en XY y
  dentro de la zona libre de la base (≈ 40 x 22 mm a escala 1).
- El STL final sale de pie (base plana en z=0), un único sólido, sin soportes ni inclinación.
- Estilo: juguete estilizado, formas redondeadas, un accesorio distintivo por figura.
- Impresión: pared mínima 1.2 mm; partes manipulables >= 1.5 mm; solapar piezas >= 0.2 mm;
  detalles grabados >= 0.4 mm. Medidas clave como variables al inicio del archivo.
- Preview con $fn bajo (24); exportación final con $fn >= 64.
- No sobrescribir versiones: figura_v1.scad, figura_v2.scad…
- Antes de enseñar un resultado: generar 4 vistas PNG (frontal, lateral, 3/4, superior) en
  salida/previews/ y revisarlas. Seguir el proceso de 11 pasos de PLAN_PREMIOS_3D.md.
- Al cerrar una figura: apuntarla en figuras/INDICE.md y añadir aquí las lecciones aprendidas.
- Fecha por defecto en la placa: 28/12/2026.

## Lecciones aprendidas
(se va rellenando figura a figura)
```

## Apéndice B · Plantilla para abrir cada sesión de figura

```
Figura para el premio: "<título que va en la placa>".
Escala: <1 / 1.4 para el MVP>.
Concepto: <qué representa> + pose o gesto distintivo: <cuál>.
Referencia: <imagen adjunta + qué quiero copiar de ella y qué no>.
Estilo: estatuilla de oro liso sin cara, como el MVP v5 (ver "Dirección artística" en CLAUDE.md).
Sigue el proceso de PLAN_PREMIOS_3D.md. Empieza por el paso 3: descríbeme pose,
proporciones y accesorio antes de modelar nada. Usa lib/base_premio.scad.
```
