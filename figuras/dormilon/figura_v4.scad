// =====================================================================
//  EL QUE SE DUERME EN LLAMADA — figura v4: la cama original (v1) con la persona sin cara
//  La forma se esculpe en figura_v4.py ("arcilla digital") y se guarda en
//  figura_v4.stl. Este archivo solo la carga para que premio.scad la una a la base.
//  Si cambias medidas en figura_v4.py, vuelve a generarla:  python figura_v4.py
//  Escala 1, apoyo en z=0, centrada en XY, mirando a -Y.
// =====================================================================

ORO = "#d4af37";   // solo para la vista previa: la estatuilla es de un único color

module figura() {
    color(ORO) import("figura_v4.stl", convexity = 10);
}

// Vista de la figura sola (se ignora cuando otro archivo la usa con "use")
figura();
