# -*- coding: utf-8 -*-
"""
Separa cada premio (STL de una sola pieza: base + figura) en DOS piezas imprimibles por separado:
  - BASE:   la base tal cual (placa, título y fecha incluidos) con agujeros ciegos arriba.
  - FIGURA: la figura tal cual, con tetones cilíndricos debajo que entran en esos agujeros.

Punto de partida: los STL finales de cada premio (los de la Release stl-v1, o los que genera
herramientas/exportar_todos.ps1 en salida/stl/premio_<carpeta>.stl). No se modifica ningún original.

Cómo se corta: la cara de arriba de la base está en z = 26,99 mm (x escala). La base es todo lo que
queda por debajo de ese plano (corte exacto: la base sale idéntica) y la figura todo lo que queda
0,001 mm por encima (1 micra: evita caras coplanares; no se nota en la impresión). Ninguna pieza se
mueve: las dos conservan las coordenadas del premio original, así que abiertas a la vez en un visor
aparecen montadas.

Uso:
  python separar_premios.py --origen <carpeta con premio_*.stl> [--solo mvp,correa] [--holgura 0.15]
Necesita: numpy, scipy, shapely, matplotlib, manifold3d, trimesh, rtree
  (pip install numpy scipy shapely matplotlib manifold3d trimesh rtree)
"""
import argparse, json, os, shutil, sys, time

import numpy as np
import manifold3d as m3d
from scipy import ndimage
from scipy.spatial import ConvexHull
from scipy.spatial.distance import pdist, squareform
from shapely.geometry import Point, Polygon, MultiPoint

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import anclajes as A

RAIZ = os.path.dirname(AQUI)                  # la carpeta de encima (en esta copia, Premios_3_Partes/)
Z_TOP1 = 26.99          # cara superior de la base a escala 1 (lib/base_premio.scad: PL_H + BLK_H - 0.01)
DZ_FIG = 0.001          # la figura se corta 1 micra por encima de esa cara
SEG = 128               # lados de los cilindros (tetones y agujeros)
RES = 0.02              # resolución del mapa de distancias de la huella
PARED_MIN = 1.2         # pared mínima (CLAUDE.md)


# ---------------------------------------------------------------- STL
def leer_stl(ruta):
    d = open(ruta, "rb").read()
    n = int(np.frombuffer(d[80:84], np.uint32)[0])
    if len(d) != 84 + 50 * n:
        raise ValueError(f"{ruta}: no es un STL binario")
    reg = np.frombuffer(d[84:], dtype=[("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")])
    v = reg["v"].reshape(-1, 3)
    u, inv = np.unique(v, axis=0, return_inverse=True)
    return u.astype(np.float32), inv.reshape(-1, 3).astype(np.uint32)


def cargar(ruta):
    v, f = leer_stl(ruta)
    m = m3d.Manifold(m3d.Mesh(vert_properties=v, tri_verts=f))
    if m.status() != m3d.Error.NoError:
        raise ValueError(f"{ruta}: la malla no es un sólido cerrado ({m.status()})")
    return m


def malla(m):
    mm = m.to_mesh()
    return (np.asarray(mm.vert_properties)[:, :3].astype(np.float64),
            np.asarray(mm.tri_verts).astype(np.int64))


def guardar_stl(m, ruta, cabecera):
    v, f = malla(m)
    t = v[f].astype(np.float32)
    nrm = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
    ln = np.linalg.norm(nrm, axis=1, keepdims=True)
    ln[ln == 0] = 1
    reg = np.zeros(len(f), dtype=[("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")])
    reg["n"] = (nrm / ln).astype(np.float32)
    reg["v"] = t
    with open(ruta, "wb") as fh:
        fh.write(cabecera.encode("ascii", "replace")[:80].ljust(80, b" "))
        fh.write(np.uint32(len(f)).tobytes())
        fh.write(reg.tobytes())


