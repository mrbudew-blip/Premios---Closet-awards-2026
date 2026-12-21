# Closet Awards — figuras para premios, impresión en resina

- Objetivo: un STL por premio (base común + figura propia). La impresión la hace el usuario.
- Impresora: Elegoo Saturn 4 Ultra 16K — plato ≈ 211.68 x 118.37 mm, altura máx 220 mm.
- La base y el montaje del premio se hacen en OpenSCAD (.scad); las figuras se esculpen en Python
  y llegan a OpenSCAD como STL (ver "Cómo se hace una figura"). Unidades: mm. Salida: STL en salida/stl/.
- Foto de referencia de la base: lib/ref/base_foto.webp (forma: placa dorada inclinada) y formato de la
  placa (v2, pedido por el usuario): lib/ref/placa_closet_awards.webp → logo THE / CLOSET / AWARDS a la
  izquierda, raya vertical y, a la derecha, el título del premio y la fecha.
- La base vive en lib/base_premio.scad:  base_premio(titulo, fecha, escala) { figura(); }
  NUNCA reescribir la base dentro de una figura; si hay que cambiarla, se cambia en lib/.
- Cada figura va en figuras/<nombre>/ con module figura(): pies en z=0, centrada en XY y
  dentro de la zona libre de la base: zona_libre() = [50, 22] mm a escala 1 (ver lib/base_premio.scad).
  Base a escala 1: 70 x 40 x 27 mm; la cara superior queda a z = base_altura() = 27.
- Las figuras SIEMPRE se diseñan a escala 1. El parámetro `escala` de base_premio() escala todo
  (base + texto + figura) de forma uniforme al exportar (p. ej. 1.4 para el MVP).
- base_premio() hunde la figura 0.2 mm en la base (EMBED) para que salga un único sólido.
- Título de la placa: un texto; la base lo ajusta solo al hueco (mide el ancho real con textmetrics) y,
  si en una línea las mayúsculas quedarían < 3,5 mm, lo parte en dos (o se le da la lista de 2 líneas).
  Con ~14 caracteres sale en una línea de 3,7-5 mm. Si sale < 3,4 mm la base avisa con un ECHO "AVISO".
  TODO el contenido de la placa va grabado hacia dentro 0,8 mm (hendiduras para pintar): CLOSET en
  Palatino Linotype Bold, THE/AWARDS en Bahnschrift SemiBold, título en Bahnschrift SemiBold Condensed
  y fecha en Bahnschrift Condensed (fuentes de Windows). La v1 de la base llevaba solo título y fecha en Liberation Serif Bold,
  grabados 0,4 mm.
- Ejecutar OpenSCAD por línea de comandos: "C:\Program Files\OpenSCAD (Nightly)\openscad.com"
  -o salida.stl|salida.png [--imgsize=1400,900 --camera=ojoX,ojoY,ojoZ,centroX,centroY,centroZ
  --projection=p --colorscheme=Tomorrow] archivo.scad
  (el frente de la base mira a -Y; vista frontal = ojo en y negativa).
- El STL final sale de pie (base plana en z=0), un único sólido, sin soportes ni inclinación.
- Estilo: estatuilla de premio dorada clásica (ver "Dirección artística" más abajo).
- Impresión: pared mínima 1.2 mm; partes manipulables >= 1.5 mm; solapar piezas >= 0.2 mm;
  detalles grabados >= 0.4 mm. Medidas clave como variables al inicio del archivo.
- Preview con $fn bajo (24); exportación final con $fn >= 64.
- No sobrescribir versiones: figura_v1.scad, figura_v2.scad… (y figura_vN.py / figura_vN.stl).
- Antes de enseñar un resultado: generar 4 vistas PNG (frontal, lateral, 3/4, superior) en
  salida/previews/ y revisarlas; al usuario se le enseñan las fotos en oro (render_oro.ps1).
  Seguir el proceso de 11 pasos de PLAN_PREMIOS_3D.md.
