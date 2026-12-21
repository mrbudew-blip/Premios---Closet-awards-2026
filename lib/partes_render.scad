// =====================================================================
//  Piezas sueltas de la base SOLO para las fotos en Blender (no se imprimen).
//  Incluye base_premio.scad tal cual, sin modificarla, y separa sus partes
//  para poder darles materiales distintos: cuerpo negro, placa dorada y
//  letras negras. El STL que se imprime sigue saliendo de base_premio().
// =====================================================================
include <base_premio.scad>

module partes_render(parte, titulo, fecha, escala) {
    scale(escala) {
        if (parte == "negro") cuerpo_negro(titulo, fecha);
        if (parte == "placa") placa(titulo, fecha);
        if (parte == "texto")              // lámina fina en el fondo de las letras grabadas
            sobre_cara_frontal()
                translate([0, -(PLACA_RELIEVE - TEXTO_PROF) + 0.01, 0])
                    rotate([90, 0, 0]) linear_extrude(0.05) grabado_2d(titulo, fecha);
    }
}

// Contenido grabado y contorno de la placa en 2D (para medirlos: herramientas/medir_grabado.py)
module plano_grabado(titulo, fecha) { grabado_2d(titulo, fecha); }
module plano_placa() { placa_2d(); }

// Variante «Dúo del año» (base_duo): lado = +1 lleva el saliente, -1 el hueco
module partes_render_duo(parte, titulo, fecha, lado, escala = 1) {
    scale(escala) {
        if (parte == "negro") cuerpo_negro_duo(titulo, fecha, lado);
        if (parte == "placa") placa(titulo, fecha);
        if (parte == "texto")
            sobre_cara_frontal()
                translate([0, -(PLACA_RELIEVE - TEXTO_PROF) + 0.01, 0])
                    rotate([90, 0, 0]) linear_extrude(0.05) grabado_2d(titulo, fecha);
    }
}
