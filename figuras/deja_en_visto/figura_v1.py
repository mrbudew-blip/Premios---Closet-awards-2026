# -*- coding: utf-8 -*-
"""
EL QUE MÁS DEJA EN VISTO — figura v1: burbuja de mensaje con el doble tick de "leído".

Composición (la placa mira a -Y):
  - Burbuja de chat de pie, de canto redondeado y caras abombadas (se "infla" a partir de
    su silueta, como las hojas del trébol: nada de placas planas).
  - La cola de la burbuja baja curvándose hasta la base y se ensancha en un pie: la burbuja
    "se posa" sobre su propia cola. Toda la pieza es una sola forma.
  - Dos ticks grandes en relieve en la cara delantera, protagonistas. El segundo tick se
    corta junto al primero con una separación limpia, como en el símbolo real, para que se
    lean como dos sin depender del color.

Salida: figura_v1.stl junto a este archivo. Escala 1, mm. Apoyo en z = 0, centrada.
Uso:   python figura_v1.py  (final) · --res 0.25 (prueba) · --revisar (grosores)
"""
import os
import sys

import numpy as np
from scipy import ndimage

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "..", "lib"))
import escultura as esc   # noqa: E402
from escultura import smin   # noqa: E402

RES_FINAL = 0.1
SUAVIZADO = 5

# =====================================================================
#  Medidas principales (mm, escala 1). La burbuja está en el plano XZ.
# =====================================================================
CENTRO = (1.2, 18.6)          # centro de la burbuja (x, z)
MEDIO_ANCHO = 21.4            # semiejes de la burbuja
MEDIO_ALTO = 12.2
CUADRADO = 3.6                # exponente: 2 = elipse; más = más rectangular
PLANO_Y = 1.35                # la burbuja se coloca aquí en Y (centra el conjunto con los ticks)

ANCHO_CANTO = 2.8             # ancho del canto redondeado
FRENTE_BORDE, FRENTE_CENTRO = 2.9, 4.4     # grosor de la mitad delantera (borde -> centro)
DORSO_BORDE, DORSO_CENTRO = 2.9, 3.8       # grosor de la mitad trasera
DIFUMINADO = 5.0              # cuánto se suaviza la silueta para el abombado

TICK_ANCHO = 4.0              # grosor del trazo de los ticks
TICK_ALTO = 2.2               # lo que sobresalen de la cara
TICK_HUECO = 1.15             # separación entre el primer tick y el corte del segundo
TICK_SEPARA = 8.6             # distancia entre los dos ticks
# primer tick: punta del trazo corto -> vértice -> punta del trazo largo
TICK = np.array([(-13.0, 18.6), (-7.9, 13.6), (3.6, 25.4)])
TICK_DESPLAZA = (1.55, -0.6)  # para centrar el conjunto sobre la burbuja

# Cola + pie: baja desde la parte de abajo de la burbuja hasta la base (polígono x, z)
COLA = [(-19.0, 10.5), (-17.6, 6.2), (-17.4, 3.0), (-18.6, 0.9), (-20.4, -1.0), (-5.2, -1.0),
        (-8.0, 0.9), (-9.4, 3.0), (-8.2, 5.6), (-2.0, 7.6)]


def _elipse(x, z, a, b):
    """Distancia (aproximada) a una elipse de semiejes a (en x) y b (en z)."""
    k0 = np.sqrt((x / a) ** 2 + (z / b) ** 2)
    k1 = np.sqrt((x / (a * a)) ** 2 + (z / (b * b)) ** 2)
    return k0 * (k0 - 1.0) / np.maximum(k1, 1e-6)


