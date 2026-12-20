// =====================================================================
//  BASE DE PREMIO — componente reutilizable        (unidades: mm)
//  Uso desde cualquier figura:
//
//      use <../../lib/base_premio.scad>
//      base_premio(titulo="Mejor Persona", fecha="28 / 12 / 2026", escala=1) {
//          figura();          // pies en z=0, centrada en XY, dentro de zona_libre()
//      }
//
//  - titulo: texto, o lista de 1-2 textos para dos líneas: ["Siempre", "dormido"]
//  - escala: se aplica a TODO (base + texto + figura). Las figuras se diseñan a escala 1.
//  - La figura se hunde EMBED mm en la base para que salga UN solo sólido.
//  - El frente de la base (placa) mira hacia -Y (vista "frontal" de OpenSCAD).
// =====================================================================

// ---------- Medidas de la base (escala 1) ----------
PL_W   = 70;     // zócalo: ancho
PL_D   = 40;     // zócalo: fondo
PL_H   = 7;      // zócalo: alto
BLK_BW = 64;     // bloque superior: ancho en la base
BLK_BD = 34;     // bloque superior: fondo en la base
BLK_H  = 20;     // bloque superior: alto
LEAN   = 8;      // inclinación de las caras del bloque (grados respecto a la vertical)

// ---------- Placa y texto ----------
PLACA_MARGEN  = 1.5;   // margen de la placa respecto al borde de la cara
PLACA_RELIEVE = 0.5;   // lo que sobresale la placa de la cara
TEXTO_PROF    = 0.4;   // profundidad del grabado (medida desde la superficie de la placa)
TEXTO_ANCHO   = 50;    // ancho máximo del título
TITULO_ALTO   = 6;     // altura máxima de las letras del título (1 línea)
TITULO_ALTO_2 = 4.2;   // altura máxima de las letras del título (2 líneas)
FECHA_ALTO    = 3.0;   // altura de las letras de la fecha
FUENTE        = "Liberation Serif:style=Bold";
FACTOR_ANCHO  = 0.70;  // ancho medio de una letra / altura (medido con FUENTE; valor prudente)

EMBED = 0.2;           // cuánto se hunde la figura en la base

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

// ---------- Placa ----------
module placa_2d() {
    m = PLACA_MARGEN;
    polygon([
        [-(semiancho(m)        - m), m],
        [ (semiancho(m)        - m), m],
        [ (semiancho(CARA_L-m) - m), CARA_L - m],
        [-(semiancho(CARA_L-m) - m), CARA_L - m]
    ]);
}

function _lineas(t) = is_list(t) ? t : [t];
function _tam(txt, max_w, max_h) = min(max_h, max_w / (max(len(txt), 1) * FACTOR_ANCHO));

module texto_2d(titulo, fecha) {
    m      = PLACA_MARGEN;
    lineas = _lineas(titulo);
    n      = len(lineas);
    maxh   = (n >= 2) ? TITULO_ALTO_2 : TITULO_ALTO;
    ts     = min([for (l = lineas) _tam(l, TEXTO_ANCHO, maxh)]);   // misma altura en todas las líneas
    pitch  = 1.3 * ts;                         // distancia entre líneas base del título
    desc   = 0.3 * ts;                         // lo que bajan g, j, p, q, y
    // región del título: entre la fecha y el borde superior de la placa
    z_fecha = m + 1.4;                         // base de la línea de la fecha
    z_ini   = z_fecha + FECHA_ALTO + 1.0;      // inicio de la región del título
    z_fin   = CARA_L - m - 0.8;
    contenido = (n - 1) * pitch + ts + desc;   // altura que ocupa el título (con descendentes)
    z_base0 = z_ini + (z_fin - z_ini - contenido) / 2 + desc;   // línea base de la línea de abajo
    if (n > 2) echo("AVISO: el título tiene más de 2 líneas; solo caben 2.");
    if (ts < 3.5) echo(str("AVISO: letras del título de solo ", ts, " mm: poco legibles en resina. Acorta el título o usa 2 líneas."));
    // fecha
    if (len(fecha) > 0)
        translate([0, z_fecha])
            text(fecha, size = min(FECHA_ALTO, _tam(fecha, TEXTO_ANCHO * 0.8, FECHA_ALTO)),
                 font = FUENTE, halign = "center", valign = "baseline");
    // título (la línea 0 es la de arriba)
    for (i = [0 : n - 1])
        translate([0, z_base0 + (n - 1 - i) * pitch])
            text(lineas[i], size = ts, font = FUENTE, halign = "center", valign = "baseline");
}

module placa(titulo, fecha) {
    sobre_cara_frontal() difference() {
        // placa en relieve (hundida EMBED en la cara para fusionarse)
        rotate([90, 0, 0]) translate([0, 0, -EMBED]) linear_extrude(PLACA_RELIEVE + EMBED) placa_2d();
        // texto grabado
        translate([0, -PLACA_RELIEVE + TEXTO_PROF, 0])
            rotate([90, 0, 0]) linear_extrude(TEXTO_PROF + 1) texto_2d(titulo, fecha);
    }
}

// =====================================================================
//  MÓDULO PRINCIPAL
// =====================================================================
module base_premio(titulo = "", fecha = "28 / 12 / 2026", escala = 1, colores = true) {
    scale(escala) {
        color(colores ? "#202020" : undef) { zocalo(); bloque(); }
        color(colores ? "#d4a017" : undef) placa(titulo, fecha);
        // la figura se coloca en el centro de la cara superior, hundida EMBED mm
        translate([0, 0, ALTURA_TOTAL - EMBED]) children();
    }
}