def desviacion_superficie(ruta_orig, ruta_nueva, zmin, zmax, excluir, muestra=4000):
    """Vértices del original (entre zmin y zmax, fuera de los círculos 'excluir') que ya no están en la
    pieza nueva: distancia máxima a la superficie nueva, en micras. Mide si al separar se ha movido algo."""
    import trimesh
    vo, _ = leer_stl(ruta_orig)
    vn, fn = leer_stl(ruta_nueva)
    sel = (vo[:, 2] > zmin) & (vo[:, 2] < zmax)
    for x, y, r in excluir:
        sel &= np.hypot(vo[:, 0] - x, vo[:, 1] - y) > r
    falta = set(map(bytes, vo[sel])) - set(map(bytes, vn))
    if not falta:
        return 0, 0.0
    P = np.frombuffer(b"".join(falta), np.float32).reshape(-1, 3).astype(np.float64)
    P = P[np.random.default_rng(0).choice(len(P), min(muestra, len(P)), replace=False)]
    tm = trimesh.Trimesh(vn.astype(np.float64), fn, process=False)
    _, d, _ = trimesh.proximity.closest_point(tm, P)
    return len(falta), float(d.max() * 1000)


def centroide(m):
    v, f = malla(m)
    a, b, c = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]
    vol6 = np.einsum("ij,ij->i", a, np.cross(b, c))
    return (vol6[:, None] * (a + b + c)).sum(0) / (4 * vol6.sum())


# ---------------------------------------------------------------- huella y mapa de distancias
def huella(fig, z):
    """Corte horizontal de la figura (shapely, con islas y agujeros)."""
    acc = None
    for p in fig.slice(z).to_polygons():
        p = np.asarray(p)
        if len(p) < 3:
            continue
        g = Polygon(p)
        acc = g if acc is None else acc.symmetric_difference(g)
    return acc.buffer(0)


def islas(geo):
    gs = list(geo.geoms) if geo.geom_type == "MultiPolygon" else [geo]
    return sorted(gs, key=lambda g: -g.area)


def mapa_distancias(g):
    from matplotlib.path import Path
    x0, y0, x1, y1 = g.bounds
    xs = np.arange(x0 - 1, x1 + 1, RES)
    ys = np.arange(y0 - 1, y1 + 1, RES)
    X, Y = np.meshgrid(xs, ys)
    pts = np.c_[X.ravel(), Y.ravel()]
    ins = Path(np.asarray(g.exterior.coords)).contains_points(pts)
    for h in g.interiors:
        ins &= ~Path(np.asarray(h.coords)).contains_points(pts)
    M = ins.reshape(X.shape)
    return X, Y, ndimage.distance_transform_edt(M) * RES


# ---------------------------------------------------------------- colocación de tetones
def radio_boca(cfg, holgura):
    return cfg["d"] / 2 + holgura + cfg["ch"]


def colocar(cfg, geo, holgura):
    necesita = radio_boca(cfg, holgura) + cfg["rim"]
    gs = islas(geo)
    if cfg["modo"] == "fijo":
        return [tuple(p) for p in cfg["pos"]]
    if cfg["modo"] == "polo":
        pos = []
        for g in gs:
            X, Y, D = mapa_distancias(g)
            k = int(np.argmax(D))
            if D.flat[k] < necesita:
                raise ValueError(f"no cabe un tetón de Ø{cfg['d']} en una isla (radio {D.flat[k]:.2f} < {necesita:.2f})")
            pos.append((float(X.flat[k]), float(Y.flat[k])))
        return pos
    if cfg["modo"] == "par":
        X, Y, D = mapa_distancias(gs[0])
        ok = D >= necesita
        if ok.sum() < 2:
            raise ValueError("no caben dos tetones")
        P = np.c_[X[ok], Y[ok]]
        H = P[ConvexHull(P).vertices] if len(P) > 3 else P
        dist = squareform(pdist(H))
        a, b = np.unravel_index(np.argmax(dist), dist.shape)
        p, q = H[a], H[b]
        r = cfg.get("retraer", 0.0)
        if r:
            u = (q - p) / np.linalg.norm(q - p)
            p, q = p + r * u, q - r * u
        return [tuple(map(float, p)), tuple(map(float, q))]
    raise ValueError(cfg["modo"])