def _tablas():
    paso = 0.05
    ss = np.arange(-27.0, 27.0 + paso / 2, paso)
    tt = np.arange(-4.0, 34.0 + paso / 2, paso)
    S, T = np.meshgrid(ss, tt, indexing="ij")
    # silueta: burbuja (superelipse) + cola, con un redondeo grande en las esquinas de dentro
    f = (np.abs((S - CENTRO[0]) / MEDIO_ANCHO) ** CUADRADO
         + np.abs((T - CENTRO[1]) / MEDIO_ALTO) ** CUADRADO)
    from skimage.draw import polygon2mask
    poly = np.column_stack([(np.array(COLA)[:, 0] - ss[0]) / paso, (np.array(COLA)[:, 1] - tt[0]) / paso])
    mask = (f < 1.0) | polygon2mask(S.shape, poly)
    R = 2.6                                                   # cierre: rellena los rincones
    dil = ndimage.distance_transform_edt(~mask) * paso <= R
    mask = ndimage.distance_transform_edt(dil) * paso > R
    d_out = ndimage.distance_transform_edt(~mask) * paso
    d_in = ndimage.distance_transform_edt(mask) * paso
    # difuminado de 4 celdas (0,2 mm): sin él, los bordes casi rectos dejan escalones finos
    # de la rejilla que en el oro pulido se ven como rayas
    sdf = ndimage.gaussian_filter(np.where(mask, -d_in + paso / 2, d_out - paso / 2), 4.0)

    B = ndimage.gaussian_filter(mask.astype(np.float32), DIFUMINADO / paso)
    u = np.clip((B - 0.5) / (0.95 - 0.5), 0.0, 1.0)
    g = 1.0 - (1.0 - u) ** 2
    ff = FRENTE_BORDE + (FRENTE_CENTRO - FRENTE_BORDE) * g
    fb = DORSO_BORDE + (DORSO_CENTRO - DORSO_BORDE) * g
    pie = 1.6 * (1.0 - esc.rampa(T, 0.0, 6.0))       # el pie se ensancha hacia la base
    ff, fb = ff + pie, fb + pie

    # ticks: distancia 2D a cada trazo; el segundo se corta junto al largo del primero
    t1 = TICK + TICK_DESPLAZA
    t2 = t1 + (TICK_SEPARA, 0.0)
    d1, _ = esc.distancia_a_linea(S, T, t1)
    d2, _ = esc.distancia_a_linea(S, T, t2)
    q1 = d1 - TICK_ANCHO / 2
    # el segundo tick solo existe a la derecha del trazo largo del primero (con un hueco limpio)
    eje = (t1[2] - t1[1]) / np.linalg.norm(t1[2] - t1[1])
    lado = (S - t1[1][0]) * (-eje[1]) + (T - t1[1][1]) * eje[0]     # > 0 a la izquierda de la línea
    q2 = np.maximum(d2 - TICK_ANCHO / 2, lado + TICK_ANCHO / 2 + TICK_HUECO)
    ticks = ndimage.gaussian_filter(np.minimum(q1, q2), 1.5)

    s0, t0 = ss[0], tt[0]
    return (esc.Tabla2D(sdf, s0, t0, paso, crecer_fuera=True), esc.Tabla2D(ff, s0, t0, paso),
            esc.Tabla2D(fb, s0, t0, paso), esc.Tabla2D(ticks, s0, t0, paso, crecer_fuera=True))


T_DIST, T_FRENTE, T_DORSO, T_TICKS = _tablas()


def campo(X, Y, Z):
    S, T = np.broadcast_arrays(X + 1.2, Z)          # centra el conjunto en X
    d2, ff, fb, qt = T_DIST(S, T), T_FRENTE(S, T), T_DORSO(S, T), T_TICKS(S, T)
    n = PLANO_Y - Y                                  # hacia delante (hacia el público)
    e = -d2                                          # mm hacia dentro desde el borde
    canto = _elipse(ANCHO_CANTO - e, n, ANCHO_CANTO, np.where(n >= 0.0, ff, fb))
    caras = np.maximum(n - ff, -fb - n)
    d = np.where(e < ANCHO_CANTO, canto, caras)
    # ticks en relieve: sección de media elipse (un solo lomo continuo, sin doble contorno),
    # siguiendo el abombado de la cara
    hw = TICK_ANCHO / 2
    tk = _elipse(np.maximum(qt + hw, 0.0), n - ff, hw, TICK_ALTO)
    tk = np.maximum(tk, -(n - ff) - 1.0)            # solo por delante de la cara
    d = smin(d, tk, 0.6)
    return np.maximum(d, -Z)


LIMITES = ((-26.0, 26.0), (-10.0, 10.0), (-0.8, 33.0))

if __name__ == "__main__":
    esc.principal(campo, LIMITES, "figura_v1.stl", res_final=RES_FINAL, suavizado=SUAVIZADO,
                  titulo="Closet Awards - Deja en visto v1", carpeta=AQUI)
