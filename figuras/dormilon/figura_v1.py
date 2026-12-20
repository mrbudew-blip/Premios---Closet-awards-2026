# -*- coding: utf-8 -*-
"""
EL QUE SE DUERME EN LLAMADA — figura v1: persona dormida en una cama, con el móvil.

Composición (vista de frente, la placa mira a -Y):
  - Cama tipo trineo a lo largo de X: cabecero curvado a la izquierda (-X), piecero más
    bajo a la derecha (+X), bastidor macizo con "patas" sugeridas por un rebaje suave.
  - Colchón mullido, almohada con las esquinas pellizcadas.
  - Persona boca arriba, cabeza en la almohada girada hacia el público (y hacia el móvil),
    ojos cerrados, boca relajada. Manta hasta el pecho con el embozo doblado y pliegues
    que caen por el lado de delante.
  - Móvil apoyado contra la almohada, con la pantalla de llamada mirando al frente.
  - "Zz" en relieve en la cara interior del cabecero.

Excepción a la norma "sin cara" de CLAUDE.md: el usuario pidió ojos cerrados y expresión
relajada (rasgos mínimos: párpados, nariz y boca).

Salida: figura_v1.stl junto a este archivo. Escala 1, mm. Apoyo en z = 0, centrada.
Uso:   python figura_v1.py  (final) · --res 0.25 (prueba) · --revisar (grosores)
"""
import os
import sys

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "..", "lib"))
import escultura as esc   # noqa: E402
from escultura import smin, restar, hmin, cortar, elip   # noqa: E402

RES_FINAL = 0.1
SUAVIZADO = 5

# =====================================================================
#  Medidas principales (mm, escala 1)
# =====================================================================
MEDIO_LARGO = 22.0        # bastidor: de -22 a 22 en X (los tableros lo tapan por los extremos)
MEDIO_ANCHO = 10.2        # bastidor: de -10,2 a 10,2 en Y
ALTO_BASTIDOR = 5.2
COLCHON_ARRIBA = 8.7      # altura de la cara de arriba del colchón
MANTA_DESDE = -10.0       # la manta empieza aquí (a la altura del pecho)
MANTA_ANCHO = 10.55       # lo que cuelga la manta por los lados (medio ancho)
GIRO_CABEZA = 52.0        # grados que gira la cara hacia el público
CABEZA = (-16.4, 1.2, 14.9)


def caja(p, c, h, r):
    """Bloque redondeado (solo se usa por dentro)."""
    qx = np.abs(p[0] - c[0]) - (h[0] - r)
    qy = np.abs(p[1] - c[1]) - (h[1] - r)
    qz = np.abs(p[2] - c[2]) - (h[2] - r)
    fuera_ = np.sqrt(np.maximum(qx, 0) ** 2 + np.maximum(qy, 0) ** 2 + np.maximum(qz, 0) ** 2)
    return fuera_ + np.minimum(np.maximum(np.maximum(qx, qy), qz), 0.0) - r


def extruir(d2, y, medio, redondeo):
    """Lleva un perfil 2D (distancia d2) a lo largo de Y, con los extremos redondeados."""
    q1 = d2 + redondeo
    q2 = np.abs(y) - medio + redondeo
    return (np.sqrt(np.maximum(q1, 0) ** 2 + np.maximum(q2, 0) ** 2)
            + np.minimum(np.maximum(q1, q2), 0.0) - redondeo)


# =====================================================================
#  Cama
# =====================================================================
CAB_LINEA = esc.bezier([(-22.5, -1.0), (-22.5, 13.0), (-22.2, 19.6), (-23.1, 22.0)], 28)
PIE_LINEA = esc.bezier([(22.5, -1.0), (22.5, 8.5), (22.2, 12.6), (23.1, 14.6)], 24)


