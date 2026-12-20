// =====================================================================
//  MVP DEL AÑO — figura v3: PROPORCIONES REALISTAS
//  Cuerpo de 8 cabezas (canon "heroico" de figura de acción), complexión atlética.
//  Escala 1, unidades mm. Pies en z=0, centrada en XY. Mira hacia -Y.
//  Pose B: puño izquierdo en la cadera, brazo derecho levanta la copa.
//  (La derecha del muñeco es -X: a la izquierda de quien lo mira de frente)
//
//  Todas las medidas del cuerpo van en "cabezas" (h): cambiando ALTURA
//  se reescala el cuerpo entero manteniendo las proporciones.
//  Los colores SOLO sirven para la vista previa (y como guía de pintura).
// =====================================================================

// ---------- Interruptores ----------
CAPA = true;

// ---------- Tamaño ----------
ALTURA = 64;                    // de los pies a la coronilla, escala 1 (MVP x1.4 ≈ 90 mm)
h = ALTURA / 8;                 // una "cabeza"
FIG_Y = 0.5;                    // todo el cuerpo desplazado hacia atrás (mm)
CABEZA_INCL = 6;                // barbilla arriba (grados)

// ---------- Articulaciones (en cabezas; x se refleja a cada lado) ----------
CADERA   = [0.45,  0.05, 4.1];
RODILLA  = [0.95, -0.05, 2.1];
TOBILLO  = [1.35,  0.05, 0.38];
PIE_GIRO = 15;                  // puntas hacia fuera (grados)
HOMBRO   = [0.95,  0.05, 6.6];
CODO_I   = [1.9,   0.35, 5.25]; // brazo izquierdo (x+): puño en la cadera
PUNO_I   = [0.95,  0.05, 4.4];
CODO_D   = [-1.5,  0.05, 8.0];  // brazo derecho (x-): levanta la copa
PUNO_D   = [-1.64, -0.08, 9.5];
CABEZA_C = [0, 0.05, 7.45];     // centro de la cabeza

// ---------- Copa ----------
COPA_K    = 0.85;               // escala de la copa (≈ 15 mm de alto a escala 1)
COPA_INCL = 8;
CUENCO_R  = 7;                  // (medidas de la copa antes de aplicar COPA_K)
ASA_GROSOR = 2.6;
ASA_R      = 3.2;

// ---------- Colores de vista previa / guía de pintura ----------
PIEL   = "#e8bb94";
PELO   = "#4a3020";
OSCURO = "#1e1e1e";
TRAJE  = "#3b5fa8";
CAPA_C = "#b8322e";
ORO    = "#e0b030";
BLANCO = "#f2f2f2";

// =====================================================================
//  Utilidades
// =====================================================================
function P(v) = v * h;                                  // cabezas -> mm
function sx(v, s) = [s * v[0], v[1], v[2]];             // refleja en X según el lado
function lerp(a, b, t) = a + (b - a) * t;
module bola(p, d) { translate(p) sphere(d = d); }
module capsula(a, b, d) { hull() { bola(a, d); bola(b, d); } }
module elipsoide(c, s) { translate(c) scale([s[0]/2, s[1]/2, s[2]/2]) sphere(r = 1); }
function estrella(r1, r2, n = 5) =
    [for (i = [0 : 2*n - 1]) let(a = 90 + i * 180 / n, r = (i % 2 == 0) ? r1 : r2) [r * cos(a), r * sin(a)]];
module en_segmento(a, b, t) {
    v = b - a;
    translate(a + v * t) rotate([0, acos(v[2] / norm(v)), atan2(v[1], v[0])]) children();
}