- Al cerrar una figura: apuntarla en figuras/INDICE.md y añadir aquí las lecciones aprendidas.
- Fecha por defecto en la placa: 28/12/2026 (la base quita los espacios: "28 / 12 / 2026" sale igual).
- Git: repositorio en https://github.com/mrbudew-blip/Premios---Closet-awards-2026 (rama main).
  Solo se sube lo que el usuario da por bueno: cada figura o cambio se trabaja en una rama
  (p. ej. figura/<premio>-vN), y cuando el usuario lo aprueba se hace commit, se une a main y se sube.
  Los STL pesan ~40-50 MB (GitHub rechaza archivos > 100 MB): no subir versiones descartadas.
- El usuario no sabe de modelado 3D: explicar en lenguaje llano, en español, y decirle
  exactamente qué tiene que hacer en cada paso.

## Dirección artística: NORMA PARA TODAS LAS FIGURAS (pedida por el usuario; sustituye al estilo chibi)
- **Acabado tipo premio Oscar:** todo de oro metálico pulido, un solo color, superficies lisas y
  brillantes. Sin texturas, sin colores por zonas, sin pintura.
- **Nada de formas tipo esfera-cilindro:** quedan cutres. Ninguna parte puede leerse como bola,
  tubo, cápsula o bloque pegado. Las formas básicas solo se usan por dentro y se funden con uniones
  suaves, para que la figura parezca esculpida de una sola pieza, sin juntas.
- **Sobria, digna de unos premios profesionales:** sin cara (cabeza lisa; como mucho la forma de la
  mandíbula y la barbilla), sin ojos, boca, orejas, mechones de pelo ni dedos marcados. Nada de
  detalles pequeños: la figura se lee por su silueta y por las sombras de los volúmenes grandes
  (hombros, pecho, cintura, brazos, piernas).
- Anatomía humana estilizada (~8 cabezas de alto), proporciones naturales y musculatura moderada.
  Ni chibi ni muñeco articulado. Sin ropa, capas, trajes, guantes, botas ni cinturones.
- **Pose con actitud, propia de cada premio** (no hace falta la pose rígida del Oscar); pies bien
  apoyados en la base. Si la figura sostiene un objeto (p. ej. la copa del MVP), el objeto sigue las
  mismas normas: liso, del mismo oro, sin adornos pequeños y fundido con la mano.
- Los requisitos técnicos de impresión de arriba no cambian.

## Cómo se hace una figura (flujo actual)
- La forma se esculpe en figuras/<nombre>/figura_vN.py ("arcilla digital": volúmenes de distancia
  fundidos con uniones suaves → piel con marching cubes → suavizado). Genera figura_vN.stl a escala 1,
  pies en z=0, centrada, mirando a -Y. Necesita python + numpy + scipy + scikit-image
  (pip install --user scikit-image). Ejemplo de referencia: figuras/mvp/figura_v5.py
  (trae huso, superelipsoide y la copa de revolución, reutilizables).
- Herramientas comunes en lib/escultura.py (uniones, volúmenes, Bézier, siluetas 2D, malla,
  STL, --res/--revisar): las figuras nuevas lo importan en vez de copiar código
  (ejemplo: figuras/suertudo/figura_v1.py). La figura del MVP v5 no lo usa y no se toca.
- Prueba rápida: python figura_vN.py --res 0.25 · final: python figura_vN.py (malla de 0,1-0,12 mm, ~1 min).
  Imprimibilidad: python figura_vN.py --revisar (paredes < 1,2 mm y rendijas < 0,6 mm, a escala 1).
- figura_vN.scad solo importa el STL dentro de module figura(); premio.scad lo une a la base con
  use <figura_vN.scad>. Si cambias el .py, vuelve a ejecutarlo antes de exportar el premio.
  Excepción: muebles y objetos de caras planas (el armario de «closet») se hacen directamente en
  figura_vN.scad, sin .py ni STL de figura (ver lecciones de «Closet»).
- STL final + comprobación: herramientas\vistas.ps1 -Archivo figuras\<n>\premio.scad -Nombre <n>_vN -Stl
  (STL binario en salida/stl/, 4 vistas OpenSCAD y revisión: piezas sueltas = 1, aristas defectuosas = 0).
  Revisar cualquier STL suelto: python herramientas\revisar_stl.py archivo.stl
