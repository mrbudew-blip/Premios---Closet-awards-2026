// PREMIO «CLOSET» — premio completo (base + figura). Esto es lo que se exporta a STL.
// Su placa es distinta a la del resto: a la derecha del logo solo pone «2026 EDITION»
// (sin título de premio ni fecha). Para cambiar de versión de figura, cambia el número
// en la línea "use <figura_vX.scad>".
use <../../lib/base_premio.scad>
use <../../lib/partes_render.scad>
use <figura_v1.scad>

TITULO = "2026 EDITION";
FECHA  = "";                           // sin fecha: el texto queda solo y centrado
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
