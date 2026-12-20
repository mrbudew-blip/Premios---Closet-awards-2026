// =====================================================================
//  PREMIO «CLOSET» (2026 EDITION) — figura v1
//  Armario ropero cerrado, alto y rectangular, de dos puertas. En la espalda lleva
//  la palabra «CLOSET» del logo (con la estrella dentro de la O) tallada hacia dentro,
//  como la placa, para poder pintarla.
//
//  Es un mueble de caras planas: se hace directamente en OpenSCAD (no con la "arcilla
//  digital" de Python), así las caras salen planas de verdad y el oro pulido no enseña
//  ondas. Escala 1, pies en z = 0, centrado en XY, mirando a -Y.
// =====================================================================
use <../../lib/base_premio.scad>     // palabra_closet_2d()

// ---------- Medidas (escala 1, mm) ----------
AR_W   = 28;     // cuerpo: ancho
AR_D   = 14;     // cuerpo: fondo
AR_H   = 52;     // alto total (zócalo + cuerpo + cornisa)
R      = 0.6;    // redondeo de las aristas verticales del cuerpo

ZOC_H  = 3.2;    // zócalo (pie corrido) del armario
ZOC_S  = 0.9;    // lo que sobresale el zócalo del cuerpo por cada lado
ZOC_RA = 0.5;    // redondeo del canto de arriba del zócalo

COR_H  = 4.2;    // cornisa (remate de arriba)
COR_S  = 1.4;    // lo que sobresale la cornisa; sube en chaflán de 45° (se imprime sin soportes)
COR_RA = 0.7;    // redondeo del canto de arriba de la cornisa

// Puertas: dos hojas en relieve sobre el frente, con una junta entre ellas
MARCO     = 1.4;   // marco del cuerpo alrededor de las puertas (a los lados)
MARCO_V   = 1.2;   // marco arriba y abajo de las puertas
PUERTA_REL = 0.6;  // lo que sobresalen las puertas del frente
PUERTA_R  = 0.3;   // redondeo de los cantos de las puertas
JUNTA     = 0.8;   // hueco entre las dos puertas (>= 0,6 para que no se quede resina dentro)

// Cuarterones (paneles rehundidos de cada puerta), con bordes en chaflán de 45°
PANEL_P   = 0.5;   // profundidad
LARG_EXT  = 1.8;   // larguero exterior (del borde de fuera de la puerta al panel)
LARG_INT  = 2.8;   // larguero interior (junto a la junta; ahí va el tirador)
TRAV      = 1.8;   // travesaño de arriba y de abajo
TRAV_MED  = 2.0;   // travesaño entre el panel de arriba y el de abajo
PANEL_BAJO = 11.6; // alto del panel de abajo (el de arriba ocupa el resto)

// Tiradores: barra vertical lisa en el larguero interior de cada puerta
TIR_L  = 6.0;    // largo
TIR_W  = 1.4;    // ancho
TIR_P  = 0.9;    // lo que sobresale de la puerta
TIR_Z  = 25.0;   // altura del centro

// «CLOSET» tallado en la espalda
PALABRA_ANCHO = 24;    // ancho de la palabra (en la placa mide 23)
PALABRA_PROF  = 0.8;   // profundidad del tallado (como la placa)
PALABRA_Z     = 28;    // altura del centro de la palabra

// ---------- Derivadas ----------
Z0   = AR_H - COR_H;                       // donde empieza la cornisa
YF   = -AR_D / 2;                          // cara frontal del cuerpo
YP   = YF - PUERTA_REL;                    // cara frontal de las puertas
PZ1  = ZOC_H + MARCO_V;                    // puertas: de PZ1 a PZ2
PZ2  = Z0 - MARCO_V;
PX   = AR_W / 2 - MARCO;                   // puertas: de JUNTA/2 a PX (cada lado)
FN_ESFERA = $preview ? 16 : 32;

// ---------- Piezas básicas ----------
module rr2(w, d, r) offset(r = r) square([max(w - 2 * r, 0.01), max(d - 2 * r, 0.01)], center = true);
module capa(w, d, r, z, h = 0.01) translate([0, 0, z]) linear_extrude(h) rr2(w, d, r);

