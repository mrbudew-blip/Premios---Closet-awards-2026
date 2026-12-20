# -*- coding: utf-8 -*-
"""
EL QUE SE DUERME EN LLAMADA — figura v2: la cama de la v1 puesta DE PIE (pedido del usuario).

Cambios respecto a la v1 (pedidos por el usuario):
  - La cama está de pie: apoyada en el piecero, con el cabecero arriba y la persona mirando
    al público. Se esculpe igual que la v1 ("ejes de la cama": x de la cabeza a los pies,
    y de lado a lado, z hacia arriba del colchón) y campo() gira el mundo a esos ejes.
  - La persona NO tiene cara (cabeza lisa: cráneo, plano de la cara, mandíbula y barbilla).
  - Las "Zz" pasan a la almohada, a la derecha de la cabeza (el cabecero ya no se ve de frente).
  - Cabecero más bajo (la cama cabe de fondo en la zona libre) y piecero recto: es el apoyo.

Salida: figura_v2.stl junto a este archivo. Escala 1, mm. Apoyo en z = 0, centrada.
Uso:   python figura_v2.py  (final) · --res 0.25 (prueba) · --revisar (grosores)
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
GIRO_CABEZA = 0.0         # la cara ya mira al público al estar la cama de pie
CABEZA = (-16.4, 0.2, 14.6)
PIE_X = 23.6              # x (ejes de la cama) del plano de apoyo: la cara de fuera del piecero
FONDO_Y = 10.5            # y del mundo donde queda la parte de abajo de la cama (la espalda del premio)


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
CAB_LINEA = esc.bezier([(-22.5, 1.0), (-22.5, 11.0), (-22.2, 16.0), (-23.1, 18.0)], 28)
PIE_LINEA = esc.bezier([(22.5, 1.0), (22.5, 6.0), (22.5, 10.0), (22.5, 14.0)], 24)   # recto: es el apoyo


def tablero(p, linea, medio, corona):
    """Cabecero o piecero: perfil curvo (cama trineo) con el borde de arriba en arco."""
    x, y, z = p
    ze = z - corona * (1.0 - (y / medio) ** 2) * esc.rampa(z, 6.0, 18.0)
    S, T = np.broadcast_arrays(x, ze)
    dist, u = esc.distancia_a_linea(S, T, linea)
    r = 1.45 - 0.25 * np.sin(np.pi * u) + 0.3 * esc.rampa(u, 0.78, 1.0)   # remate enrollado
    return extruir(dist - r, y, medio, 0.9)


ALMOHADA_C = (-17.2, 1.4, COLCHON_ARRIBA + 1.6)
ALMOHADA_R = (4.6, 7.8, 2.35)


def techo_almohada(x, y):
    """z de la cara de arriba de la almohada en (x, y) (para pegar el relieve Zz)."""
    lx = np.abs(x - ALMOHADA_C[0]) / ALMOHADA_R[0]
    ly = np.abs(y - ALMOHADA_C[1]) / ALMOHADA_R[1]
    return ALMOHADA_C[2] + ALMOHADA_R[2] * np.sqrt(np.maximum(1.0 - np.sqrt(lx ** 4 + ly ** 4), 0.0))


def letra_z(S, T, u0, v0, ancho, alto):
    linea = [(u0, v0 + alto), (u0 + ancho, v0 + alto), (u0, v0), (u0 + ancho, v0)]
    return esc.distancia_a_linea(S, T, linea)[0]


def zetas(p):
    """'Zz' en relieve sobre la almohada, a la derecha de la cabeza, subiendo hacia el cabecero.
    Se dibujan como se ven de frente: S hacia la derecha (y), T hacia arriba (-x)."""
    x, y, z = p
    S, T = np.broadcast_arrays(y, -x + 0 * z)
    g = np.minimum(letra_z(S, T, 4.0, 14.1, 1.3, 1.7), letra_z(S, T, 5.6, 16.4, 1.8, 2.5)) - 0.45
    n = z - techo_almohada(x, y)
    q1, q2 = g + 0.25, n - 0.55 + 0.25
    d = np.sqrt(np.maximum(q1, 0) ** 2 + np.maximum(q2, 0) ** 2) + np.minimum(np.maximum(q1, q2), 0) - 0.25
    return np.maximum(d, -n - 1.0)


def cama(p):
    x, y, z = p
    d = caja(p, (0.0, 0.0, 2.6), (MEDIO_LARGO, MEDIO_ANCHO, 2.6), 0.9)        # bastidor (su fondo es la espalda)
    for s in (1.0, -1.0):                                                     # rebaje entre patas
        d = restar(d, caja(p, (0.0, s * MEDIO_ANCHO, 1.3), (18.8, 0.75, 2.3), 0.6), 0.3)
    colchon = caja(p, (0.0, 0.0, COLCHON_ARRIBA - 2.0), (21.7, 9.7, 2.0), 1.6)
    d = smin(d, colchon, 0.7)
    d = smin(d, tablero(p, CAB_LINEA, 10.3, 1.2), 0.8)
    d = smin(d, tablero(p, PIE_LINEA, 10.3, 0.9), 0.8)
    return d


def almohada(p):
    c = ALMOHADA_C
    a, b, h = ALMOHADA_R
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
    return d


def cabeza(q):
    a, b, c = q
    d = cabeza_base(q)
    # sin cara (norma de la dirección artística). Pelo: un casquete liso sobre la coronilla y la nuca, con un escalón suave en la frente
    pelo = elip(q, (-0.75, 0.0, -0.5), (3.25, 2.78, 2.98))
    pelo = cortar(pelo, a - (-0.75 - 0.3 * c + 0.25 * b * b), 0.35)
    d = smin(d, pelo, 0.3)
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
    # sin recorte por franjas: todo se evalúa en los ejes de la cama (su z no es la del mundo)
    esc._SLAB[0], esc._SLAB[1] = -1.0e4, 1.0e4
    # mundo -> ejes de la cama: los pies abajo (z = 0), la cabeza arriba, el colchón mira al público
    x, y, z = PIE_X - Z, X, FONDO_Y - Y
    p = (x, y, z)
    d = cama(p)
    d = smin(d, almohada(p), 0.8)
    d = smin(d, manta(p), 0.6)
    d = smin(d, persona(p), 1.1)
    d = smin(d, movil(p), 0.9)
    # relleno bajo el móvil (la sábana): sin hueco entre el móvil, el colchón y la almohada
    d = smin(d, elip(p, tuple(MOV_C - MOV_N * 0.9 - MOV_B * 0.2), (3.0, 1.5, 1.0)), 0.8)
    d = smin(d, zetas(p), 0.2)
    d = cortar(d, -z, 0.5)            # espalda plana (el fondo de la cama) con el borde suave
    return np.maximum(d, -Z)          # apoyo plano en la base


LIMITES = ((-12.5, 12.5), (-12.0, 12.0), (-0.8, 50.0))

if __name__ == "__main__":
    esc.principal(campo, LIMITES, "figura_v2.stl", res_final=RES_FINAL, suavizado=SUAVIZADO,
                  titulo="Closet Awards - Dormido en llamada v2", carpeta=AQUI)