// =====================================================================
//  Cabeza realista: cráneo, mandíbula, nariz, cejas, orejas, sonrisa, pelo
// =====================================================================
module sonrisa_2d(c) {   // media luna: sonrisa segura, con las comisuras hacia arriba
    z0 = c[2] - 0.15 * h;
    difference() {
        translate([0, z0 - 0.05 * h]) circle(r = 0.12 * h);
        translate([0, z0]) circle(r = 0.12 * h);
    }
}
module ojos_2d(c) {      // ojos almendrados pequeños (grabados, para pintar)
    for (s = [-1, 1]) translate([s * 0.17 * h, c[2] - 0.01 * h]) rotate(s * 6) scale([1, 0.45]) circle(d = 0.15 * h);
}
module zona_pelo(c) {   // por encima de un plano inclinado: alto en la frente, bajo en la nuca
    translate(c + P([0, -0.45, 0.22])) rotate([-22.8, 0, 0]) translate([-50, -50, 0]) cube(100);
}
module tupe(c) {        // tupé peinado hacia arriba y atrás
    p = [c + P([0, -0.30, 0.42]), c + P([0, -0.44, 0.55]), c + P([0.05, -0.36, 0.68]), c + P([0.08, -0.15, 0.66])];
    d = [0.36, 0.30, 0.24, 0.20] * h;
    for (i = [0 : 2]) hull() { bola(p[i], d[i]); bola(p[i+1], d[i+1]); }
}
module cabeza() {
    c = P(CABEZA_C);
    craneo_c = c + P([0, 0.06, 0.08]);
    craneo_s = P([0.74, 0.95, 0.88]);
    translate(c) rotate([-CABEZA_INCL, 0, 0]) translate(-c) {
        color(PIEL) difference() {
            union() {
                elipsoide(craneo_c, craneo_s);
                hull() {                                                   // cara y mandíbula
                    elipsoide(c + P([0, -0.1, -0.05]), P([0.66, 0.76, 0.62]));
                    bola(c + P([0, -0.32, -0.42]), 0.26 * h);              // barbilla
                    for (s = [-1, 1]) bola(c + P([s * 0.22, 0.02, -0.30]), 0.22 * h);   // ángulo de la mandíbula
                }
                hull() { bola(c + P([0, -0.42, 0.0]), 0.08 * h); bola(c + P([0, -0.47, -0.14]), 0.11 * h); }   // nariz
                for (s = [-1, 1]) hull() {                                                                     // cejas
                    bola(c + P([s * 0.07, -0.40, 0.08]), 0.075 * h);
                    bola(c + P([s * 0.27, -0.31, 0.12]), 0.075 * h);
                }
                for (s = [-1, 1]) elipsoide(c + P([s * 0.37, 0.07, -0.05]), P([0.10, 0.22, 0.30]));            // orejas
            }
            color(OSCURO) {
                translate([0, c[1] - 0.36 * h, 0]) rotate([90, 0, 0]) linear_extrude(2 * h) sonrisa_2d(c);
                translate([0, c[1] - 0.33 * h, 0]) rotate([90, 0, 0]) linear_extrude(2 * h) ojos_2d(c);
            }
        }
        color(PELO) {
            intersection() { elipsoide(craneo_c, craneo_s + [1, 1, 1] * 0.14 * h); zona_pelo(c); }
            tupe(c);
        }
    }
}

// =====================================================================
//  Torso atlético: pecho, abdominales, espalda, cinturón
// =====================================================================
PECHO_C = [0, 0.02, 5.95];  PECHO_S = [1.85, 1.15, 1.55];
ESPAL_C = [0, 0.15, 6.45];  ESPAL_S = [1.5, 0.9, 0.7];
ABDO_C  = [0, -0.02, 5.0];  ABDO_S  = [1.3, 0.92, 1.2];
PELV_C  = [0, 0.05, 4.25];  PELV_S  = [1.5, 1.0, 0.95];

