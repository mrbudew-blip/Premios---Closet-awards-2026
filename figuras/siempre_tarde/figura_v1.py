# -*- coding: utf-8 -*-
"""
EL QUE SIEMPRE LLEGA TARDE — figura v1: despertador clásico estropeado.

Composición (la esfera mira a -Y, hacia la placa):
  - Caja redonda y abombada, con el canto muy redondeado; el bisel delantero sobresale
    y la esfera queda hundida dentro.
  - Dos campanas arriba, sobre cuellos cortos, y el martillo entre ellas. Patas cortas y
    robustas abiertas hacia fuera. Todo fundido con uniones suaves.
  - Estropeado: el reloj se ladea un poco (una pata cede), el minutero está doblado y
    cuelga, y una grieta en zigzag cruza la esfera (hendidura superficial).
  - Marcas horarias discretas: cuatro barras (12, 3, 6, 9) y ocho trazos cortos.

Salida: figura_v1.stl junto a este archivo. Escala 1, mm. Apoyo en z = 0, centrada.
Uso:   python figura_v1.py  (final) · --res 0.25 (prueba) · --revisar (grosores)
"""
import os
import sys

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "..", "lib"))
import escultura as esc   # noqa: E402
from escultura import smin, restar, elip   # noqa: E402

RES_FINAL = 0.1
SUAVIZADO = 5

# =====================================================================
#  Medidas principales (mm, escala 1)
# =====================================================================
CENTRO = np.array([0.0, 0.3, 20.0])   # centro de la caja
LADEO = 5.0                           # grados: el reloj se ladea hacia la derecha
RADIO = 14.5                          # radio de la caja
FONDO = 6.0                           # media profundidad de la caja (sin abombado)
BISEL = 1.9                           # lo que sobresale el bisel delantero sobre la esfera
REDONDEO = 3.0                        # redondeo del canto de la caja
ESFERA_R = 11.0                       # radio útil de la esfera (dentro del bisel)

MARCA_ALTO = 0.5                      # relieve de las marcas horarias
AGUJA_ALTO = 0.75                     # relieve de las agujas
GRIETA_ANCHO = 0.8                    # ancho de la grieta en la superficie
GRIETA_PROF = 0.62                    # profundidad de la grieta

CAMPANA_ANG = 40.0                    # grados desde la vertical
PIES = [(-12.8, 0.3), (12.4, 0.3)]    # dónde apoyan las patas (x, y)


def _polar(r, ang):
    """Punto de la esfera a radio r y 'hora' ang (grados, 0 = las 12, sentido del reloj)."""
    a = np.radians(ang)
    return (r * np.sin(a), r * np.cos(a))


# =====================================================================
#  Ejes del reloj (ladeado)
# =====================================================================
_c, _s = np.cos(np.radians(LADEO)), np.sin(np.radians(LADEO))


def a_reloj(X, Y, Z):
    dx, dy, dz = X - CENTRO[0], Y - CENTRO[1], Z - CENTRO[2]
    return _c * dx - _s * dz, dy, _s * dx + _c * dz


def a_mundo(q):
    x, y, z = q
    return CENTRO + np.array([_c * x + _s * z, y, -_s * x + _c * z])


# =====================================================================
#  Detalles de la esfera (tablas 2D en el plano x-z del reloj)
# =====================================================================
def _tablas():
    paso = 0.04
    ss = np.arange(-12.5, 12.5 + paso / 2, paso)
    S, T = np.meshgrid(ss, ss, indexing="ij")
    INF = np.full(S.shape, 1e3)
    # marcas horarias
    marcas = INF.copy()
    for k in range(12):
        a = 30.0 * k
        r0, r1, w = (8.3, 10.2, 1.0) if k % 3 == 0 else (9.0, 9.9, 0.85)
        d, _ = esc.distancia_a_linea(S, T, [_polar(r0, a), _polar(r1, a)])
        marcas = np.minimum(marcas, d - w / 2)
    # agujas: la horaria apunta a las 10; el minutero sale hacia las 2 y se dobla hacia abajo
    hora, _ = esc.distancia_a_linea(S, T, [(0.0, 0.0), _polar(6.0, -62.0)])
    p1 = np.array(_polar(4.6, 52.0))
    p2 = p1 + np.array(_polar(4.4, 158.0))
    minuto, _ = esc.distancia_a_linea(S, T, [(0.0, 0.0), tuple(p1), tuple(p2)])
    agujas = np.minimum(hora - 0.75, minuto - 0.55)
    agujas = np.minimum(agujas, np.hypot(S, T) - 1.6)            # eje central
    # grieta en zigzag desde el bisel hacia el centro, con una rama
    tronco = [_polar(r, a) for r, a in [(11.6, 205), (8.9, 215), (7.4, 199), (5.6, 211), (3.7, 198)]]
    rama = [_polar(7.4, 199), _polar(6.1, 229)]
    g1, u1 = esc.distancia_a_linea(S, T, tronco)
    g2, u2 = esc.distancia_a_linea(S, T, rama)
    a1 = 1.0 - 0.45 * u1                                           # se estrecha hacia la punta
    a2 = 0.85 - 0.3 * u2
    grieta = np.minimum(g1 / a1, g2 / a2)
    s0 = ss[0]
    return (esc.Tabla2D(marcas, s0, s0, paso, crecer_fuera=True),
            esc.Tabla2D(agujas, s0, s0, paso, crecer_fuera=True),
            esc.Tabla2D(grieta, s0, s0, paso, crecer_fuera=True))


T_MARCAS, T_AGUJAS, T_GRIETA = _tablas()


