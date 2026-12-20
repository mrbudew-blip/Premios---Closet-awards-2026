// =====================================================================
//  MVP DEL AÑO — figura v1  (paso 4: BLOQUEO DE VOLÚMENES, sin detalles)
//  Escala 1, unidades mm. Pies en z=0, centrada en XY. Mira hacia -Y.
//  Pose B: puño izquierdo en la cadera, brazo derecho levanta la copa.
//  (Derecha/izquierda del muñeco: su derecha es -X, a la izquierda de quien lo mira de frente)
// =====================================================================

// ---------- Posición general ----------
FIG_Y = 1;                      // todo el muñeco desplazado hacia atrás (mm)

// ---------- Cabeza ----------
CABEZA      = [25, 22, 24];     // ancho, fondo, alto
CABEZA_C    = [0, 1, 39];       // centro
CABEZA_INCL = 6;                // barbilla arriba (grados)
TUPE        = [0, -3.5, 50.5];  // tupé (posición) — se define en detalles
TUPE_D      = 7;

// ---------- Torso (pecho ancho, cintura estrecha) ----------
PECHO   = [22, 14, 12];  PECHO_C = [0, -0.6, 22];
CINTURA = [15, 12, 10];  CINT_C  = [0,  0.4, 13];

// ---------- Piernas y pies ----------
PIERNA_D = 7.5;                 // piernas cortas y gruesas (chibi)
CADERA   = [5.5, 0.5, 11];      // (x se refleja a cada lado)
TOBILLO  = [10, 0, 3.6];
PIE_GIRO = 12;                  // puntas hacia fuera (grados)

// ---------- Brazos ----------
BRAZO_D = 5.4;
MANO_D  = 6.8;
HOMBRO  = [11, 0.8, 25];
// brazo izquierdo (x+): puño en la cadera, codo hacia fuera
CODO_I  = [19.5, 3, 18];
PUNO_I  = [10.5, 1.2, 13.5];
// brazo derecho (x-): levanta la copa por encima del hombro
CODO_D  = [-18.5, 1, 32];
MANO_DR = [-19, 0, 44];

// ---------- Copa ----------
COPA_INCL  = 8;                 // inclinada hacia fuera (grados)
CUENCO_R   = 7;                 // radio del borde del cuenco
ASA_GROSOR = 2.6;
ASA_R      = 3.2;               // radio de la curva del asa

// ---------- Utilidades ----------
module bola(p, d) { translate(p) sphere(d = d); }
module capsula(a, b, d) { hull() { bola(a, d); bola(b, d); } }
module elipsoide(c, s) { translate(c) scale([s[0]/2, s[1]/2, s[2]/2]) sphere(r = 1); }
function mx(p) = [-p[0], p[1], p[2]];   // refleja en X

// ---------- Partes ----------
module cabeza() {
    translate(CABEZA_C) rotate([-CABEZA_INCL, 0, 0]) translate(-CABEZA_C) {
        elipsoide(CABEZA_C, CABEZA);
        bola(TUPE, TUPE_D);                                  // tupé (volumen provisional)
        // ojos provisionales, solo para ver hacia dónde mira
        for (s = [-1, 1]) elipsoide([s * 5, CABEZA_C[1] - 9.6, CABEZA_C[2]], [3, 1.8, 4.2]);
    }
}

module torso() {
    hull() { elipsoide(PECHO_C, PECHO); elipsoide(CINT_C, CINTURA); }
    for (s = [-1, 1]) bola([s * HOMBRO[0], HOMBRO[1], HOMBRO[2]], 7.5);   // hombros
}

module pie(s) {   // s = -1 derecho, +1 izquierdo
    translate([s * TOBILLO[0], TOBILLO[1], 0]) rotate([0, 0, s * PIE_GIRO])
        intersection() {
            hull() {
                elipsoide([0,  2.5, 1.8], [6.5, 6, 5.4]);   // talón
                elipsoide([0, -3.8, 1.8], [8,   7, 5.4]);   // puntera ancha
            }
            translate([-10, -10, 0]) cube([20, 20, 10]);      // suela plana en z=0
        }
}

module piernas() {
    for (s = [-1, 1]) {
        capsula([s * CADERA[0], CADERA[1], CADERA[2]], [s * TOBILLO[0], TOBILLO[1], TOBILLO[2]], PIERNA_D);
        pie(s);
    }
}

module brazos() {
    // izquierdo: puño en la cadera
    capsula(HOMBRO, CODO_I, BRAZO_D);
    capsula(CODO_I, PUNO_I, BRAZO_D);
    bola(PUNO_I, MANO_D);
    // derecho: levanta la copa
    capsula(mx(HOMBRO), CODO_D, BRAZO_D);
    capsula(CODO_D, MANO_DR, BRAZO_D);
    bola(MANO_DR, MANO_D);
}

module asa() {   // media rosca en el plano XZ, abierta hacia el cuenco
    rotate([90, 0, 0]) rotate([0, 0, -90])
        rotate_extrude(angle = 180) translate([ASA_R, 0]) circle(d = ASA_GROSOR);
}

module copa() {   // origen = base del pie de la copa
    cylinder(h = 1.6, d1 = 10, d2 = 9);                       // pie
    translate([0, 0, 1.5]) cylinder(h = 1.0, d = 7);          // escalón
    translate([0, 0, 2.4]) cylinder(h = 3.6, d = 4.6);        // tallo
    bola([0, 0, 4.2], 5.6);                                   // nudo del tallo
    hull() {                                                  // cuenco
        translate([0, 0, 10.2]) scale([1, 1, 0.8]) sphere(r = 6.2);
        translate([0, 0, 16.2]) cylinder(h = 0.6, r = CUENCO_R);
    }
    translate([0, 0, 16.2]) cylinder(h = 0.9, r = CUENCO_R + 0.4);   // labio del borde
    for (s = [-1, 1]) translate([s * (CUENCO_R - 0.6), 0, 12.4]) mirror([s < 0 ? 1 : 0, 0, 0]) asa();
}

module copa_en_mano() {
    // el puño agarra el tallo: el nudo del tallo (z=4.2 de la copa) queda en el centro de la mano
    translate(MANO_DR) rotate([0, -COPA_INCL, 0]) translate([0, 0, -4.2]) copa();
}

// =====================================================================
module figura() {
    translate([0, FIG_Y, 0]) {
        color("#5b7fb5") { cabeza(); torso(); piernas(); brazos(); }
        color("#e0b030") copa_en_mano();
    }
}

// Vista de la figura sola (se ignora cuando otro archivo la usa con "use")
$fn = 24;
figura();
