// =====================================================================
//  EL MÁS GRACIOSO — figura v2: emoji riendo con lágrimas (disco grueso de pie, oro liso)
//  La forma se esculpe en figura_v2.py ("arcilla digital") y se guarda en
//  figura_v2.stl (escala 1, apoyo en z = 0, centrada, mirando a -Y).
//  Si cambias el .py, vuelve a ejecutarlo antes de exportar el premio.
// =====================================================================
ORO = "#d4af37";

module figura() {
    color(ORO) import("figura_v2.stl", convexity = 10);
}

figura();