def _bell_tabla():
    """Perfil de la campana (t = a lo largo del eje, rho = radio): labio y cúpula."""
    lado = [(-0.8, 3.8), (0.0, 5.9), (0.6, 6.25), (1.3, 5.95)]
    ts = np.linspace(1.3, 5.6, 24)
    lado += [(t, 5.95 * np.sqrt(max(1.0 - ((t - 1.3) / 4.3) ** 2, 0.0))) for t in ts[1:]]
    lazo = [(-0.8, 0.0)] + lado + [(t, -r) for t, r in reversed(lado)]
    tabla, _, _, _ = esc.silueta(lazo, (-2.0, 7.0), (-7.5, 7.5), 0.03)
    return tabla


T_CAMPANA = _bell_tabla()


def relieve(q2d, n, alto, redondeo):
    """Trazo en relieve sobre la esfera: q2d = distancia 2D al borde del trazo, n = altura."""
    a1, a2 = q2d + redondeo, n - alto + redondeo
    d = np.sqrt(np.maximum(a1, 0) ** 2 + np.maximum(a2, 0) ** 2) + np.minimum(np.maximum(a1, a2), 0) - redondeo
    return np.maximum(d, -n - 1.0)                  # solo encima de la esfera


def caja(q):
    x, y, z = q
    r = np.sqrt(x * x + z * z)
    h_frente = FONDO + BISEL * np.exp(-((r - 12.4) / 1.4) ** 2)
    h_dorso = FONDO + 1.0 * (1.0 - np.minimum(r / RADIO, 1.0) ** 2)
    h = np.where(y < 0.0, h_frente, h_dorso)
    a1, a2 = r - RADIO + REDONDEO, np.abs(y) - h + REDONDEO
    d = np.sqrt(np.maximum(a1, 0) ** 2 + np.maximum(a2, 0) ** 2) + np.minimum(np.maximum(a1, a2), 0) - REDONDEO
    # detalles de la esfera (n = altura sobre la esfera)
    S, T = np.broadcast_arrays(x, z)
    n = -y - h_frente
    dentro = r < ESFERA_R + 0.6
    marcas = relieve(T_MARCAS(S, T), n, MARCA_ALTO, 0.35)
    agujas = relieve(T_AGUJAS(S, T), n, AGUJA_ALTO, 0.4)
    d = smin(d, np.where(dentro, np.minimum(marcas, agujas), 1e3), 0.25)
    # grieta: hendidura en V, superficial
    g = T_GRIETA(S, T)
    grieta = np.maximum((g - GRIETA_ANCHO / 2 - 0.65 * n) * 0.84, -GRIETA_PROF - n)
    d = restar(d, np.where(dentro, grieta, 1e3), 0.08)
    return d


def campana(q, ang):
    a = np.radians(ang)
    eje = np.array([np.sin(a), 0.0, np.cos(a)])
    base = eje * (RADIO + 2.3)
    px, py, pz = q[0] - base[0], q[1] - base[1], q[2] - base[2]
    t = px * eje[0] + pz * eje[2]
    rho = np.sqrt(np.maximum(px * px + py * py + pz * pz - t * t, 0.0))
    S, T = np.broadcast_arrays(t, rho)
    bell = T_CAMPANA(S, T)
    cuello = esc.cono_redondo(q, tuple(eje * (RADIO - 2.5)), tuple(eje * (RADIO + 2.0)), 2.3, 1.7)
    return smin(bell, cuello, 1.2)


def reloj(q):
    d = caja(q)
    for ang in (-CAMPANA_ANG, CAMPANA_ANG):
        d = smin(d, campana(q, ang), 1.6)
    # martillo entre las campanas
    martillo = esc.cono_redondo(q, (0.0, 0.0, RADIO - 2.0), (0.0, 0.0, RADIO + 3.0), 1.3, 1.0)
    martillo = smin(martillo, elip(q, (0.0, 0.0, RADIO + 3.6), (2.0, 1.4, 1.3)), 0.9)
    d = smin(d, martillo, 1.2)
    return d


def campo(X, Y, Z):
    # sin recorte por franjas: hay piezas en ejes girados (su z no es la del mundo)
    esc._SLAB[0], esc._SLAB[1] = -1.0e4, 1.0e4
    q = a_reloj(X, Y, Z)
    d = reloj(q)
    # patas cortas y robustas, abiertas hacia fuera
    for (fx, fy), ang in zip(PIES, (-140.0, 140.0)):
        a = np.radians(ang)
        arriba = a_mundo(((RADIO - 3.0) * np.sin(a), fy - CENTRO[1], (RADIO - 3.0) * np.cos(a)))
        pata = esc.FAR
        for dy in (-1.9, 1.9):                         # pata ancha de delante a atrás
            pata = smin(pata, esc.cono_redondo((X, Y, Z), tuple(arriba + (0, dy * 0.6, 0)),
                                               (fx, fy + dy, 1.6), 2.7, 2.0), 2.2)
        pata = smin(pata, elip((X, Y, Z), (fx * 1.03, fy, 0.5), (3.4, 5.0, 1.2)), 1.8)   # pie aplastado
        d = smin(d, pata, 2.6)
    return np.maximum(d, -Z)


LIMITES = ((-24.0, 24.0), (-11.0, 11.0), (-0.8, 46.0))

if __name__ == "__main__":
    esc.principal(campo, LIMITES, "figura_v1.stl", res_final=RES_FINAL, suavizado=SUAVIZADO,
                  titulo="Closet Awards - Siempre tarde v1", carpeta=AQUI)