- Fotos en oro (Blender 5.3): herramientas\render_oro.ps1 -Archivo figuras\<n>\premio.scad -Nombre <n>_vN
  [-Vistas "frontal,lateral,tres_cuartos,superior,detalle" -Muestras 128 -Px 1200]
  Para probar rápido: -Muestras 24 -Px 800 -ReusarBase (no re-exporta la base) y python figura_vN.py --res 0.2.
  Vistas extra para revisar (no hace falta enseñarlas): espalda, tres_cuartos_b.
  Vista para enseñar los premios (la pidió el usuario): frontal_alta = de frente, algo elevada y girada
  a la derecha; espalda_alta es la misma por detrás. Primer plano de la placa: placa.
  Figuras hechas en OpenSCAD (caras planas): añadir -Facetas.
  Fotos en gris tipo arcilla (para revisar formas sin los reflejos del oro): -Gris. Variables de la escena:
  -Definir "QUE=1;SEP=30" (solo números: el texto entre comillas rompe la llamada a OpenSCAD).
  Vistas cabeza / cabeza_der / cabeza_izq: primer plano del punto más alto (no sirven si una mano
  queda por encima de la cabeza).
  → salida/previews/<n>_vN_oro_<vista>.png. Las piezas de la base para las fotos salen de premio.scad
  con PARTE = "negro" | "placa" | "texto" (lib/partes_render.scad; no modifica la base).

## Lecciones aprendidas
### MVP del Año (v1-v3 chibi/superhéroe → v4 estatuilla dorada)
- Músculos con volúmenes amplios y suaves (k 2-6). Discos finos sobre el pecho parecen una coraza.
- Piernas como dos volúmenes largos (muslo y pierna) con los músculos fundidos encima; encadenar
  trozos cortos deja "anillos" en las rodillas.
- Pelvis estrecha y entrepierna con fusión pequeña + surco de sombra entre los muslos; si no, sale
  cadera de reloj de arena o un bulto tipo bañador.
- Pelo: casquete que adelgaza hasta ~0,3 mm en el borde (si no, parece gorra o visera); ondas
  que se desvanecen junto a la línea del pelo y donde convergen (coronilla/nuca), o salen pinchos.
- Cejas como dos volúmenes separados: una barra continua parece unas gafas.
- Las rendijas finas (mano-pecho, pulgar, muslos, arco del pie sobre la base) crean túneles de
  resina: o se funden del todo (k mayor) o se separan con claridad. Planta del pie plana y completa.
- Agujeros pasantes (genus) del premio completo: cada ventana brazo-torso, cada asa y el hueco entre
  las piernas y la base cuentan 1 (v4: 3; v5: 1 ventana + 2 asas + 1 piernas = 4). Si sale un número
  mayor del esperado, hay un túnel fino que hay que buscar.
- Si el volumen se calcula por franjas de z, el margen para saltarse partes lejanas debe ser
  mayor que el mayor radio de fusión; si no, salen escalones horizontales en la piel.
- Blender: stl_import(global_scale) escala el objeto, no la malla → aplicar
  ob.data.transform(ob.matrix_world); después bound_box queda desfasado: medir con los vértices.
  HDRI de estudio en bpy.utils.resource_path("LOCAL")/datafiles/studiolights/world/studio.exr.
  El especular dieléctrico agrisa los negros: Specular IOR Level 0 en el suelo, base con brillo bajo.
- OpenSCAD: con ~1 millón de triángulos exportar STL binario (--export-format binstl); el de texto
  ocupa ~5 veces más.
- PowerShell 5.1: Get-Content/Set-Content sin -Encoding utf8 estropean las tildes (á → Ã¡).

### MVP del Año v5 (pose de campeón con la copa: la que quiere el usuario)
- NO cambiar una pose que el usuario ya aprobó sin preguntarle: la v4 (pose de Oscar, manos en el
  pecho) la rechazó. Pose aprobada del MVP: piernas abiertas, puño izquierdo en la cadera con el codo
  fuera y brazo derecho levantando la copa (imagen de referencia: héroe con los puños en la cintura).
