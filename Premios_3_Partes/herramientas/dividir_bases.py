# -*- coding: utf-8 -*-
"""
Divide la base de cada premio en DOS piezas (premios en TRES piezas: figura + placa + resto de la base).

Punto de partida: Premios_Por_Partes/bases/Premio_NN_<Nombre>_Base.stl (no se modifica nada de allí).
Salida, dentro de Premios_3_Partes/bases/:
  placa/Premio_NN_<Nombre>_Placa.stl            la placa dorada, con el logo, la raya, el título y la
                                                fecha PERFORADOS de lado a lado y dos tetones detrás,
                                                perpendiculares a la placa.
  resto_base/Premio_NN_<Nombre>_Resto_Base.stl  la base negra, con un cajeado plano donde se asienta
                                                la placa (su fondo negro se ve por las letras) y dos
                                                agujeros para los tetones. Los agujeros de la figura,
                                                intactos.

Geometría (lib/base_premio.scad, escala 1): la placa es un trapecio con 1,5 mm de margen sobre la cara
frontal del bloque, inclinada 8° respecto a la vertical; sobresale 0,5 mm y las letras son
extrusiones perpendiculares a la cara. Por eso el dibujo exacto de la placa (contorno y letras) se
saca cortando la malla con un plano paralelo a la cara, a media altura del relieve, y la placa nueva
es ese dibujo extruido. Por delante de la cara es idéntica a la original; por detrás se alarga FONDO
mm hacia dentro del bloque (cajeado): así la placa tiene grosor para imprimirse y queda alineada.

Letras con huecos cerrados (A, R, D, O, P, e, o, a, d, 8, 0, 6, @...): al perforarlas, el oro de dentro
queda suelto (una "isla"). Opciones (--puentes):
  ocultos   puentes finos SOLO en la parte de atrás de la placa (la que entra en el cajeado): por
            delante las letras se ven como en el original.
  visibles  puentes de lado a lado, como en las plantillas de rotular (estarcido).
  ninguno   sin puentes: las islas salen como piezas sueltas (solo para ver el problema).

Sistema de coordenadas de la placa (P): X = ancho, Y = hacia arriba por la cara inclinada, Z = hacia
fuera de la cara (perpendicular). Z = 0 es el plano de la cara; la placa original va de 0 a 0,5·escala.
Las dos piezas se guardan en las coordenadas del premio original: abiertas a la vez, aparecen montadas
(y con la figura de figuras/, el premio completo).

Uso:  python dividir_bases.py [--solo mvp,correa] [--puentes ocultos] [--origen <carpeta>] [--holgura 0.15]
Necesita: numpy, scipy, shapely, pillow, manifold3d, trimesh, rtree
"""
import argparse, json, os, sys, time

import numpy as np
import manifold3d as m3d
from scipy import ndimage
from scipy.spatial import ConvexHull
from scipy.spatial.distance import pdist, squareform
from shapely.geometry import Polygon, MultiPolygon, LineString, Point, box
from shapely.geometry.polygon import orient
from shapely.ops import nearest_points, unary_union

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import anclajes as A
import separar_premios as SP

RAIZ = os.path.dirname(AQUI)                                       # Premios_3_Partes/
ORIGEN = os.path.join(os.path.dirname(RAIZ), "Premios_Por_Partes")  # de aquí se leen las bases

# ---- medidas de la base (lib/base_premio.scad, escala 1) ----
LEAN = np.radians(8.0)
PL_H, BLK_BW, BLK_BD, BLK_H = 7.0, 64.0, 34.0, 20.0
PLACA_MARGEN, PLACA_RELIEVE = 1.5, 0.5
BLK_TW = BLK_BW - 2 * BLK_H * np.tan(LEAN)
CARA_L = BLK_H / np.cos(LEAN)

# ---- medidas de la división (mm reales: NO se escalan con el premio) ----
FONDO = 0.7            # lo que la placa se mete en el cajeado: placa de 0,5 + 0,7 = 1,2 mm (pared mínima;
                       # cuanto más fina, más negro se ve por las letras al mirar de lado)
