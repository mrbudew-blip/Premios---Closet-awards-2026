// DÚO DEL AÑO — escena v2: los dos premios (juntos o separados), solo para VERLOS y para las fotos.
// Lo que se imprime son premio_izq.scad y premio_der.scad (cada uno, su propio STL).
//   SEP   = separación entre los dos premios (0 = encajados)
//   QUE   = 0 (los dos) | 1 (solo el de la izquierda) | -1 (solo el de la derecha)
//   PARTE = "todo" | "negro" | "placa" | "texto"  (piezas para las fotos en Blender)
use <../../lib/base_premio.scad>
use <../../lib/partes_render.scad>

TITULO = "Dúo del año";
FECHA  = "28/12/2026";
SEP = 0;
QUE = 0;
PARTE = "todo";
CALIDAD_FINAL = false;
$fn = CALIDAD_FINAL ? 72 : 40;

module figura_duo(lado) {
    if (lado > 0) import("figura_izq_v2.stl", convexity = 10);
    else          import("figura_der_v2.stl", convexity = 10);
}

for (l = [1, -1])
    if (QUE == 0 || QUE == l)
        translate([-l * (35 + SEP / 2), 0, 0]) {
            if (PARTE == "todo") base_duo(titulo = TITULO, fecha = FECHA, lado = l) figura_duo(l);
            else partes_render_duo(PARTE, TITULO, FECHA, l, 1);
        }