def tablero(p, linea, medio, corona):
    """Cabecero o piecero: perfil curvo (cama trineo) con el borde de arriba en arco."""
    x, y, z = p
    ze = z - corona * (1.0 - (y / medio) ** 2) * esc.rampa(z, 6.0, 18.0)
    S, T = np.broadcast_arrays(x, ze)
    dist, u = esc.distancia_a_linea(S, T, linea)
    r = 1.45 - 0.25 * np.sin(np.pi * u) + 0.3 * esc.rampa(u, 0.78, 1.0)   # remate enrollado
    return extruir(dist - r, y, medio, 0.9)


def superficie_cabecero(z):
    """x de la cara interior del cabecero a la altura z (para pegar el relieve Zz)."""
    lx, lz = CAB_LINEA[:, 0], CAB_LINEA[:, 1]
    return np.interp(z, lz, lx) + 1.25


def letra_z(S, T, u0, v0, ancho, alto):
    linea = [(u0, v0 + alto), (u0 + ancho, v0 + alto), (u0, v0), (u0 + ancho, v0)]
    return esc.distancia_a_linea(S, T, linea)[0]


def zetas(p):
    """'Zz' en relieve sobre la cara interior del cabecero (se lee desde los pies de la cama)."""
    x, y, z = p
    S, T = np.broadcast_arrays(y, z)
    g = np.minimum(letra_z(S, T, 5.0, 15.8, 1.5, 1.9), letra_z(S, T, 7.0, 17.5, 2.0, 2.8)) - 0.55
    dx = np.abs(x - superficie_cabecero(z)) - 0.65
    q1, q2 = g + 0.3, dx + 0.3
    return np.sqrt(np.maximum(q1, 0) ** 2 + np.maximum(q2, 0) ** 2) + np.minimum(np.maximum(q1, q2), 0) - 0.3


def cama(p):
    x, y, z = p
    d = caja(p, (0.0, 0.0, 2.1), (MEDIO_LARGO, MEDIO_ANCHO, 3.1), 0.9)        # bastidor
    for s in (1.0, -1.0):                                                     # rebaje entre patas
        d = restar(d, caja(p, (0.0, s * MEDIO_ANCHO, 1.3), (18.8, 0.75, 2.3), 0.6), 0.3)
    colchon = caja(p, (0.0, 0.0, COLCHON_ARRIBA - 2.0), (21.7, 9.7, 2.0), 1.6)
    d = smin(d, colchon, 0.7)
    d = smin(d, tablero(p, CAB_LINEA, 10.3, 1.6), 0.8)
    d = smin(d, tablero(p, PIE_LINEA, 10.3, 0.9), 0.8)
    d = smin(d, zetas(p), 0.25)
    return d


def almohada(p):
    c = (-17.2, 0.9, COLCHON_ARRIBA + 1.6)
    a, b, h = 4.6, 7.6, 2.35
    lx, ly, lz = np.abs(p[0] - c[0]) / a, np.abs(p[1] - c[1]) / b, np.abs(p[2] - c[2]) / h
    f = ((lx ** 4 + ly ** 4) ** 0.5 + lz ** 2) ** 0.5
    return (f - 1.0) * h * 0.9


# =====================================================================
#  Persona
# =====================================================================
_g = np.radians(GIRO_CABEZA)
EJE_U = np.array([1.0, 0.0, 0.0])                       # de la coronilla a la barbilla
EJE_W = np.array([0.0, -np.sin(_g), np.cos(_g)])        # hacia donde mira la cara
EJE_V = np.array([0.0, np.cos(_g), np.sin(_g)])         # de una oreja a la otra


def cabeza_base(q):
    a, b, c = q
    d = elip(q, (-0.5, 0.0, -0.4), (3.1, 2.6, 2.8))                 # cráneo
    d = smin(d, elip(q, (0.9, 0.0, 0.6), (2.3, 2.1, 2.3)), 1.2)      # cara
    d = smin(d, elip(q, (2.0, 0.0, 0.5), (1.35, 1.7, 1.8)), 1.0)     # mandíbula
    d = smin(d, elip(q, (2.95, 0.0, 1.15), (0.6, 0.9, 0.85)), 0.6)   # barbilla
    d = smin(d, esc.cono_redondo(q, (0.15, 0.0, 2.4), (1.2, 0.0, 2.75), 0.5, 0.62), 0.6)   # nariz
    for s in (1.0, -1.0):
        d = smin(d, elip(q, (0.45, s * 2.5, -0.55), (1.05, 0.45, 0.75)), 0.45)              # orejas
    return d


