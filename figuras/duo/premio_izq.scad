// DÚO DEL AÑO — premio IZQUIERDO: lleva el saliente del encaje (pieza en forma de puzle) en su lado derecho.
// Es UNO de los dos premios: cada uno se imprime por separado (su propio STL) y se juntan encajando
// las bases. Nunca se unen en un solo STL. Esto es lo que se exporta a STL.
// Para cambiar de versión de figura, cambia el número en la línea "use <figura_izq_vX.scad>".
use <../../lib/base_premio.scad>
use <../../lib/partes_render.scad>
use <figura_izq_v4.scad>

TITULO = "Dúo del año";
FECHA  = "28/12/2026";
ESCALA = 1;

CALIDAD_FINAL = false;                 // true al exportar el STL definitivo
$fn = CALIDAD_FINAL ? 72 : 40;

// "todo" = premio completo (lo que se imprime).
// "negro", "placa", "texto" = piezas de la base solo para las fotos en Blender.
PARTE = "todo";

if (PARTE == "todo")
    base_duo(titulo = TITULO, fecha = FECHA, lado = 1, escala = ESCALA) {
        figura();
    }
else
    partes_render_duo(PARTE, TITULO, FECHA, 1, ESCALA);
