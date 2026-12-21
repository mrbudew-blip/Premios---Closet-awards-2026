// =====================================================================
//  BASE DE PREMIO — componente reutilizable        (unidades: mm)
//  Uso desde cualquier figura:
//
//      use <../../lib/base_premio.scad>
//      base_premio(titulo="Mejor Persona", fecha="28/12/2026", escala=1) {
//          figura();          // pies en z=0, centrada en XY, dentro de zona_libre()
//      }
//
//  - titulo: texto (si no cabe en una línea con letra grande, se parte solo en dos)
//            o lista de 2 textos para elegir el corte: ["Siempre", "dormido"]
//  - fecha:  los espacios se quitan ("28 / 12 / 2026" sale como 28/12/2026).
//            fecha = "" deja solo el título, centrado (premio «Closet»: "2026 EDITION").
//  - escala: se aplica a TODO (base + texto + figura). Las figuras se diseñan a escala 1.
//  - La figura se hunde EMBED mm en la base para que salga UN solo sólido.
//  - El frente de la base (placa) mira hacia -Y (vista "frontal" de OpenSCAD).
//
//  Placa (formato «The Closet Awards», v2): a la izquierda el logo THE / CLOSET / AWARDS
//  (con una estrella de cuatro puntas dentro de la O), una raya vertical y, a la derecha,
//  el título del premio y la fecha. TODO va grabado hacia dentro (hendiduras para pintar).
//  Fuentes de Windows: Palatino Linotype (logo) y Bahnschrift (título y fecha).
// =====================================================================

// ---------- Medidas de la base (escala 1) ----------
PL_W   = 70;     // zócalo: ancho
PL_D   = 40;     // zócalo: fondo
PL_H   = 7;      // zócalo: alto
BLK_BW = 64;     // bloque superior: ancho en la base
BLK_BD = 34;     // bloque superior: fondo en la base
BLK_H  = 20;     // bloque superior: alto
LEAN   = 8;      // inclinación de las caras del bloque (grados respecto a la vertical)

// ---------- Placa ----------
PLACA_MARGEN  = 1.5;   // margen de la placa respecto al borde de la cara
PLACA_RELIEVE = 0.5;   // lo que sobresale la placa de la cara
TEXTO_PROF    = 0.8;   // profundidad del grabado, medida desde la superficie de la placa
                       // (más que el relieve: el fondo de las letras entra 0,3 mm en el bloque)
MARGEN_INT    = 1.6;   // del borde de la placa al grabado más cercano
// Medidas pensadas para que, a escala 1, casi todos los trazos grabados midan >= 0,4 mm, el oro
// entre dos letras también y los huecos de dentro de las letras (o, e, 8...) no se cierren.
// Se comprueban con herramientas/medir_grabado.py (ver CLAUDE.md).

// ---------- Logo «THE CLOSET AWARDS» ----------
LOGO_FUENTE    = "Palatino Linotype:style=Bold";   // CLOSET
LOGO_GROSOR    = 0.08;   // engorda CLOSET (sus trazos finos pasan de ~0,25 a >= 0,35 mm)
LOGO_ESP_C     = 1.05;   // separación entre letras de CLOSET (al engordarlas casi se tocaban)
LOGO_ANCHO     = 23;     // ancho del logo (CLOSET y las rayas de THE y AWARDS)
// THE y AWARDS: a 2 mm de alto ninguna letra con remates (serif) deja trazos de 0,4 mm;
// van en palo seco, como una letra grabada pequeña
LOGO_FUENTE_P  = "Bahnschrift:style=SemiBold";   // en Bold el hueco de la A se cierra
LOGO_GROSOR_P  = 0.02;
LOGO_PEQ       = 2.4;    // altura de las mayúsculas de THE y AWARDS
LOGO_ESPACIADO = 1.3;    // separación entre letras de THE y AWARDS
LOGO_HUECO     = 1.0;    // hueco vertical entre THE, CLOSET y AWARDS
RAYA           = 0.45;   // grosor de las rayas horizontales del logo
RAYA_HUECO     = 0.8;    // hueco entre las rayas y las letras de THE / AWARDS
O_TRAZO        = 0.135;  // grosor del aro de la O (proporción de la altura de CLOSET)
LOGO_O_HUECO   = 0.10;   // hueco a cada lado de la O (proporción del tamaño de letra)
ESTRELLA       = 0.74;   // radio de la estrella / radio interior del aro
ESTRELLA_FORMA = 2.7;    // 3 = puntas muy finas (astroide); menos = estrella más gruesa

