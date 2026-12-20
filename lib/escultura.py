# -*- coding: utf-8 -*-
"""
Herramientas comunes para esculpir figuras en Python ("arcilla digital").

Cada parte de una figura es un volumen de distancia (negativo dentro, positivo fuera);
las partes se funden con uniones suaves (smin) y al final se extrae la piel con
marching cubes y se alisa. El resultado es una única superficie continua -> STL.

Uso desde figuras/<premio>/figura_vN.py:
    import os, sys
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "lib"))
    import escultura as esc
    ...
    esc.principal(campo, LIMITES, "figura_v1.stl", titulo="...")

Las piezas de la figura del MVP v5 (figuras/mvp/figura_v5.py) son el origen de estas
funciones; ese archivo sigue siendo independiente y no usa este módulo.
"""
import argparse
import os
import time

import numpy as np
import scipy.sparse as sp
from scipy import ndimage
from skimage.measure import marching_cubes

# =====================================================================
#  Recorte por franjas de z (para que el cálculo sea rápido)
# =====================================================================
FAR = 1.0e3          # "muy lejos": la parte no afecta a este trozo de volumen
MARGEN = 8.0         # margen para saltarse partes lejanas: SIEMPRE mayor que el mayor radio
                     # de fusión; si no, aparecen escalones entre franjas de cálculo
_SLAB = [0.0, 0.0]   # rango z del trozo que se está evaluando


def fuera(z0, z1):
    """True si una parte que ocupa z0..z1 no afecta a la franja que se está calculando."""
    return z1 < _SLAB[0] - MARGEN or z0 > _SLAB[1] + MARGEN


def lejos(a):
    return np.isscalar(a) and a >= FAR


# =====================================================================
#  Uniones
# =====================================================================
def smin(a, b, k):
    """Unión suave: funde a y b con un redondeo de tamaño k (mm)."""
    if lejos(b):
        return a
    if lejos(a):
        return b
    k = np.maximum(k, 1e-4)
    h = np.maximum(k - np.abs(a - b), 0.0) / k
    return np.minimum(a, b) - h * h * k * 0.25


def hmin(a, b):
    if lejos(b):
        return a
    if lejos(a):
        return b
    return np.minimum(a, b)


def restar(a, b, k):
    """Resta suave: quita b de a con bordes redondeados de tamaño k."""
    if lejos(b):
        return a
    return -smin(-a, b, k)


def cortar(a, b, k):
    """Intersección suave de a y b."""
    return -smin(-a, -b, k)


# =====================================================================
#  Volúmenes básicos (solo para usar por dentro, fundidos)
# =====================================================================
def elip(p, c, r):
    x = (p[0] - c[0]) / r[0]
    y = (p[1] - c[1]) / r[1]
    z = (p[2] - c[2]) / r[2]
    k0 = np.sqrt(x * x + y * y + z * z)
    k1 = np.sqrt((x / r[0]) ** 2 + (y / r[1]) ** 2 + (z / r[2]) ** 2)
    return k0 * (k0 - 1.0) / np.maximum(k1, 1e-6)


def elipsoide(p, c, r):
    if fuera(c[2] - r[2], c[2] + r[2]):
        return FAR
    return elip(p, c, r)


def cono_redondo(p, a, b, r1, r2):
    """Volumen que va de una esfera de radio r1 en a a otra de radio r2 en b."""
    if fuera(min(a[2] - r1, b[2] - r2), max(a[2] + r1, b[2] + r2)):
        return FAR
    ba = np.subtract(b, a, dtype=np.float64)
    l2 = float(ba @ ba)
    rr = r1 - r2
    a2 = l2 - rr * rr
    il2 = 1.0 / l2
    pax, pay, paz = p[0] - a[0], p[1] - a[1], p[2] - a[2]
    y = pax * ba[0] + pay * ba[1] + paz * ba[2]
    z = y - l2
    qx, qy, qz = pax * l2 - ba[0] * y, pay * l2 - ba[1] * y, paz * l2 - ba[2] * y
    x2 = qx * qx + qy * qy + qz * qz
    y2 = y * y * l2
    z2 = z * z * l2
    k = np.sign(rr) * rr * rr * x2
    d1 = np.sqrt(x2 + z2) * il2 - r2
    d2 = np.sqrt(x2 + y2) * il2 - r1
    d3 = (np.sqrt(np.maximum(x2 * a2 * il2, 0.0)) + y * rr) * il2 - r1
    return np.where(np.sign(z) * a2 * z2 > k, d1, np.where(np.sign(y) * a2 * y2 < k, d2, d3))