module torso_forma() {
    hull() { elipsoide(P(PECHO_C), P(PECHO_S)); elipsoide(P(ESPAL_C), P(ESPAL_S)); }
    hull() { elipsoide(P(PECHO_C), P(PECHO_S)); elipsoide(P(ABDO_C), P(ABDO_S)); }
    hull() { elipsoide(P(ABDO_C), P(ABDO_S)); elipsoide(P(PELV_C), P(PELV_S)); }
}
module torso() {
    color(TRAJE) {
        torso_forma();
        for (s = [-1, 1]) {
            elipsoide(P([s * 0.96,  0.05, 6.50]), P([0.55, 0.60, 0.70]));    // deltoides
            elipsoide(P([s * 0.36,  0.36, 4.05]), P([0.70, 0.55, 0.75]));    // glúteo
            capsula(P([s * 0.25, 0.15, 6.85]), P([s * 0.85, 0.10, 6.65]), 0.42 * h);                   // trapecio
        }
        // pectorales masculinos: anchos, planos y juntos
        hull() for (s = [-1, 1]) elipsoide(P([s * 0.38, -0.38, 6.12]), P([0.80, 0.32, 0.56]));
    }
    color(PIEL) capsula(P([0, 0.08, 6.6]), P([0, 0.02, 7.2]), 0.62 * h);    // cuello
    color(ORO) {
        intersection() {                                                     // cinturón
            scale([1.08, 1.08, 1]) hull() { elipsoide(P(ABDO_C), P(ABDO_S)); elipsoide(P(PELV_C), P(PELV_S)); }
            translate([-3 * h, -3 * h, 4.32 * h]) cube([6 * h, 6 * h, 0.24 * h]);
        }
        translate(P([0, -0.47, 4.44])) {                                     // hebilla con estrella
            rotate([90, 0, 0]) linear_extrude(0.12 * h, center = true) offset(r = 0.06 * h) square(P([0.42, 0.22]), center = true);
            translate([0, -0.06 * h, 0]) rotate([90, 0, 0]) linear_extrude(0.05 * h) polygon(estrella(0.13 * h, 0.055 * h));
        }
    }
}

// =====================================================================
//  Cuello de la capa, broches y capa
// =====================================================================
module capa() {
    color(CAPA_C) {
        translate(P([0, 0.1, 6.72])) scale([1, 0.9, 1]) rotate_extrude() translate([0.42 * h, 0]) circle(d = 0.16 * h);
        if (CAPA) {
            r_sup = 1.0 * h; r_inf = 1.75 * h; alto = 6.55 * h; e = 0.32 * h; sy = 0.6; ay = 0.15 * h;
            intersection() {
                translate([0, ay, 0]) scale([1, sy, 1]) difference() {
                    cylinder(h = alto, r1 = r_inf, r2 = r_sup);
                    translate([0, 0, -0.01]) cylinder(h = alto + 0.02, r1 = r_inf - e, r2 = r_sup - e);
                }
                translate([-5 * h, 0.2 * h, -1]) cube([10 * h, 5 * h, alto + 2]);
            }
            for (a = [50, 75, 105, 130]) hull() {                           // pliegues
                translate([(r_inf - 0.1 * h) * cos(a), ay + sy * (r_inf - 0.1 * h) * sin(a), 0.1 * h]) sphere(d = 0.3 * h);
                translate([r_sup * cos(a), ay + sy * r_sup * sin(a), alto - 0.4 * h]) sphere(d = 0.1 * h);
            }
        }
    }
    color(ORO) for (s = [-1, 1]) translate(P([s * 0.25, -0.24, 6.72])) rotate([90, 0, 0]) cylinder(h = 0.08 * h, d = 0.2 * h, center = true);
}

// =====================================================================
//  Piernas con botas
// =====================================================================
module pie_forma() {
    hull() {
        elipsoide(P([0,  0.12, 0.20]), P([0.38, 0.44, 0.44]));   // talón
        elipsoide(P([0, -0.68, 0.15]), P([0.46, 0.52, 0.32]));   // puntera
    }
}
module pie(s, t) {
    translate([t[0], t[1], 0]) rotate([0, 0, s * PIE_GIRO]) intersection() {
        union() {
            hull() { pie_forma(); bola([0, 0, t[2]], 0.34 * h); }
            intersection() {                                       // suela algo más ancha
                scale([1.08, 1.05, 1]) pie_forma();
                translate([-5 * h, -5 * h, -1]) cube([10 * h, 10 * h, 1 + 0.09 * h]);
            }
        }
        translate([-5 * h, -5 * h, 0]) cube(10 * h);              // suela plana en z=0
    }
}
module pierna(s) {
    c = P(sx(CADERA, s)); r = P(sx(RODILLA, s)); t = P(sx(TOBILLO, s));
    color(TRAJE) {
        hull() {                                                   // muslo
            bola(c, 0.90 * h);
            elipsoide(lerp(c, r, 0.35) + P([0, -0.06, 0]), P([0.88, 0.92, 1.10]));
            bola(r, 0.52 * h);
        }
        hull() {                                                   // rodilla y gemelo
            bola(r, 0.50 * h);
            elipsoide(lerp(r, t, 0.3) + P([0, 0.1, 0]), P([0.62, 0.68, 0.95]));
            bola(lerp(r, t, 0.5), 0.40 * h);
        }
    }
    color(BLANCO) {                                                // bota
        hull() { bola(lerp(r, t, 0.5), 0.44 * h); bola(t, 0.34 * h); }
        en_segmento(r, t, 0.5) cylinder(h = 0.16 * h, d = 0.58 * h, center = true);
        pie(s, t);
    }
}