- Cabeza sin cara: cráneo + plano de la cara + mandíbula + barbilla + volumen de pelo sin bordes.
- Copa de trofeo: sólido de revolución con un perfil suave (PchipInterpolator sobre puntos
  altura→radio), boca poco profunda y asas como arcos de toro que entran en el cuenco por arriba y
  por abajo. Queda profesional y sin piezas pegadas. Sin pie: el puño esconde el arranque del tallo
  (un pie bajo el puño choca con la muñeca y parece un brazalete).
- Puños: ni bola (parece una cuenta de collar) ni bloque (parece un dado). Superelipsoide n≈2,4,
  asimétrico: el dorso sigue la línea del antebrazo y los dedos abultan del lado del tallo; muñeca algo
  marcada (fusión pequeña) para que se lea la mano.
- Músculos de miembros inclinados con volúmenes orientados a lo largo del miembro (función huso),
  no con elipsoides alineados con los ejes. Codos y antebrazos con fusiones grandes (k 2-2,5): con
  fusiones pequeñas el brazo parece una ristra de bultos.
- Brazo alzado: un "dorsal estirado" del costado al brazo deja la axila limpia y continua.
- Postura abierta: las piernas separadas evitan las rendijas entre los muslos de la v4.
- En la vista superior, los reflejos del oro pulido pueden parecer bultos: medir la malla antes de tocar.

### El más suertudo v1 (trébol de cuatro hojas)
- Formas planas con volumen (hojas, alas, placas): silueta 2D como curva (CubicSpline periódica)
  -> distancia 2D en una tabla (esc.silueta) -> se "infla": canto de media elipse por delante y por
  detrás + caras abombadas según la silueta difuminada (gaussiana). Nada de bolas.
- Abombado: NUNCA usar la distancia al borde como altura en toda la hoja (deja aristas en el eje
  medio); la silueta difuminada da una cúpula sin pliegues.
- El canto con extrusión redondeada + abombado empinado deja un "ribete" (doble contorno): mejor
  perfil elíptico continuo desde el borde.
- La distancia tiene que ser buena también junto al canto: multiplicar "altura - z" por un factor
  de pendiente la hace muy pequeña y, al fundir piezas, salen aletas finas. Calcular la distancia
  real a la elipse del canto.
- Si una pieza cambia de fórmula según la zona (canto / cara), los detalles (venas) tienen que estar
  en las dos: si no, sale un corte fino en la frontera (lo detecta --revisar como "rendija").
- Venas y grabados: el alisado se come ~0,1 mm; diseñarlas a 0,53-0,55 para que queden >= 0,4
  (medirlas en la malla final comparando con los lados).
- Tallo de tramos encadenados: unirlos con min normal (hmin), no con smin, o salen anillos. Su
  arranque (tapón redondo) escondido dentro de otra pieza, o desde arriba se ve una bolita.
- Tallo entre dos hojas: abrir un poco esas hojas y fundir fuerte junto al centro (k ~4), bajando
  la fusión más abajo; si no, quedan rendijas tipo cremallera a los lados.
- Genus esperado del premio del trébol: 0. Medidas: 70 × 40 × 80,9 mm a escala 1.
- Blender: la cámara recorta lo que está a < 10 cm (clip_start por defecto); render_oro.py usa 1 mm
  para que los primeros planos (detalle) no salgan cortados.

### El más gracioso v2 (emoji riendo con lágrimas; excepción: sí lleva cara)
- La v1 (cabeza realista riendo) NO gustó: el usuario quiere el emoji de llorar de risa, con una
  imagen de referencia, en un disco grueso de pie (no una bola) y todo en oro. La v1 se borró.
- Disco: canto redondeado (caja 2D redondeada girada en torno al eje de delante a atrás) + abombado
  por delante y por detrás (medio elipsoide fundido, k 5). 46 mm de diámetro, 12 mm de canto, echado
  5° hacia atrás, el borde de abajo hundido 2 mm en z = 0 y un ensanche hacia los lados que lo planta.
- Rasgos de una imagen plana: medir los puntos sobre la imagen en fracciones del radio (u, v) y
  dibujarlos con Bézier; se colocan sobre la piel con una tabla de la altura de la cara YF(x, z).
  Relieve de un trazo = tubo en el espacio (distancia en el plano de la cara, altura sobre YF).
