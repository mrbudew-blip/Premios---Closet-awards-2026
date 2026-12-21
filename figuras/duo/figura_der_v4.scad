// =====================================================================
//  DÚO DEL AÑO — figura DERECHA (echado hacia delante, levanta la mano derecha para chocar), v4
//  La forma se esculpe en figura_v4.py ("arcilla digital") y se guarda en
//  figura_der_v4.stl. Este archivo solo la carga para que premio_der.scad la una a su base.
//  Si cambias medidas en figura_v4.py, vuelve a generarla:  python figura_v4.py
//  Escala 1, apoyo en z=0, en coordenadas de su base (no centrada: va acercada a la unión).
// =====================================================================

ORO = "#d4af37";   // solo para la vista previa: la estatuilla es de un único color

module figura() {
    color(ORO) import("figura_der_v4.stl", convexity = 10);
}

// Vista de la figura sola (se ignora cuando otro archivo la usa con "use")
figura();