def _f1(q):
    a = np.asarray(q, float).reshape(3, 1)
    return float(cabeza_base((a[0], a[1], a[2]))[0])


def sobre_piel(a, b, fuera):
    """Punto de la piel de la cara en (a, b), visto de frente, desplazado 'fuera' por la normal."""
    ts = np.arange(4.5, -1.0, -0.05)
    i = next(i for i, t in enumerate(ts) if _f1((a, b, t)) < 0)
    lo, hi = ts[i - 1], ts[i]
    for _ in range(30):
        m = (lo + hi) / 2
        lo, hi = (lo, m) if _f1((a, b, m)) < 0 else (m, hi)
    p = np.array([a, b, (lo + hi) / 2])
    e = 1e-3
    n = np.array([_f1(p + [e, 0, 0]) - _f1(p - [e, 0, 0]), _f1(p + [0, e, 0]) - _f1(p - [0, e, 0]),
                  _f1(p + [0, 0, e]) - _f1(p - [0, 0, e])])
    return p + n / np.linalg.norm(n) * fuera


# párpados cerrados: arco suave hacia la barbilla (relajado)
OJOS = [[sobre_piel(a, s * b, -0.06) for a, b in esc.bezier([(0.05, 0.45), (0.5, 1.0), (0.05, 1.6)], 9)]
        for s in (1.0, -1.0)]
BOCA = [sobre_piel(a, b, -0.05) for a, b in esc.bezier([(2.2, -0.75), (2.32, 0.0), (2.2, 0.75)], 7)]


def surco(q, pts, r):
    d = esc.FAR
    for i in range(len(pts) - 1):
        d = hmin(d, esc.cono_redondo(q, tuple(pts[i]), tuple(pts[i + 1]), r, r))
    return d


def cabeza(q):
    a, b, c = q
    d = cabeza_base(q)
    # pelo: un casquete liso sobre la coronilla y la nuca, con un escalón suave en la frente
    pelo = elip(q, (-0.75, 0.0, -0.5), (3.25, 2.78, 2.98))
    pelo = cortar(pelo, a - (-0.75 - 0.3 * c + 0.25 * b * b), 0.35)
    d = smin(d, pelo, 0.3)
    for ojo in OJOS:
        d = restar(d, surco(q, ojo, 0.42), 0.15)
    d = restar(d, surco(q, BOCA, 0.32), 0.12)
    return d


def persona(p):
    x, y, z = p
    q = esc.a_local(p, CABEZA, EJE_U, EJE_V, EJE_W)
    d = cabeza(q)
    cuello_a = np.array(CABEZA) + EJE_U * 1.9 - EJE_W * 0.6
    d = smin(d, esc.cono_redondo(p, tuple(cuello_a), (-11.2, 0.8, 11.2), 1.5, 1.9), 1.0)
    pecho = elip(p, (-10.4, 0.8, 10.0), (2.4, 4.8, 2.3))
    for s in (1.0, -1.0):
        pecho = smin(pecho, elip(p, (-10.2, 0.8 + s * 3.9, 10.2), (1.8, 1.5, 1.6)), 2.2)   # hombros
    d = smin(d, pecho, 1.0)
    # la almohada sube a tocar el cuello: sin túnel bajo la nuca
    d = smin(d, elip(p, (-12.9, 1.0, 10.9), (1.9, 1.7, 1.3)), 0.9)
    return d