- Lágrimas del emoji: cono redondo (punta fina bajo el rabillo, gota grande), algo aplastado de
  delante a atrás y fundido con k pequeño (0,9) para que se lea la silueta de gota. La gota tiene que
  ir sobre la cara: en el canto del disco parece un bulto. Dejar hueco claro con la comisura.
- Boca: contorno 2D redondeado (_redondear: reparto por longitud + gaussiana circular) para que las
  comisuras no hagan rendija; hueco con el suelo paralelo a la piel; banda de dientes que llega hasta
  las comisuras (como en el emoji) y por detrás hasta el fondo, fundida (k 1,2).
- Cualquier volumen que se calcule en ejes girados (disco, cabeza) necesita desactivar el recorte por
  franjas de z (esc._SLAB) mientras se evalúa; si no, desaparecen piezas (pasó con las lágrimas).
- En el oro pulido, un redondeo cóncavo largo puede verse en la foto como una "cremallera" de
  reflejos. Antes de tocar nada, comparar la malla con el campo en esa línea (perfil por rayos).
- De la v1 (cara realista), por si vuelve a hacer falta: los surcos no deben empezar pegados a otro
  rasgo (entre dos surcos casi juntos queda una aleta fina); un labio de abajo sin carne debajo queda
  como reborde fino; para localizar rendijas, revisar solo una caja y sacar un corte de texto.

### Lote: Dormid@ en llamada (v4), Deja en visto, Desaparecid@ y Siempre tarde (v1)
- lib/escultura.py se salta las piezas "lejanas" por franjas usando la z del MUNDO (cono_redondo,
  elipsoide, huso). Si se llaman con coordenadas locales (cabeza girada, móvil inclinado, reloj
  ladeado), desaparecen trozos en algunas franjas: campanas flotando, nariz cortada. En esas figuras,
  poner esc._SLAB a (-1e4, 1e4) al principio de campo() (sin recorte; algo más lento).
- Siluetas 2D hechas con máscara + EDT: en bordes casi rectos, difuminar el sdf solo 1 celda deja
  escalones que el oro pulido enseña como rayas. Difuminar 4 celdas (0,2 mm) los quita.
- Relieves sobre una cara (ticks, marcas, agujas): limitarlos a la zona de delante de la cara
  (max(d, -n - 1)); si no, el relieve sigue hacia atrás como un prisma sin fin.
- Túneles inesperados (genus > 0) en escenas: piezas que se tocan en dos sitios (cabeza que roza
  un relieve del cabecero, móvil apoyado entre colchón y almohada, cuello sobre la almohada).
  Rellenar el hueco (sábana bajo el móvil, almohada que sube al cuello) o separar >= 0,6 mm.
  Para encontrarlos: python herramientas\buscar_tunel.py figura.py pieza1 pieza2 ... (quita piezas
  de una en una y cuenta los agujeros).
- --revisar da falsos positivos: "paredes finas" en el borde de pies ensanchados junto a z = 0, y
  "rendija" en las grietas grabadas a propósito.
- Escenas pequeñas (cama a escala 1): la cabeza mide ~7 mm; girar la cara hacia el público (~50°)
  para que se lea de frente, y subir la manta hasta los hombros (sin brazos, los hombros sueltos
  parecen muñones).
- Premio sin figura (Desaparecido): figura() vacío; el STL sale idéntico byte a byte a la base sola
  (comprobado con md5 contra base_premio() sin hijos).
- Dormid@ en llamada: el usuario probó la cama de pie (v2) y en diagonal, sin cabeceros y con patas
  (v3), y volvió a la cama tumbada de la v1. Aprobada la v4 = v1 sin cara. Una escena larga girada en
  diagonal no cabe en la zona libre (50 × 22): obliga a reducirla ~50 %; preguntar antes.
- Una cama (o mesa) sobre patas: el fondo queda en el aire y no se imprime sin soportes; esconder
  debajo un bloque retirado de los bordes y en sombra.

### El más sabio v1 (búho leyendo un libro; excepción: lleva ojos y pico)
- Alas que no parecen piezas pegadas: no se suman como volúmenes, sino que "engordan" el cuerpo
  (d = cuerpo - alas): silueta del ala medida sobre el costado (ángulo alrededor del eje × radio) y
  un grosor que se desvanece en el borde (suave(-sd/2)) y bajo la cabeza (rampa en z).
