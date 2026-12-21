// =====================================================================
//  DÚO DEL AÑO — BOCETO DE LA POSE (v1). NO es la figura final: es un maniquí
//  hecho de volúmenes simples para decidir la pose, el tamaño y el encaje antes
//  de esculpir. Las coordenadas de las articulaciones (mm, escala 1) servirán
//  luego de esqueleto para esculpir las figuras en Python.
//
//  Cada figura en coordenadas de SU premio: x hacia la derecha (vista de frente),
//  y hacia atrás (el frente mira a -Y), z hacia arriba, pies en z = 0.
//  Izquierda (lado = +1, con el saliente) mira a +x; derecha (lado = -1) mira a -x.
// =====================================================================
use <../../lib/base_premio.scad>

SEP   = 0;      // separación entre los dos premios (0 = encajados)
QUE   = "todo"; // "todo" | "izq" | "der"
FIGURAS = true; // false = solo las bases (para ver el encaje)
$fn = 24;

ORO = "#d4af37";
PELO = "#b8902a";

// ---------- articulaciones ----------
// Izquierda: zancada hacia el compañero, cuerpo inclinado, mano abierta con la palma hacia arriba
I = [
  ["cadera_d", [-1.5, -3.5, 35.5]], ["rodilla_d", [-8.5, -4.0, 19.5]], ["tobillo_d", [-16.5, -5.0, 3.5]],
  ["talon_d",  [-18.5, -4.5, 1.3]], ["punta_d",   [-9.5, -7.5, 1.1]],
  ["cadera_i", [ 1.5,  3.5, 35.5]], ["rodilla_i", [15.0,  4.0, 19.5]], ["tobillo_i", [17.5,  4.0, 3.5]],
  ["talon_i",  [15.5,  4.0, 1.3]],  ["punta_i",   [26.0,  4.5, 1.1]],
  ["pelvis",   [ 0.0,  0.0, 36.5]], ["cintura",   [ 2.0, -0.5, 44.5]], ["pecho", [4.5, -1.0, 53.0]],
  ["hombro_d", [ 1.1, -8.0, 59.5]], ["codo_d",    [-3.0, -10.0, 47.0]], ["muneca_d", [-7.0, -9.5, 36.0]],
  ["mano_d",   [-8.5, -9.0, 31.5]],
  ["hombro_i", [10.9,  6.0, 59.5]], ["codo_i",    [21.0,  1.5, 54.5]], ["muneca_i", [27.0, -1.5, 60.0]],
  ["mano_i",   [32.0, -2.5, 62.0]],
  ["cuello",   [ 7.0, -1.0, 62.5]], ["cabeza",    [ 8.5, -1.5, 68.0]],
];
// Derecha: de pie con las piernas abiertas, brazo levantado señalando, el otro abajo con el puño cerrado
D = [
  ["cadera_d", [-1.0,  3.5, 37.5]], ["rodilla_d", [-6.5,  3.5, 20.0]], ["tobillo_d", [-10.0, 3.5, 3.5]],
  ["talon_d",  [-8.0,  3.5, 1.3]],  ["punta_d",   [-17.5, 2.5, 1.1]],
  ["cadera_i", [ 1.0, -3.5, 37.5]], ["rodilla_i", [ 7.0, -4.0, 20.0]], ["tobillo_i", [11.0, -4.5, 3.5]],
  ["talon_i",  [13.0, -4.0, 1.3]],  ["punta_i",   [ 4.5, -8.0, 1.1]],
  ["pelvis",   [ 0.0,  0.0, 38.5]], ["cintura",   [-0.5, -0.5, 46.5]], ["pecho", [-1.0, -1.0, 55.0]],
  ["hombro_d", [-6.4,  6.0, 61.5]], ["codo_d",    [-18.0, 3.5, 65.5]], ["muneca_d", [-28.0, 0.5, 66.5]],
  ["mano_d",   [-30.0, 0.0, 66.5]], ["dedo_d",    [-33.0, -0.5, 67.0]],
  ["hombro_i", [ 3.4, -8.0, 61.5]], ["codo_i",    [ 6.0, -10.0, 49.0]], ["muneca_i", [7.5, -9.5, 38.0]],
  ["mano_i",   [ 8.0, -9.0, 34.5]],
  ["cuello",   [-2.0, -1.0, 64.5]], ["cabeza",    [-3.0, -1.5, 70.0]],
];
function p(e, n) = e[search([n], e)[0]][1];

// ---------- volúmenes del maniquí ----------
module bola(c, r) translate(c) sphere(r);
module tramo(a, b, ra, rb) hull() { bola(a, ra); bola(b, rb); }

module maniqui(e, pelo_largo) {
    color(ORO) {
        // piernas y pies
        for (s = ["_d", "_i"]) {
            tramo(p(e, str("cadera", s)), p(e, str("rodilla", s)), 3.4, 2.4);
            tramo(p(e, str("rodilla", s)), p(e, str("tobillo", s)), 2.3, 1.3);
            hull() { bola(p(e, str("tobillo", s)), 1.3); bola(p(e, str("talon", s)), 1.3);
                     bola(p(e, str("punta", s)), 1.1); }
        }
        // tronco
        hull() { bola(p(e, "cadera_d"), 3.2); bola(p(e, "cadera_i"), 3.2); bola(p(e, "cintura"), 3.6); }
        hull() { bola(p(e, "cintura"), 3.6); bola(p(e, "pecho"), 4.6);
                 bola(p(e, "hombro_d"), 2.6); bola(p(e, "hombro_i"), 2.6); }
        tramo(p(e, "cuello"), p(e, "pecho"), 1.7, 2.5);
        // brazos
        for (s = ["_d", "_i"]) {
            tramo(p(e, str("hombro", s)), p(e, str("codo", s)), 2.1, 1.6);
            tramo(p(e, str("codo", s)), p(e, str("muneca", s)), 1.6, 1.1);
            tramo(p(e, str("muneca", s)), p(e, str("mano", s)), 1.2, 1.4);
        }
        // cabeza
        translate(p(e, "cabeza")) scale([3.4, 3.8, 4.8]) sphere(1);
    }
    // pelo (solo para distinguirlos por la silueta)
    color(PELO) translate(p(e, "cabeza"))
        if (pelo_largo) translate([0, 0.8, 0.6]) scale([3.9, 4.4, 4.9]) sphere(1);
        else for (a = [-50, -20, 10, 40], b = [-30, 15])
            rotate([b, 0, a]) translate([0, 0, 2.5]) cylinder(h = 4.2, r1 = 1.6, r2 = 0.3);
}

module dedo_que_senala() color(ORO) tramo(p(D, "mano_d"), p(D, "dedo_d"), 0.9, 0.55);

// ---------- conjunto ----------
if (QUE != "der") translate([-35 - SEP / 2, 0, 0]) base_duo(lado = 1)  if (FIGURAS) maniqui(I, false);
if (QUE != "izq") translate([ 35 + SEP / 2, 0, 0]) base_duo(lado = -1) if (FIGURAS) { maniqui(D, true); dedo_que_senala(); }

// distancia entre las manos (con las bases encajadas), para comprobarla
mi = p(I, "mano_i") + [-35, 0, 27];
md = p(D, "dedo_d") + [ 35, 0, 27];
echo(str("DISTANCIA mano izquierda - dedo derecho (centros): ", norm(md - mi), " mm"));
