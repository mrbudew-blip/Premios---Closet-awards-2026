# -*- coding: utf-8 -*-
"""
MVP DEL AÑO — figura v4: estatuilla dorada clásica, esculpida como UNA sola pieza.

Técnica ("arcilla digital"): cada parte del cuerpo es un volumen definido por una
función de distancia (negativa dentro, positiva fuera). Las partes se funden con
uniones suaves de radio controlado, como alisar arcilla con el dedo. Al final se
extrae la piel de todo el volumen (marching cubes) y se suaviza: el resultado es
una única superficie continua, sin piezas ni aristas de unión.

Salida: figura_v4.stl junto a este archivo. Escala 1, mm. Pies en z = 0, centrada
en XY, mirando hacia -Y. La derecha del personaje es -X.
La usa figura_v4.scad, y premio.scad la une a la base.

Uso:   python figura_v4.py              calidad final (malla de 0,1 mm)
       python figura_v4.py --res 0.25   prueba rápida
"""
import argparse
import os
import time

import numpy as np
import scipy.sparse as sp
from skimage.measure import marching_cubes

# =====================================================================
#  Medidas principales (escala 1, mm)
# =====================================================================
ALTURA = 80.0        # de los pies a la coronilla. MVP x1.4 -> ~112 mm
FIG_Y = 1.0          # desplaza todo hacia atrás para centrar la figura en Y
INCL_CABEZA = 4.0    # grados: barbilla ligeramente levantada
GIRO_PIES = 7.0      # grados: puntas de los pies hacia fuera
PELO_GROSOR = 0.8    # cuánto sobresale el pelo del cráneo (en la coronilla)
PELO_ONDAS = 14      # número de ondas del peinado (vuelta completa)
PELO_PROF = 0.30     # profundidad de las ondas del pelo
SURCO_DEDOS = 0.40   # profundidad de las líneas entre dedos
RES_FINAL = 0.10     # tamaño de la malla en la exportación final
SUAVIZADO = 6        # pasadas de suavizado (Taubin) sobre la piel

# Todas las coordenadas de abajo están pensadas para una figura de 80 mm;
# ALTURA las reescala de forma uniforme.
S = ALTURA / 80.0

# =====================================================================
#  Primitivas de distancia (trabajan con arrays de numpy)
# =====================================================================
FAR = 1.0e3          # "muy lejos": la parte no afecta a este trozo de volumen
MARGEN = 8.0         # margen para saltarse partes lejanas: SIEMPRE mayor que el mayor radio
                     # de fusión (6 mm); si no, aparecen escalones entre franjas de cálculo
_SLAB = [0.0, 0.0]   # rango z del trozo que se está evaluando


def _fuera(z0, z1):
    return z1 < _SLAB[0] - MARGEN or z0 > _SLAB[1] + MARGEN


def _lejos(a):
    return np.isscalar(a) and a >= FAR


def smin(a, b, k):
    """Unión suave: funde a y b con un redondeo de tamaño k (mm)."""
    if _lejos(b):
        return a
    if _lejos(a):
        return b
    k = np.maximum(k, 1e-4)
    h = np.maximum(k - np.abs(a - b), 0.0) / k
    return np.minimum(a, b) - h * h * k * 0.25


def hmin(a, b):
    if _lejos(b):
        return a
    if _lejos(a):
        return b
    return np.minimum(a, b)


def restar(a, b, k):
    """Resta suave: quita b de a con bordes redondeados de tamaño k."""
    if _lejos(b):
        return a
    return -smin(-a, b, k)


def cortar(a, b, k):
    """Intersección suave de a y b."""
    return -smin(-a, -b, k)


def elipsoide(p, c, r):
    if _fuera(c[2] - r[2], c[2] + r[2]):
        return FAR
    x = (p[0] - c[0]) / r[0]
    y = (p[1] - c[1]) / r[1]
    z = (p[2] - c[2]) / r[2]
    k0 = np.sqrt(x * x + y * y + z * z)
    k1 = np.sqrt((x / r[0]) ** 2 + (y / r[1]) ** 2 + (z / r[2]) ** 2)
    return k0 * (k0 - 1.0) / np.maximum(k1, 1e-6)