- Ojos: un surco de iris en anillo + el borde del ojo abombado se leen como unas gafas. Mejor ojo
  de escultura clásica: iris en cuenco poco hondo y pupila taladrada, algo bajados (mira al libro),
  y discos de la cara anchos y suaves (k 1,6), no ceñidos al ojo.
- Plumas del pecho: arcos largos de lado a lado parecen costillas; mejor 7 escamas pequeñas en
  tresbolillo, en media caña (sqrt(d² + piel²) - r) que se estrecha hacia las puntas.
- Surcos grabados (texto, cantos de hojas, iris): acotarlos por TODOS los lados. Sin tope siguen
  más allá de la pieza y cortan el pecho, las alas o el interior de la cabeza (túneles; el anillo del
  iris seguía por dentro de la cabeza). Si los surcos de dos caras se tocan bajo una esquina, la
  esquina queda de puente (túnel); si un surco pasa a < 1 mm de otra pieza, la unión suave hace de
  puente. Para encontrarlos: variantes del .py quitando grupos de surcos (fuente con reemplazos).
- Un genus a --res 0,25 puede ser falso (surcos de ~2 celdas) y uno a 0,1 puede no verse a 0,15:
  comprobar siempre el STL final.
- Libro en las manos imprimible: la barriga sube a recibir el lomo y las puntas de las alas sujetan
  las esquinas por debajo; el canto de atrás se hunde en el pecho. Nada queda en el aire.
- Fondo máximo 22 mm: el libro sobresale por delante; ajustar fondo de la cabeza y posición del
  libro, y centrar en Y con un desplazamiento (Y_AJUSTE) antes de exportar.

### Correa del año v1 (cachorro chibi con correa; excepción: chibi y con cara, como el búho)
- Correa de cinta pegada al cuerpo: puntos de control -> tramos rectos (np.interp) cada 0,05 mm ->
  gaussiana -> proyección sobre la piel (smin del cuerpo con el suelo, k 3) -> varias vueltas de
  "suavizar + sacar fuera solo los puntos que quedan dentro". Con CubicSpline la curva se pasaba de
  largo y hacía un bucle de radio 0,2-0,5 mm en el rincón muslo-suelo: el borde salía moteado y a
  resolución 0,1 aparecían cientos de trozos sueltos. Comprobar el radio de giro mínimo (>= 1,5 mm).
- Sección de la cinta = rectángulo redondeado barrido con el marco (tangente, normal de la piel), con
  la muestra más cercana (cKDTree). La unión de "rebanadas" (k vecinos) fue peor: más trozos cuanto
  más fina la malla. La cinta se hunde 2,5 mm en la piel: lo que se ve son 1,8 mm, pero la pieza
  tiene 4,3 de canto y no queda nada en el aire.
- Asa: lazo plano sobre la base, en dos tramos que se solapan 3 mm fundidos (smin 0,8); el final
  vuelve y se esconde dentro de la propia correa. Un tramo que se cruza consigo mismo da rendijas.
  Agujero del asa >= 7 × 4 mm (si es pequeño, la superior lo lee como una llave o una arandela).
- Collar: banda (plano inclinado ± 1,4 mm) recortada también en radio; si no, por detrás rellena el
  surco de la nuca y en la lateral parece una repisa.
- Huella sobre la base: patas, caderas, cola y correa tocaban la base como 5 islas unidas solo por
  arriba, con rendijas de < 1 mm entre el perro y la base. Una "suela" baja (elipsoide de 1 mm de
  alto bajo el cuerpo, fundida k 1,2) la deja en una sola isla; más grande se ve como un charco.
  Comprobar con cortes del campo a z 0,05-1 (ndimage.label: islas y huecos cerrados).
- --revisar marca "paredes finas" en el borde de la suela junto a z = 0: falso positivo conocido.

### Base v2: placa «The Closet Awards» (texto grabado 0,8 mm para pintar)
- Cambiar la base = solo lib/base_premio.scad (+ lib/partes_render.scad para las fotos); los premio.scad
  no se tocan. Se trabajó en un worktree aparte (.claude/worktrees/base-v2) porque la carpeta principal
  tenía abierta la rama de otra sesión.