// ---------- Separador, título y fecha ----------
SEPARADOR     = 0.5;     // grosor de la raya vertical
SEP_HUECO     = 1.8;     // espacio a cada lado de la raya vertical
TITULO_FUENTE = "Bahnschrift:style=SemiBold Condensed";   // la Bold cierra la o, la e y la a
TITULO_GROSOR = 0.0; 
TITULO_ESP    = 1.08;
FECHA_FUENTE  = "Bahnschrift:style=Condensed";            // más gruesa, el 0, el 6 y el 8 se cierran
FECHA_GROSOR  = 0.04;
FECHA_ESP     = 1.2;
TITULO_ALTO   = 5.0;     // altura máxima de las mayúsculas del título (1 línea)
TITULO_ALTO_2 = 3.9;     // altura máxima con 2 líneas
TITULO_MIN_1  = 3.5;     // si en 1 línea quedaría más pequeño, se parte en 2 líneas
FECHA_REL     = 0.8;     // altura de la fecha / altura del título
FECHA_MIN     = 3.0;
FECHA_MAX     = 3.4;
FECHA_HUECO   = 1.4;     // de la línea base del título a lo alto de la fecha (como mínimo)
LINEA_HUECO   = 0.75;    // hueco libre bajo las letras que bajan de la línea (g, p, y, @)

EMBED = 0.2;             // cuánto se hunde la figura en la base
FN_LETRA = 16;           // tramos por curva de cada letra (con menos, los bordes salen a picos)

// ---------- Derivadas ----------
ALTURA_TOTAL = PL_H + BLK_H;
BLK_TW = BLK_BW - 2 * BLK_H * tan(LEAN);
BLK_TD = BLK_BD - 2 * BLK_H * tan(LEAN);
CARA_L = BLK_H / cos(LEAN);        // longitud de la cara frontal siguiendo la pendiente

// Funciones públicas (se pueden usar desde las figuras con "use")
function zona_libre()   = [50, 22];     // [ancho, fondo] donde debe caber la figura (escala 1)
function base_altura()  = ALTURA_TOTAL; // z de la cara superior (escala 1)

// ---------- Utilidades ----------
function lerp(a, b, t) = a + (b - a) * t;
module caja_c(w, d, h = 0.01) { translate([-w/2, -d/2, 0]) cube([w, d, h]); }

// ---------- Zócalo con biseles ----------
module zocalo() {
    b1 = 0.6;   // bisel inferior
    b2 = 1.5;   // bisel superior
    hull() {
        caja_c(PL_W - 2*b1, PL_D - 2*b1);
        translate([0, 0, b1])        caja_c(PL_W, PL_D);
        translate([0, 0, PL_H - b2]) caja_c(PL_W, PL_D);
        translate([0, 0, PL_H - 0.01]) caja_c(PL_W - 2*b2, PL_D - 2*b2);
    }
}

// ---------- Bloque troncopiramidal ----------
module bloque() {
    ch = 0.8;                         // bisel del borde superior
    t  = (BLK_H - ch) / BLK_H;
    w1 = lerp(BLK_BW, BLK_TW, t);
    d1 = lerp(BLK_BD, BLK_TD, t);
    translate([0, 0, PL_H - 0.01]) hull() {
        caja_c(BLK_BW, BLK_BD);
        translate([0, 0, BLK_H - ch])     caja_c(w1, d1);
        translate([0, 0, BLK_H - 0.01])   caja_c(BLK_TW - 2*ch, BLK_TD - 2*ch);
    }
}

// ---------- Sistema de coordenadas de la cara frontal ----------
// x = ancho, z = hacia arriba siguiendo la pendiente, -y = hacia fuera de la cara.
module sobre_cara_frontal() {
    translate([0, -BLK_BD/2, PL_H]) rotate([-LEAN, 0, 0]) children();
}

// semi-ancho de la cara a la altura z (medida en la pendiente)
function semiancho(z) = lerp(BLK_BW/2, BLK_TW/2, z / CARA_L);

// ---------- Placa (contorno) ----------
module placa_2d() {
    m = PLACA_MARGEN;
    polygon([
        [-(semiancho(m)        - m), m],
        [ (semiancho(m)        - m), m],
        [ (semiancho(CARA_L-m) - m), CARA_L - m],
        [-(semiancho(CARA_L-m) - m), CARA_L - m]
    ]);
}

