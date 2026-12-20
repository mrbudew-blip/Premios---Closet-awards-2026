// Demostración de la base: título + una figura de prueba (solo para comprobar el encaje).
// Abre este archivo en OpenSCAD y pulsa F5 para verlo.
use <base_premio.scad>

TITULO = "Mejor Persona";   // prueba también: ["Siempre", "dormido"]  o  "El más quejica"
ESCALA = 1;

base_premio(titulo = TITULO, fecha = "28 / 12 / 2026", escala = ESCALA) {
    // figura de prueba: un cono con una esfera, con los pies en z=0
    cylinder(h = 10, r1 = 9, r2 = 6, $fn = 48);
    translate([0, 0, 15]) sphere(r = 6, $fn = 48);
}
