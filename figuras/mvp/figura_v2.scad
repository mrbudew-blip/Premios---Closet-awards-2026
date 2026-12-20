// =====================================================================
//  MVP DEL AÑO — figura v2  (paso 6: DETALLES)
//  Escala 1, unidades mm. Pies en z=0, centrada en XY. Mira hacia -Y.
//  Pose B: puño izquierdo en la cadera, brazo derecho levanta la copa.
//  (La derecha del muñeco es -X: a la izquierda de quien lo mira de frente)
//
//  Los colores SOLO sirven para la vista previa (y como guía de pintura):
//  el STL sale en un solo color.
// =====================================================================

// ---------- Interruptores ----------
CAPA = true;                    // capa corta de campeón a la espalda

// ---------- Colores de vista previa / guía de pintura ----------
PIEL   = "#f2c9a0";
PELO   = "#5a3a22";
OJOS   = "#1e1e1e";
TRAJE  = "#3b5fa8";
CAPA_C = "#b8322e";
ORO    = "#e0b030";
BLANCO = "#f2f2f2";

// ---------- Posición general ----------
FIG_Y = 1;                      // todo el muñeco desplazado hacia atrás (mm)

// ---------- Cabeza ----------
CABEZA      = [25, 22, 24];     // ancho, fondo, alto
CABEZA_C    = [0, 1, 39];       // centro
CABEZA_INCL = 6;                // barbilla arriba (grados)
RELIEVE_CARA = 0.6;             // relieve de ojos y cejas
PROF_BOCA    = 1.0;             // profundidad de la sonrisa grabada

// ---------- Torso (pecho ancho, cintura estrecha) ----------
PECHO   = [22, 14, 12];  PECHO_C = [0, -0.6, 22];
CINTURA = [15, 12, 10];  CINT_C  = [0,  0.4, 13];

// ---------- Piernas y botas ----------
PIERNA_D = 7.5;
CADERA   = [5.5, 0.5, 11];      // (x se refleja a cada lado)
TOBILLO  = [10, 0, 3.6];
PIE_GIRO = 12;                  // puntas hacia fuera (grados)
BOTA_Z   = 6.8;                 // altura de la caña de la bota

// ---------- Brazos ----------
BRAZO_D = 5.4;
HOMBRO  = [11, 0.8, 25];
CODO_I  = [19.5, 3, 18];        // brazo izquierdo (x+): puño en la cadera
PUNO_I  = [10.5, 1.2, 13.5];
CODO_D  = [-18.5, 1, 32];       // brazo derecho (x-): levanta la copa
MANO_DR = [-19, 0, 44];

// ---------- Copa ----------
COPA_INCL  = 8;                 // inclinada hacia fuera (grados)
CUENCO_R   = 7;                 // radio del borde del cuenco
ASA_GROSOR = 2.6;
ASA_R      = 3.2;

// =====================================================================
//  Utilidades
// =====================================================================
module bola(p, d) { translate(p) sphere(d = d); }
module capsula(a, b, d) { hull() { bola(a, d); bola(b, d); } }
module elipsoide(c, s) { translate(c) scale([s[0]/2, s[1]/2, s[2]/2]) sphere(r = 1); }
function mx(p) = [-p[0], p[1], p[2]];
function estrella(r1, r2, n = 5) =
    [for (i = [0 : 2*n - 1]) let(a = 90 + i * 180 / n, r = (i % 2 == 0) ? r1 : r2) [r * cos(a), r * sin(a)]];

// coloca los hijos en el punto t (0..1) del segmento a->b, con su eje Z a lo largo del segmento
module en_segmento(a, b, t) {
    v = b - a;
    translate(a + v * t) rotate([0, acos(v[2] / norm(v)), atan2(v[1], v[0])]) children();
}
// extruye una forma 2D (dibujada en coordenadas x,z del mundo) hacia -Y desde y = y0
module prisma_frontal(y0) { translate([0, y0, 0]) rotate([90, 0, 0]) linear_extrude(40) children(); }

// =====================================================================
//  Cabeza: cara, orejas, pelo con tupé
// =====================================================================
module ojos_2d(c)  { for (s = [-1, 1]) translate([s * 5, c[2] - 0.5]) scale([1, 1.45]) circle(d = 3.2); }
module cejas_2d(c) {   // el extremo interior más bajo: mirada decidida
    for (s = [-1, 1]) hull() {
        translate([s * 2.9, c[2] + 3.4]) circle(d = 1.3);
        translate([s * 7.0, c[2] + 4.1]) circle(d = 1.3);
    }
}
module boca_2d(c) {    // sonrisa abierta en forma de "D"
    zm = c[2] - 4.9;
    intersection() {
        translate([0, zm]) scale([1, 0.7]) circle(d = 8.6);
        translate([-6, zm - 6]) square([12, 6]);
    }
}
module zona_pelo(c) {  // por encima de un plano inclinado: alto en la frente, bajo en la nuca
    translate([0, c[1] - 11, c[2] + 6.2]) rotate([-31, 0, 0]) translate([-50, -50, 0]) cube(100);
}
module tupe(c) {
    p = [c + [0,  -2, 11.0], c + [0.5, -7, 12.6], c + [1.5, -10.6, 13.4], c + [3, -12.2, 11.4]];
    d = [7.5, 6, 4.4, 3.0];
    for (i = [0 : 2]) hull() { bola(p[i], d[i]); bola(p[i+1], d[i+1]); }
}