// =====================================================================
//  Brazos con guantes
// =====================================================================
module brazo(hom, codo, puno) {
    muneca = lerp(codo, puno, 0.78);
    color(TRAJE) {
        hull() { bola(hom, 0.56 * h); bola(lerp(hom, codo, 0.45), 0.52 * h); bola(codo, 0.38 * h); }       // brazo (bíceps)
        hull() { bola(codo, 0.40 * h); bola(lerp(codo, muneca, 0.3), 0.46 * h); bola(muneca, 0.28 * h); }  // antebrazo
    }
    color(BLANCO) {
        en_segmento(codo, muneca, 0.92) cylinder(h = 0.16 * h, d = 0.44 * h, center = true);   // puño del guante
        hull() { bola(muneca, 0.30 * h); bola(puno, 0.36 * h); }
        translate(puno) scale(P([0.50, 0.46, 0.52]) / 2) sphere(r = 1);                         // puño cerrado
    }
}

// =====================================================================
//  Copa (misma que la v2, con el tallo más fino para una mano realista)
// =====================================================================
module asa() {
    rotate([90, 0, 0]) rotate([0, 0, -90])
        rotate_extrude(angle = 180) translate([ASA_R, 0]) circle(d = ASA_GROSOR);
    for (z = [-ASA_R, ASA_R]) hull() { bola([0, 0, z], ASA_GROSOR); bola([-2.2, 0, z], ASA_GROSOR); }
}
module cuenco() {
    hull() {
        translate([0, 0, 10.2]) scale([1, 1, 0.8]) sphere(r = 6.2);
        translate([0, 0, 16.2]) cylinder(h = 0.6, r = CUENCO_R);
    }
}
module copa() {   // origen = base del pie de la copa
    scale(COPA_K) difference() {
        union() {
            cylinder(h = 1.6, d1 = 10.4, d2 = 9.4);                         // pie
            translate([0, 0, 1.5]) cylinder(h = 1.0, d1 = 7.6, d2 = 6.8);   // escalón
            translate([0, 0, 2.4]) cylinder(h = 3.6, d = 2.9);              // tallo
            bola([0, 0, 4.2], 3.6);                                         // nudo
            translate([0, 0, 5.6]) cylinder(h = 1.6, d1 = 2.9, d2 = 5.5);   // transición
            cuenco();
            translate([0, 0, 16.2]) cylinder(h = 0.9, r = CUENCO_R + 0.4);  // labio
            translate([0, 0, 13.3]) cylinder(h = 0.7, r = 7.05);            // banda decorativa
            color("#ffd75e") intersection() {                               // estrella que sigue la curva
                scale([1.15, 1.15, 1]) cuenco();
                rotate([90, 0, 0]) linear_extrude(20) translate([0, 9.9]) polygon(estrella(2.7, 1.15));
            }
            for (s = [-1, 1]) translate([s * (CUENCO_R - 0.6), 0, 12.4]) mirror([s < 0 ? 1 : 0, 0, 0]) asa();
        }
        translate([0, 0, 15.7]) cylinder(h = 5, r = CUENCO_R - 1.3);         // hueco superior
    }
}
module copa_en_mano() {
    // el puño agarra el tallo por el nudo
    color(ORO) translate(P(PUNO_D)) rotate([0, -COPA_INCL, 0]) translate([0, 0, -4.2 * COPA_K]) copa();
}

// =====================================================================
module figura() {
    translate([0, FIG_Y, 0]) {
        cabeza();
        torso();
        capa();
        for (s = [-1, 1]) pierna(s);
        brazo(P(HOMBRO), P(CODO_I), P(PUNO_I));
        brazo(P(sx(HOMBRO, -1)), P(CODO_D), P(PUNO_D));
        copa_en_mano();
    }
}

// Vista de la figura sola (se ignora cuando otro archivo la usa con "use")
$fn = 40;
figura();