// =====================================================================
//  CONTENIDO GRABADO DE LA PLACA (2D, coordenadas de la cara: x, z)
// =====================================================================
function _tm(t, s, f, esp = 1) = textmetrics(t, size = s, font = f, spacing = esp);
function _ancho(t, s, f, esp = 1) = _tm(t, s, f, esp).size.x;
function _ancho_t(t) = _ancho(t, 1, TITULO_FUENTE, TITULO_ESP);
function _trozo(t, a, b) = (b <= a) ? "" : chr([for (i = [a : b - 1]) ord(t[i])]);
function _sin_espacios(t) = chr([for (c = t) if (c != " ") ord(c)]);
// Bahnschrift y Palatino: la mayúscula mide 0,986 y 0,962 veces el tamaño de letra
CAP_SANS = 0.986;
CAP_SERIF = 0.962;

// Geometría común (escala 1)
Z_CENTRO  = CARA_L / 2;                                         // centro vertical del contenido
LOGO_ALTO = 2 * LOGO_PEQ + 2 * LOGO_HUECO;                      // sin CLOSET (se suma abajo)
function _hw(z) = semiancho(z) - PLACA_MARGEN - MARGEN_INT;     // semiancho útil a la altura z

// --- Estrella de cuatro puntas (curva tipo astroide; puntas en los ejes) ---
module estrella_2d(r, p = ESTRELLA_FORMA, n = 96) {
    polygon([for (i = [0 : n - 1]) let(t = 360 * i / n, c = cos(t), s = sin(t))
        [r * sign(c) * pow(abs(c), p), r * sign(s) * pow(abs(s), p)]]);
}

// --- Palabra «CLOSET» del logo (la O es un aro con la estrella dentro) ---
// Centrada en x = 0, con las mayúsculas centradas en z = 0, y del ancho que se pida.
// Pública: la usa también la figura del premio «Closet» (tallada en la espalda del armario).
function logo_cap_closet(ancho = LOGO_ANCHO) =
    let(u = 1,
        cl = _tm("CL", u, LOGO_FUENTE, LOGO_ESP_C), se = _tm("SET", u, LOGO_FUENTE, LOGO_ESP_C),
        d_o = 1.06 * CAP_SERIF * u, lado = LOGO_O_HUECO * u,
        a1 = cl.advance.x - cl.position.x + lado + d_o + lado + se.size.x)
    ancho / a1 * CAP_SERIF;              // altura de las mayúsculas de CLOSET que llena ese ancho

module palabra_closet_2d(ancho = LOGO_ANCHO) {
    cap_c = logo_cap_closet(ancho);
    u     = cap_c / CAP_SERIF;           // tamaño de letra de CLOSET
    cl = _tm("CL", u, LOGO_FUENTE, LOGO_ESP_C);
    se = _tm("SET", u, LOGO_FUENTE, LOGO_ESP_C);
    d_o  = 1.06 * cap_c;                 // la O es un aro algo más alto que las mayúsculas
    lado = LOGO_O_HUECO * u;
    a_tot = cl.advance.x - cl.position.x + lado + d_o + lado + se.size.x;
    x0 = -a_tot / 2 - cl.position.x;     // origen del texto "CL"
    z_closet = -cap_c / 2;               // línea base de CLOSET
    // CLOSET
    offset(r = LOGO_GROSOR, $fn = 12) {
        translate([x0, z_closet]) text("CL", $fn = FN_LETRA, size = u, font = LOGO_FUENTE, spacing = LOGO_ESP_C);
        translate([x0 + cl.advance.x + 2 * lado + d_o - se.position.x, z_closet])
            text("SET", $fn = FN_LETRA, size = u, font = LOGO_FUENTE, spacing = LOGO_ESP_C);
    }
    xo = x0 + cl.advance.x + lado + d_o / 2;
    translate([xo, 0]) {
        trazo = O_TRAZO * cap_c;
        difference() { circle(d = d_o, $fn = 96); circle(d = d_o - 2 * trazo, $fn = 96); }
        estrella_2d(ESTRELLA * (d_o / 2 - trazo));
    }
}