# ---------------------------------------------------------------- sólidos de revolución
def revolucion(perfil):
    cs = m3d.CrossSection([np.asarray(perfil, dtype=np.float64)])
    return m3d.Manifold.revolve(cs, SEG)


def teton(cfg):
    """Tetón en coordenadas locales: z = 0 es la cara de apoyo de la figura, el tetón baja hasta -L."""
    r, L, cp, S = cfg["d"] / 2, cfg["L"], A.CHAFLAN_PUNTA, A.SOLAPE
    f = 0.8 * cfg["ch"]                          # redondeo cóncavo de la raíz (refuerza; cabe en el chaflán de la boca)
    arco = [(r + f - f * np.cos(t), -f + f * np.sin(t)) for t in np.linspace(0, np.pi / 2, 8)]
    perfil = [(0, -L), (r - cp, -L), (r, -L + cp)] + arco + [(r + f, S), (0, S)]
    return revolucion(perfil)


def agujero(cfg, holgura):
    """Agujero ciego en coordenadas locales: z = 0 es la cara de arriba de la base."""
    R, ch, prof = cfg["d"] / 2 + holgura, cfg["ch"], cfg["L"] + A.FONDO_EXTRA
    return revolucion([(0, -prof), (R, -prof), (R, -ch), (R + ch, 0), (R + ch, 1.0), (0, 1.0)])


def union(ms):
    return m3d.Manifold.batch_boolean(list(ms), m3d.OpType.Add)


def interseccion(a, b):
    return m3d.Manifold.batch_boolean([a, b], m3d.OpType.Intersect)