HOLGURA_CAJEADO = 0.2  # holgura por lado entre el canto de la placa y la pared del cajeado
TETON = dict(d=2.0, L=2.5, ch=0.25)   # tetones de la placa: Ø, largo, chaflán de la boca del agujero
HOLGURA = A.HOLGURA    # 0,15 mm por lado, la misma que la de los tetones de las figuras
MARGEN_TETON = 0.3     # oro macizo mínimo alrededor de la raíz del tetón y de la boca del agujero
PUENTE_ANCHO = 0.45    # ancho de los puentes de las islas (>= 0,4: detalle mínimo imprimible)
PUENTE_GROSOR = 0.5    # grosor de los puentes ocultos (desde la cara de atrás: quedan a 0,7 mm de la cara de delante)
PUENTE_SOLAPE = 0.15   # lo que cada puente se mete en el oro a cada lado
DOBLE_SEPARACION = 0.5 # si cabe, cada isla lleva un segundo puente a >= 0,5 mm (x escala) del primero,
DOBLE_TOLERANCIA = 0.35  # donde el trazo no sea más de 0,35 mm más ancho que en el primero
RES_EDT = 0.03         # resolución del mapa de distancias para colocar los tetones


# ================================================================ marco de la placa
def marco(s):
    """Columnas de Q: ejes X, Y, Z de la placa en el mundo; T: origen (cara frontal, abajo, en el centro)."""
    Q = np.array([[1, 0, 0],
                  [0, np.sin(LEAN), np.cos(LEAN)],
                  [0, -np.cos(LEAN), np.sin(LEAN)]], float).T
    T = s * np.array([0.0, -BLK_BD / 2, PL_H])
    return Q, T


def a_placa(m, s):
    Q, T = marco(s)
    return m.transform(np.c_[Q.T, -Q.T @ T])


def a_mundo(m, s):
    Q, T = marco(s)
    return m.transform(np.c_[Q, T])


def semiancho(z):
    return BLK_BW / 2 + (BLK_TW / 2 - BLK_BW / 2) * z / CARA_L


def trapecio(s):
    """Contorno de la placa (placa_2d() de lib/base_premio.scad) en coordenadas P."""
    m = PLACA_MARGEN
    a, b = semiancho(m) - m, semiancho(CARA_L - m) - m
    return Polygon([(-a * s, m * s), (a * s, m * s), (b * s, (CARA_L - m) * s), (-b * s, (CARA_L - m) * s)])


# ================================================================ 2D: shapely <-> manifold
def poligonos(cs):
    g = Polygon()
    for p in cs.to_polygons():
        p = np.asarray(p)
        if len(p) >= 3:
            g = g.symmetric_difference(Polygon(p).buffer(0))
    return g


def partes(g):
    if g.is_empty:
        return []
    return sorted(list(g.geoms) if isinstance(g, MultiPolygon) else [g], key=lambda p: -p.area)


def a_cs(g):
    cont = []
    for p in partes(g):
        p = orient(p, 1.0)
        cont.append(np.asarray(p.exterior.coords)[:-1])
        cont += [np.asarray(h.coords)[:-1] for h in p.interiors]
    return m3d.CrossSection(cont)


def prisma(g, z0, z1):
    return m3d.Manifold.extrude(a_cs(g), z1 - z0).translate((0, 0, z0))


def caja(x0, y0, z0, x1, y1, z1):
    return m3d.Manifold.cube((x1 - x0, y1 - y0, z1 - z0)).translate((x0, y0, z0))


# ================================================================ dibujo de la placa
def dibujo_placa(base_p, s):
    """Oro de la placa (shapely, con las letras como huecos y las islas como trozos aparte)."""
    oro = poligonos(base_p.slice(0.25 * s * PLACA_RELIEVE / 0.5))
    return oro.intersection(trapecio(s).buffer(0.3 * s, join_style="mitre"))


def puentes(oro, s, ancho=PUENTE_ANCHO):
    """Une cada isla al resto con uno o dos puentes rectos por el sitio más corto (lo más estrecho del
    trazo). Devuelve [(polígono del puente, isla, largo)]."""
    trozos = partes(oro)
    unido, sueltas, res = trozos[0], trozos[1:], []
    while sueltas:
        d = [isla.distance(unido) for isla in sueltas]
        isla = sueltas.pop(int(np.argmin(d)))
        pares = [nearest_points(isla, unido)]
        # segundo puente en el otro extremo de la isla (las islas largas y finas, como el hueco de
        # arriba del 8, quedan sujetas por los dos lados): entre los puntos del borde de la isla donde
        # el trazo es casi tan estrecho como en el primer puente, el más alejado de este
        p0 = np.array(pares[0][0].coords[0])
        gap0 = pares[0][0].distance(pares[0][1])
        borde = isla.exterior.segmentize(0.05)
        cand = [Point(c) for c in borde.coords]
        gaps = np.array([c.distance(unido) for c in cand])
        lejos = np.array([np.hypot(c.x - p0[0], c.y - p0[1]) for c in cand])
        ok = (gaps <= gap0 + DOBLE_TOLERANCIA) & (lejos >= max(DOBLE_SEPARACION * s, 0.5 * np.sqrt(isla.area)))
        if ok.any():
            k = int(np.argmax(np.where(ok, lejos, -1)))
            pares.append(nearest_points(cand[k], unido))
        nuevos = []
        for p, q in pares:
            p, q = np.array(p.coords[0]), np.array(q.coords[0])
            u = (q - p) / np.linalg.norm(q - p)
            a, b = p - PUENTE_SOLAPE * u, q + PUENTE_SOLAPE * u
            pz = LineString([a, b]).buffer(ancho / 2, cap_style="flat")
            nuevos.append(pz)
            res.append((pz, isla, float(np.linalg.norm(q - p))))
        unido = unary_union([unido, isla] + nuevos)
    return res