- Grabado más hondo que el relieve de la placa (0,8 > 0,5): hay que restar las letras del bloque negro
  y de la placa (cuerpo_negro / placa); si solo se resta de la placa, el fondo queda tapado por el bloque.
- textmetrics() ya viene en OpenSCAD Nightly (sin --enable): mide el ancho real de cada texto. Con
  spacing, size.x es lo visible y advance incluye el hueco extra tras la última letra: centrar con
  size/position, no con halign. spacing multiplica TODO el avance: 1,14 encoge el título un 12 %.
- A escala 1 las letras de 2 mm con remates (Palatino, Georgia, Cambria, Constantia) tienen la mitad del
  contorno por debajo de 0,4 mm: las palabras pequeñas del logo van en palo seco (Bahnschrift). CLOSET
  (3,9 mm) aguanta en Palatino Bold engordando el contorno 0,08 (offset) y separando las letras (1,05).
- Letra muy negrita = huecos de la o, e, a, 8 de < 0,4 mm (se rellenan de resina o de pintura): título en
  SemiBold Condensed y fecha en Condensed normal. Lo que baja de la línea (g, p, @) y la barra / de la
  fecha (sube más que los números) necesitan su hueco: se mide con textmetrics (position.y y size.y).
- herramientas/medir_grabado.py mide el SVG 2D del grabado (OpenSCAD -o x.svg con plano_grabado y
  plano_placa de lib/partes_render.scad): ancho de los trazos, oro entre letras distintas (puentes) y
  huecos cerrados, con su posición. Las puntas de la estrella y las esquinas dan anchos ~0,1: no son
  fallos (mirar el recorte de la imagen antes de tocar nada).
- render_oro.ps1 tiene una vista "placa" (primer plano de la placa, de frente a la cara inclinada).

### Closet v1 (premio «Closet», 2026 EDITION: armario cerrado con «CLOSET» tallado detrás)
- Placa distinta al resto: base_premio(titulo = "2026 EDITION", fecha = "") → sin fecha, el texto queda
  solo y centrado (ya lo hacía la base; no hubo que tocar la disposición).
- La palabra del logo está en lib/base_premio.scad como palabra_closet_2d(ancho) (CLOSET con la
  estrella en la O). Al sacarla del logo, la placa salió idéntica: comprobarlo exportando el SVG del
  grabado antes y después (md5). Ojo: en OpenSCAD, una variable del módulo con el mismo nombre que un
  parámetro lo pisa sin avisar.
- La palabra se lee bien por detrás con translate([0, fondo/2 - prof, z]) rotate([90, 0, 180])
  linear_extrude(...). A 24 mm de ancho pasa medir_grabado igual que en la placa.
- El usuario eligió la palabra en la espalda del armario (no en una pared detrás ni en letras de pie):
  de frente, un armario alto la taparía.
- Mueble en OpenSCAD, no en Python: losas de esquinas redondeadas (hull de capas finas con offset) y
  cantos redondeados con hull de capas; cornisa en chaflán de 45° y bordes de los paneles hundidos
  también a 45° → se imprime de pie sin soportes. Puertas en relieve 0,6 mm con junta de 0,8 mm.
- Fotos de una figura de caras planas: con el sombreado suave normal salen rayas en diagonal (los
  triángulos largos de las caras planas llegan a los cantos redondeados). render_oro.ps1 -Facetas parte
  las aristas de más de 30° y pondera las normales por área (modificador Weighted Normal).
- Medidas: armario 30,8 × 16,9 × 52; premio 70 × 40 × 78,8 a escala 1. Genus 0.

### Boca suelta v1 (burbuja de cómic con grawlix # @ * !)
- Hecha sobre la burbuja de «Deja en visto» (silueta 2D inflada + pico que baja a la base como pie).
  El usuario pidió bultos del contorno poco marcados: LOBULO_HONDO 0,02 (0,05 le parecía mucho).
  Puntas romas en el contorno (grito de cómic) se probaron y parecían una patata derretida.