def manta(p):
    x, y, z = p
    d = caja(p, ((MANTA_DESDE + 21.3) / 2, 0.0, 6.9), ((21.3 - MANTA_DESDE) / 2, MANTA_ANCHO, 2.75), 1.2)
    # el cuerpo debajo de la manta
    cuerpo = elip(p, (-3.6, 0.7, 9.6), (7.0, 5.4, 3.4))                         # tronco
    cuerpo = smin(cuerpo, elip(p, (3.6, 0.7, 9.6), (4.6, 4.4, 2.8)), 2.5)       # caderas
    for s in (1.0, -1.0):
        cuerpo = smin(cuerpo, esc.huso(p, (5.0, 0.7 + s * 1.5, 9.8), (17.4, 0.7 + s * 1.8, 9.6), 1.9, 2.0), 3.0)
        cuerpo = smin(cuerpo, elip(p, (18.0, 0.7 + s * 1.9, 10.7), (1.3, 1.5, 2.3)), 2.0)   # pies
    d = smin(d, cuerpo, 3.5)
    # pliegues que caen por los lados
    lado = (esc.rampa(np.abs(y), 9.6, MANTA_ANCHO) * (1.0 - esc.rampa(z, 7.6, 9.4))
            * esc.rampa(x, -5.0, -2.0) * (1.0 - esc.rampa(x, 17.0, 20.0)))
    d = d + (0.13 * np.sin(2 * np.pi * (x - 1.0) / 7.3) + 0.09 * np.sin(2 * np.pi * (x + 2.0) / 4.1)) * lado
    # embozo: la sábana doblada sobre el pecho
    d = hmin(d, cortar(d - 0.45, x - (MANTA_DESDE + 2.0), 0.4))
    return cortar(d, MANTA_DESDE - x, 0.6)


# =====================================================================
#  Móvil apoyado en la almohada
# =====================================================================
_t = np.radians(38.0)
MOV_A = np.array([1.0, 0.0, 0.0])
MOV_B = np.array([0.0, np.cos(_t), np.sin(_t)])          # sube por el móvil
MOV_N = np.array([0.0, -np.sin(_t), np.cos(_t)])         # sale de la pantalla
MOV_C = np.array([-14.2, -8.7, COLCHON_ARRIBA]) + MOV_B * 1.8 + MOV_N * 0.85


def movil(p):
    q = esc.a_local(p, MOV_C, MOV_A, MOV_B, MOV_N)
    d = caja(q, (0, 0, 0), (3.5, 1.8, 0.95), 0.8)
    d = restar(d, caja(q, (0, 0, 1.0), (2.8, 1.18, 0.45), 0.35), 0.1)            # pantalla
    d = smin(d, elip(q, (-1.35, 0.0, 0.6), (0.62, 0.62, 0.33)), 0.12)            # foto del contacto
    d = smin(d, esc.cono_redondo(q, (0.65, -0.1, 0.6), (1.85, -0.1, 0.6), 0.34, 0.34), 0.12)   # botón de colgar
    return d


def campo(X, Y, Z):
    # sin recorte por franjas: hay piezas en ejes girados (su z no es la del mundo)
    esc._SLAB[0], esc._SLAB[1] = -1.0e4, 1.0e4
    p = (X, Y, Z)
    d = cama(p)
    d = smin(d, almohada(p), 0.8)
    d = smin(d, manta(p), 0.6)
    d = smin(d, persona(p), 1.1)
    d = smin(d, movil(p), 0.9)
    # relleno bajo el móvil (la sábana): sin hueco entre el móvil, el colchón y la almohada
    d = smin(d, elip(p, tuple(MOV_C - MOV_N * 0.9 - MOV_B * 0.2), (3.0, 1.5, 1.0)), 0.8)
    return np.maximum(d, -Z)


LIMITES = ((-26.0, 26.0), (-12.0, 12.0), (-0.8, 28.0))

if __name__ == "__main__":
    esc.principal(campo, LIMITES, "figura_v1.stl", res_final=RES_FINAL, suavizado=SUAVIZADO,
                  titulo="Closet Awards - Dormido en llamada v1", carpeta=AQUI)