def mapa_distancias(g, res=RES_EDT):
    """Distancia al borde (o a un hueco) dentro del oro macizo principal, en una rejilla."""
    from PIL import Image, ImageDraw
    x0, y0, x1, y1 = g.bounds
    W, H = int((x1 - x0) / res) + 3, int((y1 - y0) / res) + 3
    img = Image.new("1", (W, H), 0)
    dr = ImageDraw.Draw(img)
    px = lambda c: [((x - x0) / res + 1, (y - y0) / res + 1) for x, y in c]
    dr.polygon(px(g.exterior.coords), fill=1)
    for h in g.interiors:
        dr.polygon(px(h.coords), fill=0)
    M = np.array(img, bool)
    X = x0 + (np.arange(W) - 1) * res
    Y = y0 + (np.arange(H) - 1) * res
    X, Y = np.meshgrid(X, Y)
    return X, Y, ndimage.distance_transform_edt(M) * res


def colocar_tetones(principal):
    r, R, ch = TETON["d"] / 2, TETON["d"] / 2 + HOLGURA, TETON["ch"]
    necesita = max(r + 0.8 * ch, R + ch) + MARGEN_TETON
    X, Y, D = mapa_distancias(principal)
    ok = D >= necesita
    if ok.sum() < 2:
        raise ValueError("no caben los tetones de la placa")
    P = np.c_[X[ok], Y[ok]]
    H = P[ConvexHull(P).vertices]
    dist = squareform(pdist(H))
    a, b = np.unravel_index(np.argmax(dist), dist.shape)
    pos = sorted([tuple(map(float, H[a])), tuple(map(float, H[b]))])   # de izquierda a derecha
    margen = [float(D.flat[np.argmin(np.hypot(X - x, Y - y))]) for x, y in pos]
    return pos, necesita, margen


# ================================================================ piezas
def construir(base_p, s, modo):
    oro = dibujo_placa(base_p, s)
    tr = trapecio(s)
    trozos = partes(oro)
    pz = puentes(oro, s) if modo in ("ocultos", "visibles") else []
    pos, necesita, margen = colocar_tetones(trozos[0])
    z_frente = PLACA_RELIEVE * s
    # ---- placa
    dib = oro if modo != "visibles" else unary_union([oro] + [p for p, _, _ in pz]).intersection(oro.envelope)
    piezas = [prisma(dib, -FONDO, z_frente)]
    if modo == "ocultos" and pz:
        piezas.append(prisma(unary_union([p for p, _, _ in pz]), -FONDO, -FONDO + PUENTE_GROSOR))
    tet = TETON
    for x, y in pos:
        piezas.append(SP.teton(tet).translate((x, y, -FONDO)))
    placa = SP.union(piezas)
    # ---- resto de la base
    cajeado = prisma(tr.buffer(HOLGURA_CAJEADO, resolution=16), -FONDO, z_frente + 3.0)
    aguj = [SP.agujero(tet, HOLGURA).translate((x, y, -FONDO)) for x, y in pos]
    resto = base_p - SP.union([cajeado] + aguj)
    return dict(oro=oro, trozos=trozos, puentes=pz, tetones=pos, necesita=necesita, margen=margen,
                placa=placa, resto=resto, cajeado=cajeado, agujeros=SP.union(aguj))


# ================================================================ comprobaciones
def vol(m):
    return float(m.volume()) if not m.is_empty() else 0.0