// --- Logo completo centrado en x = 0, con el centro vertical en z = 0 ---
module logo_2d() {
    cap_c = logo_cap_closet();
    palabra_closet_2d(LOGO_ANCHO);
    // THE (arriba) y AWARDS (abajo), con rayas a los lados
    for (fila = [["THE", cap_c / 2 + LOGO_HUECO], ["AWARDS", -cap_c / 2 - LOGO_HUECO - LOGO_PEQ]]) {
        s  = LOGO_PEQ / CAP_SANS;
        m  = _tm(fila[0], s, LOGO_FUENTE_P, LOGO_ESPACIADO);
        // la última letra lleva detrás el hueco del espaciado: se centra solo lo visible
        x1 = -m.size.x / 2 - m.position.x;
        offset(r = LOGO_GROSOR_P, $fn = 12) translate([x1, fila[1]])
            text(fila[0], $fn = FN_LETRA, size = s, font = LOGO_FUENTE_P, spacing = LOGO_ESPACIADO);
        zr = fila[1] + LOGO_PEQ / 2 - RAYA / 2;
        borde = m.size.x / 2 + RAYA_HUECO;
        translate([-LOGO_ANCHO / 2, zr]) square([LOGO_ANCHO / 2 - borde, RAYA]);
        translate([borde, zr])          square([LOGO_ANCHO / 2 - borde, RAYA]);
    }
}

// --- Título: una línea, o dos si en una quedaría pequeño ---
function _lineas(t) = is_list(t) ? t : [t];
function _espacios(t) = [for (i = [0 : len(t) - 1]) if (t[i] == " ") i];
function _cortes(t) = [for (i = _espacios(t)) [_trozo(t, 0, i), _trozo(t, i + 1, len(t))]];
function _mejor_corte(t) =
    let(c = _cortes(t),
        w = [for (p = c) max(_ancho_t(p[0]), _ancho_t(p[1]))],
        i = search(min(w), w)[0])
    c[i];
// [líneas, altura de las mayúsculas] que se usan para este título en un hueco de ancho w
function titulo_disposicion(titulo, w) =
    is_list(titulo) && len(titulo) >= 2
      ? let(l = [titulo[0], titulo[1]],
            a = min(TITULO_ALTO_2, w / max([for (x = l) _ancho_t(x)]) * CAP_SANS))
        [l, a]
      : let(t = is_list(titulo) ? titulo[0] : titulo,
            a1 = min(TITULO_ALTO, w / _ancho_t(t) * CAP_SANS))
        (a1 >= TITULO_MIN_1 || len(_espacios(t)) == 0)
          ? [[t], a1]
          : let(l = _mejor_corte(t),
                a2 = min(TITULO_ALTO_2, w / max([for (x = l) _ancho_t(x)]) * CAP_SANS))
            (a2 > a1) ? [l, a2] : [[t], a1];