def tubo(p, puntos, radios, k):
    """Volumen orgánico a lo largo de una línea de puntos, con grosor variable."""
    d = FAR
    for i in range(len(puntos) - 1):
        d = smin(d, cono_redondo(p, puntos[i], puntos[i + 1], radios[i], radios[i + 1]), k)
    return d


def base_local(eje):
    """Ejes locales (u lateral, v fondo, w a lo largo) para un eje dado."""
    w = np.asarray(eje, float)
    w = w / np.linalg.norm(w)
    u = np.cross([0.0, 1.0, 0.0], w)
    if np.linalg.norm(u) < 1e-6:
        u = np.array([1.0, 0.0, 0.0])
    u = u / np.linalg.norm(u)
    v = np.cross(w, u)
    return u, v, w


def a_local(p, o, u, v, w):
    dx, dy, dz = p[0] - o[0], p[1] - o[1], p[2] - o[2]
    return (dx * u[0] + dy * u[1] + dz * u[2],
            dx * v[0] + dy * v[1] + dz * v[2],
            dx * w[0] + dy * w[1] + dz * w[2])


def superelipsoide(p, r, n):
    """Forma entre bola y bloque (n = 2 bola; cuanto mayor, más cuadrada). Coordenadas locales."""
    f = (np.abs(p[0] / r[0]) ** n + np.abs(p[1] / r[1]) ** n + np.abs(p[2] / r[2]) ** n) ** (1.0 / n)
    return (f - 1.0) * min(r)


def huso(p, a, b, r_lado, r_fondo, desplaza=(0.0, 0.0, 0.0), largo=1.0):
    """Volumen alargado orientado de a a b (largo = fracción de |ab|)."""
    a = np.asarray(a, float)
    b = np.asarray(b, float)
    c = (a + b) / 2.0 + np.asarray(desplaza, float)
    L = np.linalg.norm(b - a) * largo
    ext = max(L / 2.0, r_lado, r_fondo)
    if fuera(c[2] - ext, c[2] + ext):
        return FAR
    u, v, w = base_local(b - a)
    return elip(a_local(p, c, u, v, w), (0, 0, 0), (r_lado, r_fondo, L / 2.0))