def comprobar(base_p, c, s, modo, r_fig):
    tr = trapecio(s)
    placa, resto = c["placa"], c["resto"]
    z_frente = PLACA_RELIEVE * s
    out = {}
    out["placa_piezas"] = len(placa.decompose())
    out["placa_genus"] = int(placa.genus())
    out["resto_piezas"] = len(resto.decompose())
    out["resto_genus"] = int(resto.genus())
    out["placa_vol"], out["resto_vol"], out["base_vol"] = vol(placa), vol(resto), vol(base_p)
    # 1) por delante de la cara (lo que se ve), el montaje es igual que la base original
    delante = caja(-200, -50, 0.0, 200, 200, 50)
    montaje = placa + resto
    out["delante_sobra"] = vol((montaje ^ delante) - base_p)
    out["delante_falta"] = vol((base_p ^ delante) - montaje)
    # la placa por delante de la cara, comparada con la placa original
    prisma_tr = prisma(tr.buffer(0.1), 0.0, z_frente + 1)
    orig_placa = base_p ^ prisma_tr
    out["placa_visible_dif"] = vol(orig_placa - placa) + vol((placa ^ prisma_tr) - orig_placa)
    # 2) las piezas no chocan
    out["choque_placa_resto"] = vol(placa ^ resto)
    # 3) el resto de la base solo pierde el cajeado y los agujeros nuevos (los de la figura, intactos)
    out["resto_sobra"] = vol(resto - base_p)
    out["resto_falta_fuera"] = vol((base_p - resto) - (c["cajeado"] + c["agujeros"]))
    # 4) letras perforadas: sombra de la placa (vista de frente) frente a las letras
    letras = tr.difference(c["oro"])
    sombra = poligonos(placa.project())
    tapado = letras.intersection(sombra)
    out["letras_area"] = letras.area
    out["letras_tapadas_area"] = tapado.area           # = parte de las letras que tapan los puentes
    out["letras_pasantes_pct"] = 100 * (1 - tapado.area / letras.area)
    # 5) fondo negro: bajo cada letra hay suelo del cajeado a z = -FONDO (lámina fina por debajo)
    lam = prisma(letras, -FONDO - 0.05, -FONDO)
    out["suelo_bajo_letras_pct"] = 100 * vol(lam ^ resto) / vol(lam)
    # 6) tetones: dentro de sus agujeros, holgura medida a media altura
    hol = []
    for x, y in c["tetones"]:
        zc = -FONDO - TETON["L"] / 2
        cerca = caja(x - 3, y - 3, zc - 0.01, x + 3, y + 3, zc + 0.01)
        tp = poligonos((placa ^ cerca).slice(zc))
        hueco = poligonos(caja(x - 3, y - 3, zc - 1, x + 3, y + 3, zc + 1).slice(zc)).difference(
            poligonos((resto ^ cerca).slice(zc)))
        R = min(Point(x, y).distance(LineString(i.coords)) for p in partes(hueco) for i in [p.exterior])
        rr = max(Point(x, y).distance(Point(q)) for p in partes(tp) for q in p.exterior.coords)
        hol.append(R - rr)
    out["holgura_medida"] = hol
    # 7) asiento: la cara de atrás de la placa (sin tetones) y el suelo del cajeado
    r_raiz = TETON["d"] / 2 + 0.8 * TETON["ch"] + 0.05
    sin_tet = placa - SP.union([m3d.Manifold.cylinder(TETON["L"] + 1, r_raiz, r_raiz, 64)
                                .translate((x, y, -FONDO - TETON["L"] - 1)) for x, y in c["tetones"]])
    bb = np.array(sin_tet.bounding_box())
    out["placa_atras_z"], out["placa_delante_z"] = float(bb[2]), float(bb[5])
    out["cara_atras_area"] = poligonos(placa.slice(-FONDO + 0.01)).area      # apoyo sobre el suelo
    out["placa_grosor"] = float(bb[5] - bb[2])
    # 8) paredes alrededor de los agujeros nuevos (>= 1,2 mm de base maciza) y distancia a los de la figura
    gordo = SP.union([SP.revolucion([(0, -TETON["L"] - A.FONDO_EXTRA - 1.2),
                                     (TETON["d"] / 2 + HOLGURA + 1.2, -TETON["L"] - A.FONDO_EXTRA - 1.2),
                                     (TETON["d"] / 2 + HOLGURA + 1.2, 0), (0, 0)]).translate((x, y, -FONDO))
                      for x, y in c["tetones"]])
    out["pared_agujeros_falta"] = vol(gordo - (base_p + c["cajeado"]))
    # 9) oro de menos de 0,4 mm de ancho (lo que desaparece al abrir el dibujo con un radio de 0,2)
    oro = c["oro"]
    fino = oro.difference(oro.buffer(-0.2, join_style="mitre").buffer(0.2, join_style="mitre"))
    fino = [p for p in partes(fino) if p.area > 0.002]
    out["oro_fino_trozos"] = len(fino)
    out["oro_fino_mm2"] = float(sum(p.area for p in fino))
    out["oro_fino_donde"] = [[round(p.centroid.x, 1), round(p.centroid.y, 1), round(p.area, 3)] for p in fino[:12]]
    # 10) islas y puentes
    out["islas"] = len(c["trozos"]) - 1
    out["isla_min_mm2"] = min([p.area for p in c["trozos"][1:]], default=0)
    out["puentes"] = len(c["puentes"])
    out["puente_largo_max"] = max([l for _, _, l in c["puentes"]], default=0)
    return out