# ---------------------------------------------------------------- un premio
def procesar(carpeta, nombre, titulo, escala, origen, holgura, informe):
    t0 = time.time()
    ruta = os.path.join(origen, f"premio_{carpeta}.stl")
    num = [p[0] for p in A.PREMIOS].index(carpeta) + 1
    base_out = os.path.join(RAIZ, "bases", f"Premio_{num:02d}_{nombre}_Base.stl")
    fig_out = os.path.join(RAIZ, "figuras", f"Premio_{num:02d}_{nombre}_Figura.stl")
    cfg = A.ANCLAJES[carpeta]
    res = dict(carpeta=carpeta, titulo=titulo, escala=escala, base=os.path.relpath(base_out, RAIZ).replace("\\", "/"))

    if cfg is None:       # premio sin figura: la base es el premio entero, copiado byte a byte
        shutil.copyfile(ruta, base_out)
        m = cargar(base_out)
        res.update(figura=None, sin_figura=True, base_piezas=len(m.decompose()), base_genus=m.genus(),
                   base_vol=m.volume(), base_bbox=np.round(m.bounding_box(), 3).tolist(),
                   identica_al_original=open(ruta, "rb").read() == open(base_out, "rb").read())
        informe[carpeta] = res
        print(f"[{carpeta}] sin figura: base copiada tal cual ({time.time() - t0:.0f} s)")
        return

    orig = cargar(ruta)
    zt = float(np.float32(Z_TOP1 * escala))          # valor exacto de la cara de la base en el STL
    zf = zt + DZ_FIG
    base0 = orig.trim_by_plane((0.0, 0.0, -1.0), -zt)
    fig0 = orig.trim_by_plane((0.0, 0.0, 1.0), zf)
    if cfg.get("base_extra"):
        # partes de la base que asoman por encima del corte (el saliente del encaje del Dúo llega a
        # z = 27): dentro de estas cajas todo es base y nada es figura
        K = union([m3d.Manifold.cube((x1 - x0, y1 - y0, 2.0)).translate((x0, y0, zt - 1.0))
                   for x0, y0, x1, y1 in cfg["base_extra"]])
        base0 = base0 + interseccion(orig, K)
        fig0 = fig0 - K

    # huella de la figura sobre la base y colocación de los tetones
    geo = huella(fig0, zf + 0.0005)
    pos = colocar(cfg, geo, holgura)

    pins = union([teton(cfg).translate((x, y, zf)) for x, y in pos])
    holes = union([agujero(cfg, holgura).translate((x, y, zt)) for x, y in pos])
    fig = fig0 + pins
    base = base0 - holes

    guardar_stl(base, base_out, f"Closet Awards - {nombre} - BASE (con agujeros)")
    guardar_stl(fig, fig_out, f"Closet Awards - {nombre} - FIGURA (con tetones)")

    # ------------------------------------------------ comprobaciones
    # releer lo guardado (se comprueba el archivo, no la memoria)
    base = cargar(base_out)
    fig = cargar(fig_out)
    R_boca = radio_boca(cfg, holgura)
    rims, paredes_base = [], []
    tope = huella(base, zt - 0.005)                   # contorno de la cara de arriba de la base
    for x, y in pos:
        p = Point(x, y)
        g = next(g for g in islas(geo) if g.contains(p))
        rims.append(g.boundary.distance(p) - R_boca)
        paredes_base.append(tope.exterior.distance(p) - R_boca)
    dentro = all(geo.contains(Point(x, y).buffer(R_boca)) for x, y in pos)
    sep = float(min(pdist(np.array(pos)))) if len(pos) > 1 else None
    pared_entre = sep - 2 * R_boca if sep else None

    # montaje virtual: figura y base en sus posiciones -> no deben chocar
    choque = interseccion(fig, base).volume()
    montaje = fig + base
    falta = orig - montaje                    # lo que había en el original y ya no está
    sobra = montaje - orig                    # lo que hay ahora y no había
    vol_huecos = interseccion(holes, base0).volume()
    vol_tetones_bajo = pins.trim_by_plane((0.0, 0.0, -1.0), -zf).volume()
    vol_lamina = geo.area * DZ_FIG
    # ¿toda la diferencia está dentro de los agujeros (tapados por la figura) o en la lámina de 1 micra?
    vol_falta_fuera = (falta - holes).volume()

    # el tetón no debe asomar por fuera de la figura (su solape queda dentro de la pieza)
    asoma = (pins.trim_by_plane((0.0, 0.0, 1.0), zf) - fig0).volume()

    # holgura real de cada tetón en su agujero, medida en un corte a media altura del tetón
    zc = zt - cfg["L"] / 2
    pin_polys = [np.asarray(p) for p in fig.slice(zc).to_polygons()]
    aguj_polys = [np.asarray(p) for p in base.slice(zc).to_polygons()]
    holguras = []
    for x, y in pos:
        c = np.array([x, y])
        r_max = max(np.linalg.norm(p - c, axis=1).max() for p in pin_polys
                    if np.linalg.norm(p.mean(0) - c) < 0.05)
        R_min = min(np.linalg.norm(p - c, axis=1).min() for p in aguj_polys
                    if np.linalg.norm(p.mean(0) - c) < 0.05)
        holguras.append(round(float(R_min - r_max), 4))

    # ¿se ha movido algo de la superficie original al separar? (excepto bajo la huella, donde van los agujeros)
    exc = [(x, y, R_boca + 0.05) for x, y in pos]
    n_fq, dev_f = desviacion_superficie(ruta, fig_out, zf + 0.01, 1e9, [])
    n_bq, dev_b = desviacion_superficie(ruta, base_out, -1, zt - 0.01, exc)

    cm = centroide(fig0)
    casco = MultiPoint(np.vstack([np.asarray(g.exterior.coords) for g in islas(geo)])).convex_hull
    cm_dentro = casco.contains(Point(cm[0], cm[1]))
    cm_dist = casco.exterior.distance(Point(cm[0], cm[1])) * (1 if cm_dentro else -1)

    res.update(
        figura=os.path.relpath(fig_out, RAIZ).replace("\\", "/"), sin_figura=False, z_corte=zt,
        anclaje=dict(modo=cfg["modo"], n=len(pos), d=cfg["d"], L=cfg["L"], agujero_d=round(cfg["d"] + 2 * holgura, 3),
                     agujero_prof=round(cfg["L"] + A.FONDO_EXTRA, 3), holgura=holgura, chaflan_boca=cfg["ch"],
                     posiciones=[[round(x, 3), round(y, 3)] for x, y in pos]),
        huella=dict(islas=len(islas(geo)), area=round(geo.area, 2), bbox=np.round(geo.bounds, 2).tolist()),
        margen_boca_min=round(min(rims), 3), agujeros_tapados=bool(dentro), separacion=sep and round(sep, 2),
        pared_entre_agujeros=pared_entre and round(pared_entre, 2), pared_base_min=round(min(paredes_base), 2),
        figura_piezas=len(fig.decompose()), figura_genus=fig.genus(), figura_genus_original=fig0.genus(),
        base_piezas=len(base.decompose()), base_genus=base.genus(),
        figura_vol=round(fig.volume(), 2), base_vol=round(base.volume(), 2), original_vol=round(orig.volume(), 2),
        figura_bbox=np.round(fig.bounding_box(), 3).tolist(), base_bbox=np.round(base.bounding_box(), 3).tolist(),
        choque_montaje=round(choque, 6), sobra_vs_original=round(sobra.volume(), 6),
        falta_vs_original=round(falta.volume(), 4), falta_esperada=round(vol_huecos - vol_tetones_bajo + vol_lamina, 4),
        falta_fuera_de_agujeros=round(vol_falta_fuera, 4), lamina_1micra=round(vol_lamina, 4),
        teton_asoma=round(asoma, 6), centro_masas=np.round(cm, 2).tolist(), cm_dentro_huella=bool(cm_dentro),
        cm_margen=round(cm_dist, 2), holgura_medida=holguras,
        figura_vertices_simplificados=n_fq, figura_desviacion_max_um=round(dev_f, 4),
        base_vertices_simplificados=n_bq, base_desviacion_max_um=round(dev_b, 4), segundos=round(time.time() - t0, 1),
    )
    informe[carpeta] = res
    print(f"[{carpeta}] {len(pos)} tetones Ø{cfg['d']} L{cfg['L']} en {res['anclaje']['posiciones']} | "
          f"margen boca {res['margen_boca_min']} | piezas fig {res['figura_piezas']} base {res['base_piezas']} | "
          f"choque {res['choque_montaje']} | sobra {res['sobra_vs_original']} | falta {res['falta_vs_original']} "
          f"(esperada {res['falta_esperada']}, fuera de agujeros {res['falta_fuera_de_agujeros']}) | holgura {holguras} | "
          f"CM dentro {cm_dentro} ({res['cm_margen']}) | desviación fig {dev_f:.3f} µm base {dev_b:.3f} µm | {res['segundos']} s")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--origen", required=True, help="carpeta con los premio_<carpeta>.stl originales")
    ap.add_argument("--solo", default="", help="carpetas separadas por comas")
    ap.add_argument("--holgura", type=float, default=A.HOLGURA)
    a = ap.parse_args()
    solo = [s.strip() for s in a.solo.split(",") if s.strip()]
    ruta_inf = os.path.join(RAIZ, "comprobaciones", "informe.json")
    informe = json.load(open(ruta_inf, encoding="utf-8")) if os.path.exists(ruta_inf) and solo else {}
    for carpeta, nombre, titulo, escala in A.PREMIOS:
        if solo and carpeta not in solo:
            continue
        procesar(carpeta, nombre, titulo, escala, a.origen, a.holgura, informe)
    orden = [p[0] for p in A.PREMIOS]
    informe = {k: informe[k] for k in orden if k in informe}
    with open(ruta_inf, "w", encoding="utf-8") as fh:
        json.dump(informe, fh, ensure_ascii=False, indent=1)
    print("informe:", ruta_inf)


if __name__ == "__main__":
    main()