// --- Todo el contenido grabado (sin engordar) ---
module grabado_crudo_2d(titulo, fecha) {
    cap_c  = logo_cap_closet();
    alto_l = LOGO_ALTO + cap_c;
    hw     = _hw(Z_CENTRO + alto_l / 2);                 // donde la placa es más estrecha
    x_logo = -hw + LOGO_ANCHO / 2;
    x_sep  = -hw + LOGO_ANCHO + SEP_HUECO + SEPARADOR / 2;
    x_t0   = x_sep + SEPARADOR / 2 + SEP_HUECO;          // inicio del hueco del título
    w_t    = hw - x_t0;
    x_t    = (x_t0 + hw) / 2;
    // logo
    translate([x_logo, Z_CENTRO]) logo_2d();
    // raya vertical, tan alta como el logo
    translate([x_sep - SEPARADOR / 2, Z_CENTRO - alto_l / 2]) square([SEPARADOR, alto_l]);
    // título y fecha, centrados en su hueco
    disp   = titulo_disposicion(titulo, w_t);
    lineas = disp[0];
    cap_t  = disp[1];
    s_t    = cap_t / CAP_SANS;
    n      = len(lineas);
    ms     = [for (l = lineas) _tm(l, s_t, TITULO_FUENTE, TITULO_ESP)];
    baja   = [for (m = ms) max(0, -m.position.y)];               // lo que baja de la línea (g, p, @)
    sube   = [for (m = ms) m.position.y + m.size.y];             // lo que sube (l, d, tildes)
    // de línea base a línea base: que lo que baja de una no toque lo que sube de la siguiente
    pasos  = [for (i = [0 : n - 2]) max(1.25 * cap_t, baja[i] + sube[i + 1] + LINEA_HUECO)];
    f      = _sin_espacios(fecha);
    cap_f  = min(FECHA_MAX, max(FECHA_MIN, FECHA_REL * cap_t));
    s_f    = min(cap_f / CAP_SANS, w_t / _ancho(f, 1, FECHA_FUENTE, FECHA_ESP));
    hay_f  = len(f) > 0;
    m_f    = _tm(f, s_f, FECHA_FUENTE, FECHA_ESP);
    sobra_f = max(0, m_f.position.y + m_f.size.y - cap_f);      // la barra / sube más que los números
    hueco_f = max(FECHA_HUECO, baja[n - 1] + LINEA_HUECO + sobra_f);   // de la última línea a la fecha
    alto_b = cap_t + (n > 1 ? pasos[0] : 0) + (hay_f ? hueco_f + cap_f : 0);
    z_top  = Z_CENTRO + alto_b / 2;                              // lo alto de la primera línea
    // si no cabe en la placa (título de 2 líneas muy alto), se encoge todo el bloque
    disp_z = CARA_L - 2 * (PLACA_MARGEN + MARGEN_INT);
    k      = min(1, disp_z / alto_b);
    if (cap_t * k < 3.4) echo(str("AVISO: letras del título de solo ", cap_t * k, " mm. Acorta el título."));
    translate([x_t, Z_CENTRO]) scale(k) translate([-x_t, -Z_CENTRO]) {
        // (con spacing, OpenSCAD deja detrás de la última letra un hueco: se centra lo visible)
        offset(r = TITULO_GROSOR, $fn = 12) for (i = [0 : n - 1])
            translate([x_t - ms[i].size.x / 2 - ms[i].position.x, z_top - cap_t - (i > 0 ? pasos[0] : 0)])
                text(lineas[i], $fn = FN_LETRA, size = s_t, font = TITULO_FUENTE, spacing = TITULO_ESP);
        if (hay_f)
            offset(r = FECHA_GROSOR, $fn = 12) translate([x_t - m_f.size.x / 2 - m_f.position.x, z_top - alto_b])
                text(f, $fn = FN_LETRA, size = s_f, font = FECHA_FUENTE, spacing = FECHA_ESP);
    }
}

module grabado_2d(titulo, fecha) { grabado_crudo_2d(titulo, fecha); }

// Hendiduras en 3D (en coordenadas de la cara): desde el fondo del grabado hasta fuera de la placa
module grabado_3d(titulo, fecha) {
    translate([0, -PLACA_RELIEVE + TEXTO_PROF, 0])
        rotate([90, 0, 0]) linear_extrude(TEXTO_PROF + 1) grabado_2d(titulo, fecha);
}

// Placa en relieve (hundida EMBED en la cara para fusionarse), todavía sin grabar
module placa_lisa() {
    rotate([90, 0, 0]) translate([0, 0, -EMBED]) linear_extrude(PLACA_RELIEVE + EMBED) placa_2d();
}

module cuerpo_negro(titulo, fecha) {
    difference() {
        union() { zocalo(); bloque(); }
        sobre_cara_frontal() grabado_3d(titulo, fecha);
    }
}

module placa(titulo, fecha) {
    sobre_cara_frontal() difference() { placa_lisa(); grabado_3d(titulo, fecha); }
}

// =====================================================================
//  MÓDULO PRINCIPAL
// =====================================================================
module base_premio(titulo = "", fecha = "28/12/2026", escala = 1, colores = true) {
    scale(escala) {
        color(colores ? "#202020" : undef) cuerpo_negro(titulo, fecha);
        color(colores ? "#d4a017" : undef) placa(titulo, fecha);
        // la figura se coloca en el centro de la cara superior, hundida EMBED mm
        translate([0, 0, ALTURA_TOTAL - EMBED]) children();
    }
}