def procesar(num, carpeta, nombre, escala, modo, informe, dest=None, guardar=True):
    t0 = time.time()
    r_fig = informe[carpeta]
    s = escala
    base_w = SP.cargar(os.path.join(ORIGEN, r_fig["base"]))
    base_p = a_placa(base_w, s)
    c = construir(base_p, s, modo)
    res = comprobar(base_p, c, s, modo, r_fig)
    res.update(carpeta=carpeta, escala=s, modo_puentes=modo,
               tetones_placa=[list(p) for p in c["tetones"]], margen_tetones=c["margen"],
               necesita=c["necesita"])
    dest = dest or os.path.join(RAIZ, "bases")
    rp = os.path.join(dest, "placa", f"Premio_{num:02d}_{nombre}_Placa.stl")
    rr = os.path.join(dest, "resto_base", f"Premio_{num:02d}_{nombre}_Resto_Base.stl")
    if guardar:
        os.makedirs(os.path.dirname(rp), exist_ok=True)
        os.makedirs(os.path.dirname(rr), exist_ok=True)
        SP.guardar_stl(a_mundo(c["placa"], s), rp, f"Closet Awards - {nombre} - placa")
        SP.guardar_stl(a_mundo(c["resto"], s), rr, f"Closet Awards - {nombre} - resto de la base")
    res["placa"] = os.path.relpath(rp, RAIZ).replace("\\", "/")
    res["resto_base"] = os.path.relpath(rr, RAIZ).replace("\\", "/")
    res["segundos"] = round(time.time() - t0, 1)
    return res, c


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--solo", default="")
    ap.add_argument("--puentes", default="ocultos", choices=["ocultos", "visibles", "ninguno"])
    ap.add_argument("--destino", default="")
    ap.add_argument("--origen", default="", help="carpeta con bases/Premio_NN_<Nombre>_Base.stl y "
                    "comprobaciones/informe.json (por defecto, Premios_Por_Partes)")
    ap.add_argument("--holgura", type=float, default=None,
                    help="holgura por lado entre los tetones de la placa y sus agujeros (por defecto 0,15)")
    a = ap.parse_args()
    global ORIGEN, HOLGURA
    if a.origen:
        ORIGEN = os.path.abspath(a.origen)
    if a.holgura is not None:
        HOLGURA = a.holgura
    informe = json.load(open(os.path.join(ORIGEN, "comprobaciones", "informe.json"), encoding="utf-8"))
    solo = [x.strip() for x in a.solo.split(",") if x.strip()]
    ruta_inf = os.path.join(RAIZ, "comprobaciones", "informe_placas.json")
    todo = json.load(open(ruta_inf, encoding="utf-8")) if os.path.exists(ruta_inf) and not a.destino else {}
    for num, (carpeta, nombre, titulo, escala) in enumerate(A.PREMIOS, 1):
        if solo and carpeta not in solo:
            continue
        if carpeta not in informe:
            # el Dúo del año (premios 12 y 13) no está en Premios_Por_Partes: su base entera (con los agujeros
            # de la figura) sale de separar_premios.py dentro de Premios_3_Partes (ver el LEEME)
            print(f"[{carpeta}] no está en {ORIGEN}: se salta. Para rehacerlo: separar_premios.py --origen "
                  f"<premios> --solo {carpeta} y después dividir_bases.py --origen Premios_3_Partes --solo {carpeta}")
            continue
        res, _ = procesar(num, carpeta, nombre, escala, a.puentes, informe, dest=a.destino or None)
        todo[carpeta] = res
        print(json.dumps({k: (round(v, 5) if isinstance(v, float) else v) for k, v in res.items()},
                         ensure_ascii=False), flush=True)
    if not a.destino:
        os.makedirs(os.path.dirname(ruta_inf), exist_ok=True)
        json.dump(todo, open(ruta_inf, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
