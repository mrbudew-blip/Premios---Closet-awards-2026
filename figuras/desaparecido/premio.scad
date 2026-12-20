// DESAPARECIDO DEL AÑO — premio completo (solo la base: la figura está vacía). Esto es lo que se exporta a STL.
// Para cambiar de versión de figura, cambia el número en la línea "use <figura_vX.scad>".
use <../../lib/base_premio.scad>
use <../../lib/partes_render.scad>
use <figura_v1.scad>

TITULO = "Desaparecid@";
FECHA  = "28 / 12 / 2026";
ESCALA = 1;

CALIDAD_FINAL = false;                 // true al exportar el STL definitivo
$fn = CALIDAD_FINAL ? 72 : 40;

// "todo" = premio completo (lo que se imprime).
// "negro", "placa", "texto" = piezas de la base solo para las fotos en Blender.
PARTE = "todo";

if (PARTE == "todo")
    base_premio(titulo = TITULO, fecha = FECHA, escala = ESCALA) {
        figura();
    }
else
    partes_render(PARTE, TITULO, FECHA, ESCALA);