module cabeza() {
    c = CABEZA_C;
    rel = 2 * RELIEVE_CARA;
    translate(c) rotate([-CABEZA_INCL, 0, 0]) translate(-c) {
        color(PIEL) difference() {
            union() {
                elipsoide(c, CABEZA);
                for (s = [-1, 1]) elipsoide([s * 12.2, c[1] + 1, c[2] - 2.5], [2.6, 4.2, 5.2]);   // orejas
            }
            color(OJOS) difference() {   // sonrisa grabada (el color oscuro solo se ve en la vista previa)
                prisma_frontal(c[1]) boca_2d(c);
                elipsoide(c, CABEZA - 2 * [PROF_BOCA, PROF_BOCA, PROF_BOCA]);
            }
        }
        color(OJOS) intersection() { elipsoide(c, CABEZA + [rel, rel, rel]); prisma_frontal(c[1]) ojos_2d(c); }
        color(PELO) {
            intersection() { elipsoide(c, CABEZA + [rel, rel, rel]); prisma_frontal(c[1]) cejas_2d(c); }
            intersection() { elipsoide(c, CABEZA + [1.6, 1.6, 1.6]); zona_pelo(c); }
            tupe(c);
        }
    }
}

// =====================================================================
//  Torso: traje, cinturón con hebilla, cuello y capa
// =====================================================================
module torso_forma() { hull() { elipsoide(PECHO_C, PECHO); elipsoide(CINT_C, CINTURA); } }

module torso() {
    color(TRAJE) {
        torso_forma();
        for (s = [-1, 1]) bola([s * HOMBRO[0], HOMBRO[1], HOMBRO[2]], 7.5);   // hombros
    }
    color(ORO) {
        // cinturón
        intersection() {
            scale([1.09, 1.09, 1]) torso_forma();
            translate([-20, -20, CINT_C[2] - 1.6]) cube([40, 40, 3]);
        }
        // hebilla con estrella
        translate([0, -6.3, CINT_C[2] - 0.1]) {
            rotate([90, 0, 0]) linear_extrude(1.4, center = true) offset(r = 0.8) square([5.4, 2.8], center = true);
            translate([0, -0.7, 0]) rotate([90, 0, 0]) linear_extrude(0.5) polygon(estrella(1.8, 0.75));
        }
    }
}

module capa() {
    r_sup = 8.5; r_inf = 14; h = 26.5; e = 2; sy = 0.75; ay = 0.5;
    color(CAPA_C) {
        // cuello
        translate([0, 0.6, 26.2]) scale([1, 0.85, 1]) rotate_extrude() translate([7.4, 0]) circle(d = 2.2);
        if (CAPA) {
            // tela: cono elíptico hueco, solo la mitad trasera; llega hasta la base (más robusta)
            intersection() {
                translate([0, ay, 0]) scale([1, sy, 1]) difference() {
                    cylinder(h = h, r1 = r_inf, r2 = r_sup);
                    translate([0, 0, -0.01]) cylinder(h = h + 0.02, r1 = r_inf - e, r2 = r_sup - e);
                }
                translate([-30, 1.5, -1]) cube([60, 30, 40]);
            }
            // pliegues
            for (a = [55, 78, 102, 125]) hull() {
                translate([r_inf * cos(a), ay + sy * r_inf * sin(a), 0.6]) sphere(d = 2.6);
                translate([(r_sup + 0.3) * cos(a), ay + sy * (r_sup + 0.3) * sin(a), h - 3]) sphere(d = 0.9);
            }
        }
    }
    // broches dorados del cuello
    color(ORO) for (s = [-1, 1]) translate([s * 4.8, -5.2, 25.5]) rotate([90, 0, 0]) cylinder(h = 1.6, d = 3.4, center = true);
}