def rampa(z, z0, z1):
    """0 por debajo de z0, 1 por encima de z1, transición suave entre medias."""
    t = np.clip((z - z0) / (z1 - z0), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def lerp(a, b, t):
    return tuple(np.asarray(a, float) + (np.asarray(b, float) - np.asarray(a, float)) * t)


def bezier(puntos, n):
    """n puntos de una curva de Bézier (cualquier grado) definida por sus puntos de control."""
    t = np.linspace(0.0, 1.0, n)[:, None]
    Q = [np.broadcast_to(np.asarray(p, float), (n, len(p))) for p in puntos]
    while len(Q) > 1:                           # algoritmo de De Casteljau
        Q = [(1 - t) * Q[i] + t * Q[i + 1] for i in range(len(Q) - 1)]
    return Q[0]


# =====================================================================
#  Tablas 2D: formas planas (siluetas) con grosor, para hojas, alas, placas...
# =====================================================================
class Tabla2D:
    """Valores sobre una rejilla 2D (coordenadas s, t) que se leen por interpolación.
    Fuera de la rejilla se devuelve el borde + la distancia al rectángulo (útil para
    distancias con signo)."""

    def __init__(self, valores, s0, t0, paso, crecer_fuera=False):
        self.v = np.ascontiguousarray(valores, np.float32)
        self.s0, self.t0, self.h = float(s0), float(t0), float(paso)
        self.s1 = self.s0 + (self.v.shape[0] - 1) * self.h
        self.t1 = self.t0 + (self.v.shape[1] - 1) * self.h
        self.crecer = crecer_fuera

    def __call__(self, s, t):
        s = np.asarray(s, np.float32)
        t = np.asarray(t, np.float32)
        sc = np.clip(s, self.s0, self.s1)
        tc = np.clip(t, self.t0, self.t1)
        val = ndimage.map_coordinates(self.v, [((sc - self.s0) / self.h).ravel(),
                                               ((tc - self.t0) / self.h).ravel()],
                                      order=1, mode="nearest").reshape(np.shape(sc))
        if self.crecer:
            val = val + np.hypot(s - sc, t - tc)
        return val


def silueta(contorno_st, s_lim, t_lim, paso):
    """Distancia con signo (negativa dentro) a una silueta cerrada dada como lista de
    puntos (s, t). Devuelve (Tabla2D de distancia, máscara, rejillas S, T)."""
    from skimage.draw import polygon2mask
    ss = np.arange(s_lim[0], s_lim[1] + paso / 2, paso)
    tt = np.arange(t_lim[0], t_lim[1] + paso / 2, paso)
    poly = np.column_stack([(np.asarray(contorno_st)[:, 0] - s_lim[0]) / paso,
                            (np.asarray(contorno_st)[:, 1] - t_lim[0]) / paso])
    mask = polygon2mask((len(ss), len(tt)), poly)
    d_fuera = ndimage.distance_transform_edt(~mask) * paso
    d_dentro = ndimage.distance_transform_edt(mask) * paso
    sdf = np.where(mask, -d_dentro + paso / 2, d_fuera - paso / 2)
    sdf = ndimage.gaussian_filter(sdf, 1.0)          # quita los escalones de la rejilla
    S, T = np.meshgrid(ss, tt, indexing="ij")
    return Tabla2D(sdf, ss[0], tt[0], paso, crecer_fuera=True), mask, S, T


def distancia_a_linea(S, T, linea):
    """Distancia de cada punto de la rejilla (S, T) a una polilínea [(s, t), ...] y el
    parámetro (0..1) a lo largo de la línea del punto más cercano."""
    L = np.asarray(linea, float)
    seg = L[1:] - L[:-1]
    largo = np.linalg.norm(seg, axis=1)
    acum = np.concatenate([[0.0], np.cumsum(largo)])
    best = np.full(S.shape, np.inf)
    u_best = np.zeros(S.shape)
    for i in range(len(seg)):
        ps, pt = S - L[i, 0], T - L[i, 1]
        u = np.clip((ps * seg[i, 0] + pt * seg[i, 1]) / max(largo[i] ** 2, 1e-12), 0.0, 1.0)
        d = np.hypot(ps - u * seg[i, 0], pt - u * seg[i, 1])
        m = d < best
        best = np.where(m, d, best)
        u_best = np.where(m, (acum[i] + u * largo[i]) / acum[-1], u_best)
    return best, u_best


# =====================================================================
#  Volumen -> piel -> STL
# =====================================================================
def evaluar(campo, limites, res):
    """Calcula el campo en una rejilla 3D, por franjas de z."""
    (x0, x1), (y0, y1), (z0, z1) = limites
    xs = np.arange(x0, x1 + res, res, dtype=np.float32)
    ys = np.arange(y0, y1 + res, res, dtype=np.float32)
    zs = np.arange(z0, z1 + res, res, dtype=np.float32)
    vol = np.empty((len(xs), len(ys), len(zs)), np.float32)
    X = xs[:, None, None]
    Y = ys[None, :, None]
    paso = max(8, int(round(6.0 / res)))
    for k0 in range(0, len(zs), paso):
        zc = zs[k0:k0 + paso]
        _SLAB[0], _SLAB[1] = float(zc[0]), float(zc[-1])
        d = campo(X, Y, zc[None, None, :])
        vol[:, :, k0:k0 + len(zc)] = np.broadcast_to(d, (len(xs), len(ys), len(zc)))
    return vol, (x0, y0, z0)


def suavizar(v, f, pasadas):
    """Suavizado de Taubin: alisa la piel sin encogerla."""
    n = len(v)
    i = np.concatenate([f[:, 0], f[:, 1], f[:, 2]])
    j = np.concatenate([f[:, 1], f[:, 2], f[:, 0]])
    A = sp.coo_matrix((np.ones(len(i)), (i, j)), shape=(n, n)).tocsr()
    A = A + A.T
    A.data[:] = 1.0
    W = sp.diags(1.0 / np.asarray(A.sum(axis=1)).ravel()) @ A
    v = v.astype(np.float64)
    for _ in range(pasadas):
        v = v + 0.50 * (W @ v - v)
        v = v - 0.53 * (W @ v - v)
    return v


def guardar_stl(ruta, v, f, titulo="Closet Awards"):
    t = v[f].astype(np.float32)
    nrm = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
    nrm /= np.maximum(np.linalg.norm(nrm, axis=1, keepdims=True), 1e-12)
    reg = np.zeros(len(f), dtype=[("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")])
    reg["n"], reg["v"] = nrm, t
    with open(ruta, "wb") as fh:
        fh.write(titulo.encode("ascii", "replace")[:80].ljust(80, b" "))
        fh.write(np.uint32(len(f)).tobytes())
        fh.write(reg.tobytes())


def generar(campo, limites, res, ruta, suavizado=6, titulo="Closet Awards"):
    """Campo -> malla alisada -> STL binario. Imprime medidas."""
    t0 = time.time()
    vol, origen = evaluar(campo, limites, res)
    t1 = time.time()
    v, f, _, _ = marching_cubes(vol, level=0.0, spacing=(res,) * 3, allow_degenerate=False)
    del vol
    v += np.array(origen)
    v = suavizar(v, f, suavizado)
    t = v[f]
    vol_signo = np.einsum("ij,ij->i", t[:, 0], np.cross(t[:, 1], t[:, 2])).sum() / 6.0
    if vol_signo < 0:                           # caras orientadas hacia fuera
        f = f[:, ::-1]
    guardar_stl(ruta, v, f, titulo)
    t2 = time.time()
    mn, mx = v.min(axis=0), v.max(axis=0)
    pie = v[v[:, 2] < 2.0]
    print(f"Volumen evaluado en {t1 - t0:.1f} s; malla y STL en {t2 - t1:.1f} s")
    print(f"Triángulos: {len(f):,}   Volumen: {abs(vol_signo):.0f} mm3")
    print(f"Medidas: {mx[0] - mn[0]:.1f} x {mx[1] - mn[1]:.1f} x {mx[2] - mn[2]:.1f} mm  "
          f"x[{mn[0]:.1f},{mx[0]:.1f}] y[{mn[1]:.1f},{mx[1]:.1f}] z[{mn[2]:.2f},{mx[2]:.1f}]")
    if len(pie):
        print(f"Apoyo (z < 2): x[{pie[:, 0].min():.1f},{pie[:, 0].max():.1f}] "
              f"y[{pie[:, 1].min():.1f},{pie[:, 1].max():.1f}]")
    print(f"STL -> {ruta}")
    return v, f


def revisar(campo, limites, pared_min=1.2, hueco_min=0.6, res=0.2, z_apoyo=0.3):
    """Imprimibilidad (escala 1): paredes finas y rendijas estrechas. Desde cada punto
    de la piel se avanza hacia dentro (grosor) y hacia fuera (hueco)."""
    vol, origen = evaluar(campo, limites, res)
    v, f, n, _ = marching_cubes(vol, level=0.0, spacing=(res,) * 3, gradient_direction="ascent")
    v += np.array(origen)
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
    n = -n if np.mean(np.einsum("ij,ij->i", n, v - v.mean(axis=0))) < 0 else n   # normales hacia fuera
    _SLAB[0], _SLAB[1] = -1.0e4, 1.0e4

    def f_campo(pts):
        return campo(pts[:, 0], pts[:, 1], pts[:, 2])

    sel = v[:, 2] > z_apoyo                     # lo que apoya en la base no cuenta
    v, n = v[sel], n[sel]
    fino = np.full(len(v), np.inf)
    rendija = np.full(len(v), np.inf)
    for t in np.arange(0.15, pared_min + 1e-6, 0.15):
        fino = np.where((f_campo(v - n * t) > 0) & np.isinf(fino), t, fino)
    for t in np.arange(0.15, hueco_min + 1e-6, 0.15):
        rendija = np.where((f_campo(v + n * t) < 0) & np.isinf(rendija), t, rendija)
    for nombre, m, lim in (("Paredes finas", fino, pared_min), ("Rendijas estrechas", rendija, hueco_min)):
        malos = np.isfinite(m)
        print(f"{nombre} (< {lim} mm): {int(malos.sum())} puntos de {len(v):,}")
        if malos.any():
            celdas, cuenta = np.unique(np.round(v[malos] / 2.0) * 2.0, axis=0, return_counts=True)
            for c, k in sorted(zip(celdas.tolist(), cuenta), key=lambda x: -x[1])[:12]:
                print(f"   cerca de x={c[0]:5.1f} y={c[1]:5.1f} z={c[2]:5.1f}: {k} puntos")


def principal(campo, limites, nombre_stl, res_final=0.12, suavizado=6, titulo="Closet Awards",
              carpeta=None):
    """Línea de comandos común:  (nada) calidad final · --res 0.25 prueba · --revisar."""
    ap = argparse.ArgumentParser()
    ap.add_argument("--res", type=float, default=res_final, help="tamaño de malla en mm")
    ap.add_argument("--out", default=os.path.join(carpeta or os.getcwd(), nombre_stl))
    ap.add_argument("--revisar", action="store_true", help="solo revisar paredes finas y rendijas")
    args = ap.parse_args()
    if args.revisar:
        revisar(campo, limites)
        return
    generar(campo, limites, args.res, args.out, suavizado, titulo)
