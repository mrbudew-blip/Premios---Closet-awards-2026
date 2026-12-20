// =====================================================================
//  Piezas sueltas de la base SOLO para las fotos en Blender (no se imprimen).
//  Incluye base_premio.scad tal cual, sin modificarla, y separa sus partes
//  para poder darles materiales distintos: cuerpo negro, placa dorada y
//  letras negras. El STL que se imprime sigue saliendo de base_premio().
// =====================================================================
include <base_premio.scad>

module partes_render(parte, titulo, fecha, escala) {
    scale(escala) {
        if (parte == "negro") { zocalo(); bloque(); }
        if (parte == "placa") placa(titulo, fecha);
        if (parte == "texto")              // lámina fina en el fondo de las letras grabadas
            sobre_cara_frontal()
                translate([0, -(PLACA_RELIEVE - TEXTO_PROF) + 0.01, 0])
                    rotate([90, 0, 0]) linear_extrude(0.05) texto_2d(titulo, fecha);
    }
}