- Símbolos dibujados con trazos (polilíneas con grosor variable), no con tipografía; se unen en una
  máscara, cierre de 0,45 mm (sin rendijas en V entre brazos) y distancia con EDT + difuminado.
- En el oro pulido, un trazo de cara plana refleja oscuro en el centro y parece hueco o un contorno
  doble: lomo casi de tubo (hombro ~ medio grosor), trazo >= 2,5-2,8 mm y relieve ~2,2 mm.
- Antes de esculpir, dibujar el plano 2D (--plano) y medir huecos entre símbolos (>= 1,5 mm) y
  distancia al borde: ahorra iteraciones de malla y fotos.

### Dúo del año v4 (dos premios que encajan como un puzle; excepción: ropa y manos con dedos)
- Son DOS premios, cada uno con su STL (premio_duo_izq.stl / premio_duo_der.stl); nunca se unen en uno.
  La base es base_duo(titulo, fecha, lado) de lib/base_premio.scad: lado = 1 el izquierdo (saliente del
  encaje en su lado derecho, x = +35), lado = -1 el derecho (ranura vertical pasante: círculo r 5,45 en
  x = -29,25 + cuello de ± 3,2 en y). escena_vN.scad monta los dos juntos solo para fotos (QUE = 0 los dos,
  1 izquierdo, -1 derecho; SEP = separación) y lib/partes_render.scad tiene partes_render_duo().
- El usuario rechazó la v1-v2 (pelo, poses de presentar y señalar) y aprobó la v3: los dos a punto de
  hacer un «dap up» (foto figuras/duo/refs/referencia_dap_up.png), calvos y sin cara. Izquierdo casi de
  perfil, mano derecha abierta con la palma arriba a la altura de la cintura; derecho echado hacia delante
  con la cabeza baja (se ríe) y la mano derecha por encima de la cabeza, palma abajo. «No hagas un espejo
  horizontal»: cada figura con su propia pose. La mano derecha del de la derecha NO señala.
- Pelo: de pinchos (secciones n = 1,5) parecía dedos o una corona; casquete redondo, un casco con visera.
  Por eso son calvos. La cabeza lisa del MVP sirve tal cual (las cejas y pómulos con elipsoides abultan).
- Cuerpos con barridos (eje curvo + sección superelipse que cambia a lo largo) y la ropa como capas
  aparte: la camiseta empieza en el bajo con canto redondeado y la manga se corta en su final. Hacer el
  bajo restando campos dejó dientes de sierra.
- Las figuras se escriben mirando a +X y la derecha se refleja (x -> -x) al final. Las dos van acercadas
  11 mm a la unión para que las manos se encuentren (quedan a 9,4 mm entre sí).
- Rendijas de resina típicas de figura con ropa (--revisar): brazo que cuelga junto a la cadera
  (separar la muñeca 1-3 mm), entrepierna (elipsoide de tela, k 1,2), fondo de la axila (elipsoide de
  tela, k 0,9) y barbilla sobre el cuello de la camiseta con la cabeza baja (relleno de garganta). Para
  medirlas: columnas verticales del campo buscando «fuera» entre dos «dentro» y quedarse con las que
  tienen distancia > 0,15 dentro del hueco (las demás son roces de la rejilla).
- Antebrazo alzado sobre la propia cabeza: dejar >= 2 mm. Huella del derecho a >= 0,6 mm de la ranura.
- Genus 1 en cada premio (piernas + base). Medidas a escala 1: izquierdo 81 × 40 × 101,5 y derecho
  77,2 × 40 × 101,6 (la mano alzada sobresale 7 mm de su base, por encima de la del compañero).
- En 3 partes (Premios_3_Partes, premios 12 y 13): no está en Premios_Por_Partes; se separa allí con
  separar_premios.py --origen salida/stl --solo duo_izq,duo_der y dividir_bases.py --origen Premios_3_Partes
  (comandos en su LEEME). Un tetón Ø 2,4 por zapatilla, como el MVP. El saliente del encaje llega a z = 27,
  0,01 mm por encima del corte (26,99): sin base_extra en anclajes.py salía con la figura como lámina suelta.
  Esas herramientas necesitan pip install --user shapely manifold3d trimesh rtree.
