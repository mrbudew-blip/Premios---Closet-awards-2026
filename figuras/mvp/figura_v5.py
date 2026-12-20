# -*- coding: utf-8 -*-
"""
MVP DEL AÑO — figura v5: el campeón levanta la copa.

Pose (la de la imagen de referencia del usuario, con la copa): piernas abiertas y firmes,
pecho fuera, puño izquierdo en la cadera con el codo abierto y el brazo derecho
levantando una copa de trofeo por encima de la cabeza, sujeta por la base.
Estilo (norma de CLAUDE.md): oro liso tipo premio Oscar, sin cara ni detalles pequeños,
superficie continua sin formas de bola o tubo a la vista.

Técnica ("arcilla digital"): cada parte es un volumen de distancia (negativo dentro,
positivo fuera) y las partes se funden con uniones suaves. Al final se extrae la piel
(marching cubes) y se suaviza: una única superficie continua.

Salida: figura_v5.stl junto a este archivo. Escala 1, mm. Pies en z = 0, mirando a -Y.
La derecha del personaje es -X (el brazo de la copa queda a la izquierda de quien mira).
La usa figura_v5.scad, y premio.scad la une a la base.

Uso:   python figura_v5.py              calidad final
       python figura_v5.py --res 0.25   prueba rápida
       python figura_v5.py --revisar    busca paredes finas y rendijas estrechas
"""
import argparse
import os
import time

import numpy as np
import scipy.sparse as sp
from scipy.interpolate import PchipInterpolator
from skimage.measure import marching_cubes

# =====================================================================
#  Medidas principales (escala 1, mm)
# =====================================================================
ALTURA = 80.0        # de los pies a la coronilla (sin el brazo alzado). x1.4 -> 112 mm
FIG_Y = 0.6          # desplaza todo en Y para centrar la figura sobre la base
INCL_CABEZA = 7.0    # grados: barbilla levantada, actitud de campeón
GIRO_PIES = 16.0     # grados: puntas de los pies hacia fuera
RES_FINAL = 0.12     # tamaño de la malla en la exportación final
SUAVIZADO = 6        # pasadas de suavizado (Taubin) sobre la piel

# Copa (perfil de revolución: altura desde el arranque, dentro del puño -> radio).
# Tallo que sale del puño, un nudo suave y el cuenco.
COPA_H = [0.0, 1.0, 2.0, 3.2, 4.4, 5.4, 6.6, 8.0, 9.6, 11.2, 12.8, 14.4]
COPA_R = [1.6, 1.45, 1.2, 1.15, 1.35, 2.0, 3.3, 4.3, 5.0, 5.4, 5.65, 5.75]
COPA_PARED = 1.4     # grosor del borde de la copa (el hueco de arriba es poco profundo)
ASA_GRUESO = 0.8     # radio del "cordón" de las asas (1,6 mm de grosor a escala 1)

S = ALTURA / 80.0    # todas las coordenadas de abajo están pensadas para 80 mm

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


def _elip(p, c, r):
    x = (p[0] - c[0]) / r[0]
    y = (p[1] - c[1]) / r[1]
    z = (p[2] - c[2]) / r[2]
    k0 = np.sqrt(x * x + y * y + z * z)
    k1 = np.sqrt((x / r[0]) ** 2 + (y / r[1]) ** 2 + (z / r[2]) ** 2)
    return k0 * (k0 - 1.0) / np.maximum(k1, 1e-6)


def elipsoide(p, c, r):
    if _fuera(c[2] - r[2], c[2] + r[2]):
        return FAR
    return _elip(p, c, r)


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
    """Músculo: volumen alargado orientado de a a b (largo = fracción de |ab|)."""
    a = np.asarray(a, float)
    b = np.asarray(b, float)
    c = (a + b) / 2.0 + np.asarray(desplaza, float)
    L = np.linalg.norm(b - a) * largo
    ext = max(L / 2.0, r_lado, r_fondo)
    if _fuera(c[2] - ext, c[2] + ext):
        return FAR
    u, v, w = base_local(b - a)
    return _elip(a_local(p, c, u, v, w), (0, 0, 0), (r_lado, r_fondo, L / 2.0))