// losa rectangular de esquinas redondeadas (radio r en planta) con el canto de arriba
// redondeado (radio ra)
module losa(w, d, r, z1, z2, ra = 0, n = 8) hull() {
    capa(w, d, r, z1, z2 - ra - z1);
    if (ra > 0) for (i = [0 : n]) let(a = 90 * i / n, e = ra * (1 - cos(a)))
        capa(w - 2 * e, d - 2 * e, max(r - e, 0.01), z2 - ra + ra * sin(a) - 0.01);
}

// caja con todas las aristas redondeadas (radio r), de la esquina p0 a la p1
module caja_r(p0, p1, r) hull()
    for (x = [p0.x + r, p1.x - r], y = [p0.y + r, p1.y - r], z = [p0.z + r, p1.z - r])
        translate([x, y, z]) sphere(r, $fn = FN_ESFERA);

// ---------- Partes del armario ----------
module zocalo_armario() losa(AR_W + 2 * ZOC_S, AR_D + 2 * ZOC_S, R + ZOC_S, 0, ZOC_H, ZOC_RA);

module cuerpo() capa(AR_W, AR_D, R, ZOC_H - 0.1, Z0 - ZOC_H + 0.2);

module cornisa() hull() {
    capa(AR_W, AR_D, R, Z0);                                                  // arranca con el cuerpo
    losa(AR_W + 2 * COR_S, AR_D + 2 * COR_S, R + COR_S, Z0 + COR_S, AR_H, COR_RA);   // chaflán de 45°
}

// una puerta (lado = -1 izquierda, +1 derecha, vistas de frente)
module puerta(lado) {
    x1 = JUNTA / 2;  x2 = PX;                      // del lado de la junta al de fuera
    pw = (x2 - x1) - LARG_EXT - LARG_INT;          // ancho de los paneles
    px = x1 + LARG_INT;                            // borde del panel junto a la junta
    zb = PZ1 + TRAV;                               // panel de abajo
    za = zb + PANEL_BAJO + TRAV_MED;               // panel de arriba
    ha = PZ2 - TRAV - za;
    mirror([lado < 0 ? 1 : 0, 0, 0]) {
        difference() {
            caja_r([x1, YP, PZ1], [x2, YF + 0.5, PZ2], PUERTA_R);
            for (p = [[zb, PANEL_BAJO], [za, ha]]) panel_hueco(px, pw, p[0], p[1]);
        }
        tirador(x1 + LARG_INT / 2);
    }
}

// panel rehundido con los bordes en chaflán de 45°
module panel_hueco(x, w, z, h) hull() {
    translate([x, YP - 0.5, z]) cube([w, 0.5, h]);
    translate([x + PANEL_P, YP, z + PANEL_P]) cube([w - 2 * PANEL_P, PANEL_P, h - 2 * PANEL_P]);
}

// tirador: barra lisa de sección ovalada, medio hundida en la puerta
module tirador(x) hull() for (dz = [-1, 1] * (TIR_L - TIR_W) / 2)
    translate([x, YP, TIR_Z + dz]) scale([TIR_W / 2, TIR_P, TIR_W / 2]) sphere(1, $fn = FN_ESFERA);

// «CLOSET» tallado en la espalda: se lee de frente a la espalda
module palabra_espalda()
    translate([0, AR_D / 2 - PALABRA_PROF, PALABRA_Z]) rotate([90, 0, 180])
        linear_extrude(PALABRA_PROF + 1) palabra_closet_2d(PALABRA_ANCHO);

// ---------- Figura ----------
ORO = "#d4af37";   // solo para la vista previa: la estatuilla es de un único color

module figura() color(ORO) difference() {
    union() {
        zocalo_armario();
        cuerpo();
        cornisa();
        puerta(-1);
        puerta(1);
    }
    palabra_espalda();
}

// Vista de la figura sola (se ignora cuando otro archivo la usa con "use")
figura();