// =====================================================================
//  Piernas y botas
// =====================================================================
module pie_forma() {
    hull() {
        elipsoide([0,  2.5, 1.8], [6.5, 6, 5.4]);   // talón
        elipsoide([0, -3.8, 1.8], [8,   7, 5.4]);   // puntera ancha
    }
}
module pie(s) {
    translate([s * TOBILLO[0], TOBILLO[1], 0]) rotate([0, 0, s * PIE_GIRO]) intersection() {
        union() {
            pie_forma();
            // suela algo más ancha (1,2 mm de alto)
            intersection() { scale([1.1, 1.07, 1]) pie_forma(); translate([-10, -10, -1]) cube([20, 20, 2.2]); }
        }
        translate([-10, -10, 0]) cube([20, 20, 10]);   // suela plana en z=0
    }
}
module piernas() {
    for (s = [-1, 1]) {
        a = [s * CADERA[0], CADERA[1], CADERA[2]];
        b = [s * TOBILLO[0], TOBILLO[1], TOBILLO[2]];
        t = (BOTA_Z - a[2]) / (b[2] - a[2]);
        color(TRAJE) capsula(a, b, PIERNA_D);
        color(BLANCO) {
            capsula(a + (b - a) * t, b, PIERNA_D + 0.4);                                   // caña de la bota
            en_segmento(a, b, t) cylinder(h = 1.8, d = PIERNA_D + 1.8, center = true);   // borde de la bota
            pie(s);
        }
    }
}

// =====================================================================
//  Brazos: guantes con puño y pulgar
// =====================================================================
module puno(p, giro = 0) {   // puño = bola algo achatada + pulgar delante
    translate(p) rotate([0, 0, giro]) {
        scale([7.2, 6.6, 6.4] / 2) sphere(r = 1);
        capsula([1.8, -2.8, 1.6], [-0.6, -3.2, 1.8], 2.4);
    }
}
module brazos() {
    color(TRAJE) {
        capsula(HOMBRO, CODO_I, BRAZO_D);
        capsula(CODO_I, PUNO_I, BRAZO_D);
        capsula(mx(HOMBRO), CODO_D, BRAZO_D);
        capsula(CODO_D, MANO_DR, BRAZO_D);
    }
    color(BLANCO) {
        en_segmento(CODO_I, PUNO_I, 0.62) cylinder(h = 1.8, d = BRAZO_D + 1.8, center = true);
        en_segmento(CODO_D, MANO_DR, 0.62) cylinder(h = 1.8, d = BRAZO_D + 1.8, center = true);
        puno(PUNO_I, 0);
        puno(MANO_DR, 0);
    }
}

// =====================================================================
//  Copa con estrella, banda, labio y hueco superior
// =====================================================================
module asa() {
    rotate([90, 0, 0]) rotate([0, 0, -90])
        rotate_extrude(angle = 180) translate([ASA_R, 0]) circle(d = ASA_GROSOR);
    // los extremos se meten 2,2 mm en el cuenco para que el asa quede bien soldada
    for (z = [-ASA_R, ASA_R]) hull() { bola([0, 0, z], ASA_GROSOR); bola([-2.2, 0, z], ASA_GROSOR); }
}
module cuenco() {
    hull() {
        translate([0, 0, 10.2]) scale([1, 1, 0.8]) sphere(r = 6.2);
        translate([0, 0, 16.2]) cylinder(h = 0.6, r = CUENCO_R);
    }
}
module copa() {   // origen = base del pie de la copa
    difference() {
        union() {
            cylinder(h = 1.6, d1 = 10.4, d2 = 9.4);                         // pie
            translate([0, 0, 1.5]) cylinder(h = 1.0, d1 = 7.6, d2 = 6.8);   // escalón
            translate([0, 0, 2.4]) cylinder(h = 3.6, d = 4.6);              // tallo
            bola([0, 0, 4.2], 5.6);                                         // nudo
            translate([0, 0, 5.6]) cylinder(h = 1.6, d1 = 4.6, d2 = 6);     // transición
            cuenco();
            translate([0, 0, 16.2]) cylinder(h = 0.9, r = CUENCO_R + 0.4);   // labio
            translate([0, 0, 13.3]) cylinder(h = 0.7, r = 7.05);            // banda decorativa
            color("#ffd75e") intersection() {                               // estrella que sigue la curva
                scale([1.15, 1.15, 1]) cuenco();
                rotate([90, 0, 0]) linear_extrude(20) translate([0, 9.9]) polygon(estrella(2.7, 1.15));
            }
            for (s = [-1, 1]) translate([s * (CUENCO_R - 0.6), 0, 12.4]) mirror([s < 0 ? 1 : 0, 0, 0]) asa();
        }
        translate([0, 0, 15.7]) cylinder(h = 5, r = CUENCO_R - 1.3);         // hueco: se ve "copa" desde arriba
    }
}
module copa_en_mano() {
    // el puño agarra el tallo: el nudo (z=4.2 de la copa) queda en el centro de la mano
    color(ORO) translate(MANO_DR) rotate([0, -COPA_INCL, 0]) translate([0, 0, -4.2]) copa();
}

// =====================================================================
module figura() {
    translate([0, FIG_Y, 0]) {
        cabeza();
        torso();
        capa();
        piernas();
        brazos();
        copa_en_mano();
    }
}

// Vista de la figura sola (se ignora cuando otro archivo la usa con "use")
$fn = 40;
figura();