def cono_redondo(p, a, b, r1, r2):
    """Volumen que va de una esfera de radio r1 en a a otra de radio r2 en b."""
    if _fuera(min(a[2] - r1, b[2] - r2), max(a[2] + r1, b[2] + r2)):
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
    """Miembro orgánico: tramos que cambian de grosor, fundidos entre sí."""
    d = FAR
    for i in range(len(puntos) - 1):
        d = smin(d, cono_redondo(p, puntos[i], puntos[i + 1], radios[i], radios[i + 1]), k)
    return d


def rampa(z, z0, z1):
    """0 por debajo de z0, 1 por encima de z1, transición suave entre medias."""
    t = np.clip((z - z0) / (z1 - z0), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


# =====================================================================
#  Partes del cuerpo (coordenadas para 80 mm; s = +1 izquierda, -1 derecha)
# =====================================================================
def tronco(p):
    d = elipsoide(p, (0, 0.9, 59.5), (7.0, 4.1, 7.4))                       # caja torácica
    d = smin(d, elipsoide(p, (0, 0.4, 64.0), (7.6, 3.6, 2.6)), 6.0)          # línea de hombros y clavículas
    d = smin(d, elipsoide(p, (0, 0.5, 52.5), (5.7, 3.4, 5.8)), 6.0)          # cintura
    d = smin(d, elipsoide(p, (0, 0.8, 46.6), (5.6, 3.5, 4.6)), 5.0)          # pelvis
    for s in (-1, 1):
        d = smin(d, elipsoide(p, (s * 3.0, -0.6, 61.5), (3.6, 2.7, 2.6)), 2.5)    # pectoral (volumen suave)
        d = smin(d, elipsoide(p, (s * 3.2, 3.4, 62.0), (2.6, 1.4, 3.0)), 2.0)     # omóplato
        d = smin(d, elipsoide(p, (s * 2.9, 2.3, 43.2), (3.0, 2.5, 3.3)), 2.0)     # glúteo
        d = smin(d, cono_redondo(p, (s * 1.5, 1.4, 67.2), (s * 6.8, 1.0, 65.2), 1.6, 1.3), 2.2)  # trapecio
    d = restar(d, elipsoide(p, (0, 5.0, 57.5), (0.6, 1.0, 8.5)), 0.8)          # surco de la espalda
    return d


def cuello(p):
    return cono_redondo(p, (0, 0.7, 65.5), (0, 0.2, 71.2), 2.45, 2.1)


PIVOTE_CABEZA = (0.0, 0.2, 71.0)
CRANEO_C = (0.0, 0.6, 75.9)
CRANEO_R = (3.75, 4.5, 4.2)


def cabeza(p):
    """Devuelve (piel, pelo) de la cabeza, ya inclinada."""
    if _fuera(66.0, 82.0):
        return FAR, FAR
    a = np.radians(INCL_CABEZA)
    dy = p[1] - PIVOTE_CABEZA[1]
    dz = p[2] - PIVOTE_CABEZA[2]
    q = (p[0],
         PIVOTE_CABEZA[1] + dy * np.cos(a) - dz * np.sin(a),
         PIVOTE_CABEZA[2] + dy * np.sin(a) + dz * np.cos(a))

    d = elipsoide(q, CRANEO_C, CRANEO_R)                                     # cráneo
    d = smin(d, elipsoide(q, (0, -1.0, 74.4), (3.3, 3.2, 3.6)), 1.5)         # cara
    d = smin(d, elipsoide(q, (0, -0.9, 72.4), (2.9, 3.0, 2.1)), 1.4)         # mandíbula
    for s in (-1, 1):
        d = smin(d, elipsoide(q, (s * 2.6, 0.3, 72.6), (1.0, 1.0, 1.0)), 1.2)       # ángulo mandíbula
        d = smin(d, elipsoide(q, (s * 2.2, -2.8, 74.9), (1.1, 0.8, 0.8)), 1.0)      # pómulo
        d = smin(d, elipsoide(q, (s * 3.55, 0.5, 75.0), (0.55, 1.05, 1.55)), 0.6)   # oreja
    d = smin(d, elipsoide(q, (0, -3.3, 71.3), (1.2, 0.9, 0.9)), 1.0)         # barbilla
    for s in (-1, 1):
        d = smin(d, elipsoide(q, (s * 1.35, -3.6, 76.35), (1.2, 0.55, 0.42)), 0.8)    # ceja
        d = restar(d, elipsoide(q, (s * 1.4, -4.2, 75.6), (0.95, 0.65, 0.5)), 0.5)    # cuenca del ojo
        d = smin(d, elipsoide(q, (s * 1.4, -3.6, 75.5), (0.8, 0.45, 0.38)), 0.25)     # párpado
    d = smin(d, cono_redondo(q, (0, -3.95, 75.6), (0, -4.85, 73.9), 0.42, 0.55), 0.5)  # nariz
    for s in (-1, 1):
        d = smin(d, elipsoide(q, (s * 0.5, -4.35, 73.85), (0.42, 0.42, 0.42)), 0.3)   # aletas de la nariz
    d = smin(d, elipsoide(q, (0, -4.05, 72.85), (1.05, 0.45, 0.32)), 0.35)   # labio superior
    d = smin(d, elipsoide(q, (0, -3.95, 72.30), (0.90, 0.45, 0.33)), 0.35)   # labio inferior
    d = restar(d, elipsoide(q, (0, -4.45, 72.58), (1.15, 0.6, 0.15)), 0.15)  # línea de la boca

    # Pelo: casquete continuo sobre el cráneo, por encima de la línea del pelo,
    # recortado alrededor de las orejas y con ondas peinadas hacia atrás.
    pend = -0.573                                   # línea del pelo: alta en la frente, baja en la nuca
    linea = (q[2] - (77.4 + pend * (q[1] + 3.9))) / np.sqrt(1 + pend * pend)
    # el pelo es fino en el borde y gana volumen hacia arriba: sin escalón de "visera"
    grosor = 0.3 + (PELO_GROSOR - 0.3) * rampa(linea, 0.0, 2.5)
    casco = elipsoide(q, CRANEO_C, CRANEO_R) - grosor
    pelo = cortar(casco, -linea, 0.3)
    for s in (-1, 1):
        pelo = restar(pelo, elipsoide(q, (s * 3.9, 0.4, 74.6), (2.2, 2.0, 2.2)), 0.4)
    # ondas peinadas hacia atrás; empiezan detrás de la línea del pelo para que
    # el borde quede limpio y continuo
    ang = np.arctan2(q[2] - CRANEO_C[2], q[0])
    radio = np.sqrt(q[0] ** 2 + (q[2] - CRANEO_C[2]) ** 2)       # en la nuca las ondas convergen:
    desv = rampa(linea, 0.6, 2.2) * rampa(radio, 1.2, 2.6)       # se desvanecen antes de afilarse
    pelo = pelo + PELO_PROF * desv * (0.5 + 0.5 * np.cos(PELO_ONDAS * ang))
    return d, pelo


CODO = (12.0, 1.8, 52.4)       # codo (x se refleja a cada lado)
MUNECA = (3.6, -4.5, 56.4)     # muñeca


def brazo(p, s):
    codo = (s * CODO[0], CODO[1], CODO[2])
    muneca = (s * MUNECA[0], MUNECA[1], MUNECA[2])
    d = elipsoide(p, (s * 8.4, 0.6, 63.6), (2.2, 2.4, 2.6))                  # deltoides
    d = smin(d, tubo(p, [(s * 8.6, 0.7, 63.4), (s * 10.8, 1.0, 58.3), codo],
                     [2.3, 2.15, 1.75], 2.0), 2.0)                          # brazo
    d = smin(d, tubo(p, [codo, (s * 9.6, -0.3, 53.6), (s * 7.4, -2.0, 54.7), muneca],
                     [1.75, 1.95, 1.8, 1.25], 2.0), 1.4)                    # antebrazo
    return d


def manos(p):
    """Puño derecho cubierto por la mano izquierda, sobre el pecho."""
    if _fuera(53.0, 61.0):
        return FAR
    d = elipsoide(p, (-1.1, -4.8, 56.9), (1.8, 1.6, 2.1))                    # puño derecho
    izq = elipsoide(p, (0.2, -6.1, 56.9), (2.6, 0.95, 2.0))                  # mano izquierda
    izq = smin(izq, cono_redondo(p, (3.6, -4.5, 56.4), (2.0, -5.6, 56.9), 1.15, 1.0), 0.8)
    d = smin(d, izq, 0.5)
    d = smin(d, cono_redondo(p, (1.9, -5.1, 58.3), (0.1, -4.9, 58.85), 0.7, 0.65), 0.6)   # pulgar
    return d


def surcos_dedos(p):
    d = FAR
    for z in (56.05, 57.0, 57.95):
        d = hmin(d, elipsoide(p, (-1.2, -7.05, z), (1.6, 0.45, 0.16)))
    return d


CADERA = (3.1, 0.6, 43.0)
RODILLA = (4.0, -0.2, 22.4)
TOBILLO = (4.9, 0.65, 3.4)


def pie(p, s):
    if _fuera(-1.0, 5.0):
        return FAR
    g = np.radians(s * GIRO_PIES)
    dx, dy = p[0] - s * TOBILLO[0], p[1] - TOBILLO[1]
    q = (dx * np.cos(g) + dy * np.sin(g), -dx * np.sin(g) + dy * np.cos(g), p[2])
    d = elipsoide(q, (0, 1.0, 1.1), (1.45, 1.7, 1.55))                       # talón
    d = smin(d, elipsoide(q, (0, -4.9, 0.55), (1.75, 2.8, 1.1)), 1.2)        # planta y dedos
    d = smin(d, cono_redondo(q, (0, -0.2, 2.7), (0, -4.4, 1.15), 1.45, 1.0), 1.2)  # empeine
    # planta completa apoyada: sin hueco bajo el arco (evita túneles finos sobre la base)
    d = smin(d, elipsoide(q, (0, -2.1, 0.1), (1.45, 4.6, 0.6)), 0.8)
    return d


def pierna(p, s):
    """Muslo y pierna como dos volúmenes largos; los músculos, fundidos encima."""
    c = (s * CADERA[0], CADERA[1], CADERA[2])
    r = (s * RODILLA[0], RODILLA[1], RODILLA[2])
    t = (s * TOBILLO[0], TOBILLO[1], TOBILLO[2])
    d = smin(cono_redondo(p, c, r, 3.4, 2.25), cono_redondo(p, r, t, 2.25, 1.45), 1.2)
    d = smin(d, elipsoide(p, (s * 4.1, -0.6, 32.0), (2.6, 2.9, 8.5)), 2.5)     # muslo (delante)
    d = smin(d, elipsoide(p, (s * 4.0, 1.3, 32.5), (2.5, 2.5, 8.0)), 2.5)      # muslo (detrás)
    d = smin(d, elipsoide(p, (s * 4.35, 1.1, 15.0), (2.2, 2.1, 5.5)), 2.5)     # gemelo
    d = smin(d, elipsoide(p, (s * 4.0, -2.0, 22.6), (1.0, 0.6, 1.1)), 1.0)     # rodilla
    d = smin(d, pie(p, s), 1.2)
    return d


def campo(X, Y, Z):
    """Distancia a la superficie de la figura (negativa dentro)."""
    p = (X, Y, Z)
    d = tronco(p)
    d = smin(d, cuello(p), 2.5)
    piel, pelo = cabeza(p)
    d = smin(d, piel, 1.2)
    d = hmin(d, pelo)

    # Brazos: se funden con el hombro, pero quedan separados del costado.
    brazos = hmin(brazo(p, 1), brazo(p, -1))
    d = smin(d, brazos, 0.3 + 1.9 * rampa(Z, 57.5, 60.5))
    # Manos: bien soldadas a las muñecas y al pecho (sin rendijas finas para la resina).
    d = smin(d, manos(p), 1.1)

    # Piernas: se funden con la cadera; por debajo de la entrepierna quedan separadas.
    k_pierna = 3.0 * rampa(Z, 31.0, 37.0)
    d = smin(d, pierna(p, 1), k_pierna)
    d = smin(d, pierna(p, -1), k_pierna)

    d = restar(d, surcos_dedos(p), 0.12)
    # surco de sombra entre los muslos: las piernas se leen separadas desde la ingle
    d = restar(d, elipsoide(p, (0, -3.4, 35.5), (0.7, 1.6, 4.5)), 0.9)
    return np.maximum(d, -Z)                    # planta de los pies plana en z = 0


# =====================================================================
#  Volumen -> piel -> STL
# =====================================================================
def evaluar(res):
    x0, x1 = -15.5 * S, 15.5 * S
    y0, y1 = -9.5 * S, 9.5 * S
    z0, z1 = -0.8 * S, 82.0 * S
    xs = np.arange(x0, x1 + res, res, dtype=np.float32)
    ys = np.arange(y0, y1 + res, res, dtype=np.float32)
    zs = np.arange(z0, z1 + res, res, dtype=np.float32)
    vol = np.empty((len(xs), len(ys), len(zs)), np.float32)
    X = (xs / S)[:, None, None]
    Y = ((ys - FIG_Y) / S)[None, :, None]
    paso = max(8, int(round(6.0 / res)))
    for k0 in range(0, len(zs), paso):
        zc = zs[k0:k0 + paso]
        _SLAB[0], _SLAB[1] = float(zc[0] / S), float(zc[-1] / S)
        d = campo(X, Y, (zc / S)[None, None, :]) * S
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


def guardar_stl(ruta, v, f):
    t = v[f].astype(np.float32)
    nrm = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
    nrm /= np.maximum(np.linalg.norm(nrm, axis=1, keepdims=True), 1e-12)
    reg = np.zeros(len(f), dtype=[("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")])
    reg["n"], reg["v"] = nrm, t
    with open(ruta, "wb") as fh:
        fh.write(b"Closet Awards - figura v4".ljust(80, b" "))
        fh.write(np.uint32(len(f)).tobytes())
        fh.write(reg.tobytes())


def revisar(pared_min=1.2, hueco_min=0.6, res=0.2):
    """Comprueba la imprimibilidad: paredes finas y rendijas estrechas (escala 1).
    Desde cada punto de la piel se avanza hacia dentro (grosor) y hacia fuera (hueco)."""
    vol, origen = evaluar(res)
    v, f, n, _ = marching_cubes(vol, level=0.0, spacing=(res,) * 3, gradient_direction="ascent")
    v += np.array(origen)
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
    n = -n if np.mean(np.einsum("ij,ij->i", n, v - v.mean(axis=0))) < 0 else n   # normales hacia fuera
    _SLAB[0], _SLAB[1] = -10.0, 100.0

    def f_campo(pts):
        return campo(pts[:, 0] / S, (pts[:, 1] - FIG_Y) / S, pts[:, 2] / S) * S

    sel = v[:, 2] > 0.3                         # la planta apoya en la base: no cuenta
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


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--res", type=float, default=RES_FINAL, help="tamaño de malla en mm")
    ap.add_argument("--out", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "figura_v4.stl"))
    ap.add_argument("--revisar", action="store_true", help="solo revisar paredes finas y rendijas")
    args = ap.parse_args()
    if args.revisar:
        revisar()
        return

    t0 = time.time()
    vol, origen = evaluar(args.res)
    t1 = time.time()
    v, f, _, _ = marching_cubes(vol, level=0.0, spacing=(args.res,) * 3, allow_degenerate=False)
    v += np.array(origen)
    v = suavizar(v, f, SUAVIZADO)
    # orientar las caras hacia fuera (volumen positivo)
    t = v[f]
    vol_signo = np.einsum("ij,ij->i", t[:, 0], np.cross(t[:, 1], t[:, 2])).sum() / 6.0
    if vol_signo < 0:
        f = f[:, ::-1]
    guardar_stl(args.out, v, f)
    t2 = time.time()
    mn, mx = v.min(axis=0), v.max(axis=0)
    print(f"Volumen evaluado en {t1 - t0:.1f} s; malla y STL en {t2 - t1:.1f} s")
    print(f"Triángulos: {len(f):,}   Volumen: {abs(vol_signo):.0f} mm3")
    print(f"Medidas: {mx[0] - mn[0]:.1f} x {mx[1] - mn[1]:.1f} x {mx[2] - mn[2]:.1f} mm  "
          f"x[{mn[0]:.1f},{mx[0]:.1f}] y[{mn[1]:.1f},{mx[1]:.1f}] z[{mn[2]:.2f},{mx[2]:.1f}]")
    print(f"STL -> {args.out}")


if __name__ == "__main__":
    main()