// =====================================================================
//  VARIANTE «DÚO DEL AÑO»: dos premios que encajan como piezas de puzle
//
//      base_duo(titulo="Dúo del año", lado=+1) { figura_izquierda(); }   // lleva el saliente
//      base_duo(titulo="Dúo del año", lado=-1) { figura_derecha(); }     // lleva el hueco
//
//  Misma base, colores y placa que el resto. Solo cambia el lado por el que se unen: ahí la base
//  no se estrecha ni tiene biseles (cara vertical y plana en x = lado * PL_W/2), para que las dos
//  queden pegadas sin hueco, y lleva el encaje de puzle de arriba abajo (se ve desde arriba).
//  Para montarlas, el premio de la derecha se baja desde arriba sobre el saliente del izquierdo.
// =====================================================================
DUO_X       = PL_W / 2;  // plano de unión, medido desde el centro de cada premio
DUO_CUELLO  = 6;         // ancho del cuello del saliente
DUO_BOLA    = 10.5;      // diámetro de la cabeza redonda del saliente
DUO_SALE    = 11;        // cuánto sobresale el saliente del plano de unión
DUO_HOLGURA = 0.2;       // holgura por lado entre el saliente y el hueco (resina)
DUO_Y       = 0;         // posición del encaje de delante (-) a atrás (+)
DUO_REDONDEO = 0.8;      // redondeo de las esquinas del contorno del encaje

// losa fina de ancho w y fondo d, centrada, que en el lado de unión llega siempre a DUO_X
module caja_duo(w, d, lado, h = 0.01) {
    x0 = lado > 0 ? -w / 2 : -DUO_X;
    x1 = lado > 0 ?  DUO_X :  w / 2;
    translate([x0, -d / 2, 0]) cube([x1 - x0, d, h]);
}

module zocalo_duo(lado) {
    b1 = 0.6;  b2 = 1.5;   // los mismos biseles que zocalo(), salvo en el lado de unión
    hull() {
        caja_duo(PL_W - 2*b1, PL_D - 2*b1, lado);
        translate([0, 0, b1])          caja_duo(PL_W, PL_D, lado);
        translate([0, 0, PL_H - b2])   caja_duo(PL_W, PL_D, lado);
        translate([0, 0, PL_H - 0.01]) caja_duo(PL_W - 2*b2, PL_D - 2*b2, lado);
    }
}

module bloque_duo(lado) {
    ch = 0.8;
    t  = (BLK_H - ch) / BLK_H;
    w1 = lerp(BLK_BW, BLK_TW, t);
    d1 = lerp(BLK_BD, BLK_TD, t);
    translate([0, 0, PL_H - 0.01]) hull() {
        caja_duo(BLK_BW, BLK_BD, lado);
        translate([0, 0, BLK_H - ch])   caja_duo(w1, d1, lado);
        translate([0, 0, BLK_H - 0.01]) caja_duo(BLK_TW - 2*ch, BLK_TD - 2*ch, lado);
    }
}

// contorno del saliente visto desde arriba, en coordenadas del premio de la izquierda
// (empieza un poco dentro de la base para fundirse con ella)
module encaje_2d() {
    xb = DUO_X + DUO_SALE - DUO_BOLA / 2;            // centro de la cabeza redonda
    offset(r = DUO_REDONDEO, $fn = 24) offset(delta = -DUO_REDONDEO)    // redondea las esquinas de fuera
    offset(r = -DUO_REDONDEO, $fn = 24) offset(delta = DUO_REDONDEO)    // y las de dentro (cuello)
    translate([0, DUO_Y]) union() {
        translate([DUO_X - 2, -DUO_CUELLO / 2]) square([xb - DUO_X + 2, DUO_CUELLO]);
        translate([xb, 0]) circle(d = DUO_BOLA, $fn = 96);
    }
}

// saliente (premio de la izquierda) y hueco (premio de la derecha), de abajo arriba
module saliente_duo() linear_extrude(ALTURA_TOTAL) encaje_2d();
module hueco_duo()
    translate([-PL_W, 0, -1]) linear_extrude(ALTURA_TOTAL + 2) offset(delta = DUO_HOLGURA) encaje_2d();

module cuerpo_negro_duo(titulo, fecha, lado) {
    difference() {
        union() {
            zocalo_duo(lado);
            bloque_duo(lado);
            if (lado > 0) saliente_duo();
        }
        sobre_cara_frontal() grabado_3d(titulo, fecha);
        if (lado < 0) hueco_duo();
    }
}

module base_duo(titulo = "Dúo del año", fecha = "28/12/2026", lado = 1, escala = 1, colores = true) {
    scale(escala) {
        color(colores ? "#202020" : undef) cuerpo_negro_duo(titulo, fecha, lado);
        color(colores ? "#d4a017" : undef) placa(titulo, fecha);
        translate([0, 0, ALTURA_TOTAL - EMBED]) children();
    }
}