def rampa(z, z0, z1):
    """0 por debajo de z0, 1 por encima de z1, transición suave entre medias."""
    t = np.clip((z - z0) / (z1 - z0), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def lerp(a, b, t):
    return tuple(np.asarray(a, float) + (np.asarray(b, float) - np.asarray(a, float)) * t)


# =====================================================================
#  Tronco, cuello y cabeza (s = +1 izquierda del personaje, -1 derecha)
# =====================================================================
def tronco(p):
    d = elipsoide(p, (0, 0.7, 59.8), (7.5, 4.2, 7.3))                       # caja torácica
    d = smin(d, elipsoide(p, (0, 0.5, 64.0), (8.4, 3.6, 2.6)), 6.0)          # hombros y clavículas
    d = smin(d, elipsoide(p, (0, 0.6, 52.3), (4.9, 3.2, 5.6)), 6.0)          # cintura
    d = smin(d, elipsoide(p, (0, 0.8, 46.5), (5.35, 3.5, 4.6)), 5.0)         # pelvis
    for s in (-1, 1):
        alto = 0.5 if s < 0 else 0.0                                         # lado del brazo alzado: estirado
        d = smin(d, elipsoide(p, (s * 3.1, -0.9, 61.3 + alto), (3.8, 2.8, 2.7 + alto * 0.6)), 2.5)  # pectoral
        d = smin(d, elipsoide(p, (s * 3.7, 3.1, 62.0), (2.7, 1.3, 3.0)), 2.5)                       # omóplato
        d = smin(d, elipsoide(p, (s * 6.3, 1.7, 57.2), (2.3, 2.6, 5.2)), 3.0)                       # dorsal
        d = smin(d, elipsoide(p, (s * 2.9, 2.3, 43.2), (3.0, 2.5, 3.3)), 2.0)                       # glúteo
        d = smin(d, cono_redondo(p, (s * 1.5, 1.4, 67.0), (s * 7.0, 1.0, 65.0 + 2.4 * alto), 1.7, 1.3), 2.2)  # trapecio
    return d


def cuello(p):
    return cono_redondo(p, (0, 0.9, 65.0), (0, 0.3, 71.0), 2.9, 2.45)


PIVOTE_CABEZA = (0.0, 0.3, 71.0)


def cabeza(p):
    """Cabeza lisa y sin rasgos: solo la forma del cráneo, la mandíbula y el pelo."""
    if _fuera(66.0, 83.0):
        return FAR
    a = np.radians(INCL_CABEZA)
    dy = p[1] - PIVOTE_CABEZA[1]
    dz = p[2] - PIVOTE_CABEZA[2]
    q = (p[0],
         PIVOTE_CABEZA[1] + dy * np.cos(a) - dz * np.sin(a),
         PIVOTE_CABEZA[2] + dy * np.sin(a) + dz * np.cos(a))
    d = elipsoide(q, (0, 0.5, 75.8), (3.6, 4.2, 4.0))                        # cráneo
    d = smin(d, elipsoide(q, (0, -0.9, 74.4), (3.1, 3.0, 3.3)), 1.5)         # plano de la cara
    d = smin(d, elipsoide(q, (0, -0.8, 72.5), (2.7, 2.8, 1.9)), 1.4)         # mandíbula
    for s in (-1, 1):
        d = smin(d, elipsoide(q, (s * 2.4, 0.3, 72.7), (1.0, 1.0, 1.0)), 1.2)    # ángulo de la mandíbula
    d = smin(d, elipsoide(q, (0, -2.9, 71.5), (1.2, 0.9, 0.9)), 1.0)         # barbilla
    d = smin(d, elipsoide(q, (0, 0.8, 76.9), (3.75, 4.3, 3.3)), 2.0)         # volumen del pelo (sin bordes)
    return d


# =====================================================================
#  Brazos
# =====================================================================
HOMBRO_I = (8.9, 0.8, 63.4)      # brazo izquierdo (x+): puño en la cadera
CODO_I = (17.8, 3.2, 54.4)
MUNECA_I = (9.8, 1.0, 48.4)
PUNO_I = (7.5, 0.4, 47.5)

HOMBRO_D = (-8.7, 0.8, 64.9)     # brazo derecho (x-): levanta la copa
CODO_D = (-13.0, 0.2, 77.0)
MUNECA_D = (-14.0, -0.4, 87.0)


def brazo_izquierdo(p):
    d = elipsoide(p, (9.0, 0.8, 63.3), (2.3, 2.5, 2.7))                      # deltoides
    d = smin(d, tubo(p, [HOMBRO_I, lerp(HOMBRO_I, CODO_I, 0.5), CODO_I], [2.4, 2.3, 1.95], 2.0), 2.5)
    d = smin(d, huso(p, HOMBRO_I, CODO_I, 1.95, 2.05, (0, -0.4, 0), 0.7), 2.5)   # bíceps / tríceps
    d = smin(d, tubo(p, [CODO_I, lerp(CODO_I, MUNECA_I, 0.3), MUNECA_I], [1.9, 2.0, 1.4], 2.0), 2.0)
    d = smin(d, huso(p, CODO_I, lerp(CODO_I, MUNECA_I, 0.75), 1.7, 1.8, (0, 0, 0), 0.9), 2.5)  # antebrazo
    # codo: una sola masa que une brazo y antebrazo (sin "bolitas" vistas desde arriba)
    d = smin(d, huso(p, lerp(HOMBRO_I, CODO_I, 0.72), lerp(CODO_I, MUNECA_I, 0.3), 1.9, 2.0,
                     (0.35, 0.2, 0.0), 1.0), 2.0)
    return d


def puno_izquierdo(p):
    """Puño apoyado en la cadera (liso, sin dedos)."""
    d = huso(p, (8.6, 0.8, 48.9), (6.9, 0.2, 46.2), 1.75, 2.0, largo=1.15)
    return d


def brazo_derecho(p):
    d = elipsoide(p, (-8.9, 0.8, 65.6), (2.3, 2.6, 3.0))                     # deltoides (brazo arriba)
    d = smin(d, tubo(p, [HOMBRO_D, lerp(HOMBRO_D, CODO_D, 0.5), CODO_D], [2.4, 2.3, 1.95], 2.0), 2.5)
    d = smin(d, huso(p, HOMBRO_D, CODO_D, 2.0, 2.1, (0.2, -0.4, 0), 0.7), 2.5)
    d = smin(d, tubo(p, [CODO_D, lerp(CODO_D, MUNECA_D, 0.3), MUNECA_D], [1.95, 2.05, 1.4], 2.0), 2.0)
    d = smin(d, huso(p, CODO_D, lerp(CODO_D, MUNECA_D, 0.75), 1.85, 1.9, (0, 0, 0), 0.9), 2.0)
    # dorsal estirado: une el costado con el brazo en una línea continua (axila limpia)
    d = smin(d, huso(p, (-6.4, 1.6, 57.5), (-10.2, 1.1, 69.5), 1.7, 2.2), 2.0)
    return d


# =====================================================================
#  Copa agarrada por el tallo con el puño derecho
# =====================================================================
_EJE_PUNO = base_local(np.subtract(MUNECA_D, CODO_D))           # el puño sigue al antebrazo
_EJE_COPA = base_local((-0.05, -0.03, 1.0))                     # la copa, casi vertical
PUNO_D = tuple(np.asarray(MUNECA_D) + _EJE_PUNO[2] * 2.0)       # centro del puño
# el tallo pasa por los dedos (lado de la palma, hacia la cabeza y algo adelantado)
TALLO_U, TALLO_V = 0.55, -0.35
BASE_COPA = tuple(np.asarray(PUNO_D) + _EJE_PUNO[0] * TALLO_U + _EJE_PUNO[1] * TALLO_V
                  + _EJE_COPA[2] * 0.6)
_TABLA_H = np.linspace(COPA_H[0], COPA_H[-1], 800)
_perfil = PchipInterpolator(COPA_H, COPA_R)
_TABLA_R = _perfil(_TABLA_H)
_TABLA_DR = _perfil.derivative()(_TABLA_H)


def _asa_centro():
    """Centro y radio del arco del asa: pasa por el cuenco cerca del borde y más abajo."""
    ha, hb = 12.6, 7.6
    ra, rb = float(_perfil(ha)), float(_perfil(hb))
    xmax = 8.3                                      # hasta dónde sale el asa del eje
    mejor = None
    for xc in np.linspace(3.0, 7.5, 2000):          # centro que pasa por los dos puntos
        hc = ((ra ** 2 - rb ** 2) + (ha ** 2 - hb ** 2) - 2 * xc * (ra - rb)) / (2 * (ha - hb))
        R = np.hypot(ra - xc, ha - hc)
        err = abs(xc + R - xmax)
        if mejor is None or err < mejor[0]:
            mejor = (err, xc, hc, R)
    return mejor[1:]


ASA_XC, ASA_HC, ASA_R = _asa_centro()


def mano_y_copa(p):
    if _fuera(PUNO_D[2] - 4.0, BASE_COPA[2] + COPA_H[-1] + 1.0):
        return FAR
    lu, lv, lh = a_local(p, BASE_COPA, *_EJE_COPA)
    pu, pv, ph = a_local(p, PUNO_D, *_EJE_PUNO)
    rho = np.sqrt(lu * lu + lv * lv)
    r = np.interp(lh, _TABLA_H, _TABLA_R)
    dr = np.interp(lh, _TABLA_H, _TABLA_DR)
    copa = (rho - r) / np.sqrt(1.0 + dr * dr)
    copa = cortar(copa, -lh, 0.35)                                   # base plana
    copa = cortar(copa, lh - COPA_H[-1], 0.45)                       # borde redondeado
    hueco = _elip((lu, lv, lh), (0, 0, COPA_H[-1] + 0.9),
                  (COPA_R[-1] - COPA_PARED, COPA_R[-1] - COPA_PARED, 3.0))
    copa = restar(copa, hueco, 0.5)                                   # boca poco profunda
    for s in (-1, 1):                                                 # asas
        qx = np.sqrt((lu - s * ASA_XC) ** 2 + (lh - ASA_HC) ** 2) - ASA_R
        asa = np.sqrt(qx * qx + lv * lv) - ASA_GRUESO
        copa = smin(copa, asa, 0.6)
    # puño cerrado alrededor del tallo: el dorso sigue la línea del antebrazo y los dedos
    # abultan por el lado de la palma, rodeando el tallo; el pulgar cierra por arriba
    puno = superelipsoide((pu + 0.2, pv - 0.15, ph + 0.1), (1.55, 1.45, 2.0), 2.4)            # dorso y palma
    puno = smin(puno, superelipsoide((pu - 0.8, pv + 0.6, ph + 0.2), (1.45, 1.35, 1.9), 2.4), 0.9)   # dedos
    puno = smin(puno, _elip((pu, pv, ph), (0.45, -0.95, 1.55), (0.75, 0.75, 0.95)), 0.6)       # pulgar
    return smin(copa, puno, 0.6)


# =====================================================================
#  Piernas (postura abierta y firme)
# =====================================================================
CADERA = (3.3, 0.6, 43.0)
TOBILLO = (10.0, 0.6, 3.4)
RODILLA = (3.3 + (10.0 - 3.3) * (43.0 - 22.6) / (43.0 - 3.4), -0.3, 22.6)   # en línea cadera-tobillo


def pie(p, s):
    if _fuera(-1.0, 5.0):
        return FAR
    g = np.radians(s * GIRO_PIES)
    dx, dy = p[0] - s * TOBILLO[0], p[1] - TOBILLO[1]
    q = (dx * np.cos(g) + dy * np.sin(g), -dx * np.sin(g) + dy * np.cos(g), p[2])
    d = elipsoide(q, (0, 1.0, 1.1), (1.45, 1.7, 1.55))                       # talón
    d = smin(d, elipsoide(q, (0, -4.9, 0.55), (1.75, 2.8, 1.1)), 1.2)        # planta y dedos
    d = smin(d, cono_redondo(q, (0, -0.2, 2.7), (0, -4.4, 1.15), 1.45, 1.0), 1.2)  # empeine
    d = smin(d, elipsoide(q, (0, -2.1, 0.1), (1.45, 4.6, 0.6)), 0.8)        # planta completa apoyada
    return d


def pierna(p, s):
    c = (s * CADERA[0], CADERA[1], CADERA[2])
    r = (s * RODILLA[0], RODILLA[1], RODILLA[2])
    t = (s * TOBILLO[0], TOBILLO[1], TOBILLO[2])
    d = smin(cono_redondo(p, c, r, 3.6, 2.35), cono_redondo(p, r, t, 2.35, 1.5), 1.2)
    d = smin(d, huso(p, c, r, 2.9, 2.9, (s * 0.3, -0.7, -0.5), 0.85), 2.5)     # muslo (delante)
    d = smin(d, huso(p, c, r, 2.6, 2.6, (0.0, 1.3, 0.0), 0.8), 2.5)           # muslo (detrás)
    d = smin(d, huso(p, r, t, 2.3, 2.25, (s * 0.15, 1.0, 3.8), 0.55), 2.5)     # gemelo
    d = smin(d, elipsoide(p, (r[0], -2.0, 22.8), (1.0, 0.6, 1.1)), 1.0)       # rodilla
    d = smin(d, pie(p, s), 1.2)
    return d


# =====================================================================
#  Figura completa
# =====================================================================
def campo(X, Y, Z):
    """Distancia a la superficie de la figura (negativa dentro)."""
    p = (X, Y, Z)
    d = tronco(p)
    d = smin(d, cuello(p), 2.5)
    d = smin(d, cabeza(p), 1.2)

    # Brazo del puño: se funde con el hombro, pero queda separado del costado.
    d = smin(d, brazo_izquierdo(p), 0.3 + 1.9 * rampa(Z, 57.0, 60.5))
    d = smin(d, puno_izquierdo(p), 1.0)              # el puño, bien soldado a la cadera
    # Brazo alzado: axila suave; más arriba no toca nada.
    d = smin(d, brazo_derecho(p), 0.3 + 2.2 * (1.0 - rampa(Z, 67.0, 70.0)))
    d = smin(d, mano_y_copa(p), 0.5)                 # muñeca algo marcada: se lee la mano

    # Piernas: se funden con la cadera; por debajo de la entrepierna quedan separadas.
    k_pierna = 3.0 * rampa(Z, 35.0, 40.0)
    d = smin(d, pierna(p, 1), k_pierna)
    d = smin(d, pierna(p, -1), k_pierna)
    return np.maximum(d, -Z)                    # planta de los pies plana en z = 0


# =====================================================================
#  Volumen -> piel -> STL
# =====================================================================
LIMITES = ((-26.0, 22.0), (-10.5, 9.5), (-0.8, 107.0))   # caja de cálculo (escala 1)


def evaluar(res):
    (x0, x1), (y0, y1), (z0, z1) = [(a * S, b * S) for a, b in LIMITES]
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
        fh.write(b"Closet Awards - figura v5".ljust(80, b" "))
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
    _SLAB[0], _SLAB[1] = -10.0, 120.0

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
    ap.add_argument("--out", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "figura_v5.stl"))
    ap.add_argument("--revisar", action="store_true", help="solo revisar paredes finas y rendijas")
    args = ap.parse_args()
    if args.revisar:
        revisar()
        return

    t0 = time.time()
    vol, origen = evaluar(args.res)
    t1 = time.time()
    v, f, _, _ = marching_cubes(vol, level=0.0, spacing=(args.res,) * 3, allow_degenerate=False)
    del vol
    v += np.array(origen)
    v = suavizar(v, f, SUAVIZADO)
    t = v[f]
    vol_signo = np.einsum("ij,ij->i", t[:, 0], np.cross(t[:, 1], t[:, 2])).sum() / 6.0
    if vol_signo < 0:                           # caras orientadas hacia fuera
        f = f[:, ::-1]
    guardar_stl(args.out, v, f)
    t2 = time.time()
    mn, mx = v.min(axis=0), v.max(axis=0)
    pies = v[v[:, 2] < 3.0]
    print(f"Volumen evaluado en {t1 - t0:.1f} s; malla y STL en {t2 - t1:.1f} s")
    print(f"Triángulos: {len(f):,}   Volumen: {abs(vol_signo):.0f} mm3")
    print(f"Medidas: {mx[0] - mn[0]:.1f} x {mx[1] - mn[1]:.1f} x {mx[2] - mn[2]:.1f} mm  "
          f"x[{mn[0]:.1f},{mx[0]:.1f}] y[{mn[1]:.1f},{mx[1]:.1f}] z[{mn[2]:.2f},{mx[2]:.1f}]")
    print(f"Pies: x[{pies[:, 0].min():.1f},{pies[:, 0].max():.1f}] y[{pies[:, 1].min():.1f},{pies[:, 1].max():.1f}]")
    print(f"STL -> {args.out}")


if __name__ == "__main__":
    main()
