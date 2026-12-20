# -*- coding: utf-8 -*-
"""
EL MÁS GRACIOSO — figura v2: emoji riendo a carcajadas con lágrimas (pedido por el usuario
con una imagen de referencia; la v1, una cabeza realista, la rechazó).

Forma: un disco grueso de pie (no una bola), con la cara algo abombada por delante, el
canto muy redondeado y la espalda casi plana. Se apoya en la base por abajo, con el
borde hundido 2 mm y un ensanche suave que lo planta (no se puede caer: es una sola pieza
con la base).

Cara (todo del mismo oro, por relieve):
  - ojos cerrados de risa: dos arcos en relieve (forma de ∩), gruesos en medio y finos
    en las puntas;
  - cejas: dos arcos en relieve por encima;
  - boca muy abierta: hueco hondo con el borde redondeado, una banda lisa de dientes arriba
    y la lengua abultada abajo;
  - dos lágrimas grandes que salen del rabillo de cada ojo y caen por los lados; la gota
    asoma un poco por fuera del canto, como en el emoji.

Los rasgos se dibujan "de frente" en el plano de la cara (x, z) y se colocan sobre la piel
con una tabla de la altura de la cara (YF): así siguen la curva del abombado.

Salida: figura_v2.stl junto a este archivo. Escala 1, mm. Apoyo en z = 0, mirando a -Y.

Uso:   python figura_v2.py              calidad final
       python figura_v2.py --res 0.25   prueba rápida
       python figura_v2.py --revisar    busca paredes finas y rendijas estrechas
"""
import os
import sys

import numpy as np
from scipy.ndimage import gaussian_filter1d

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "..", "lib"))
import escultura as esc   # noqa: E402
from escultura import smin, restar, cortar, elip   # noqa: E402

# =====================================================================
#  Medidas principales (escala 1, mm)
# =====================================================================
R = 23.0                 # radio del disco (diámetro 46 mm)
GROSOR_CANTO = 12.0      # grosor del disco en el canto
RADIO_CANTO = 5.0        # redondeo del canto
DOMO_FRENTE = 3.0        # cuánto se abomba la cara por delante
DOMO_DORSO = 1.2         # cuánto se abomba la espalda
INCLINACION = 5.0        # grados: el disco se echa un poco hacia atrás (se ve mejor la cara)
HUNDIDO = 2.0            # mm del borde de abajo que se meten por debajo de z = 0 (apoyo plano)
CENTRO_Y = 0.8           # posición del disco de delante a atrás
RES_FINAL = 0.12
SUAVIZADO = 6

H = GROSOR_CANTO / 2.0

# Rasgos en coordenadas normalizadas de la cara (u = x / R, v = z / R), medidos sobre la
# imagen de referencia. Lado izquierdo de quien mira (-x); el derecho es el espejo.
OJO = [(-0.667, 0.047), (-0.416, 0.405), (-0.173, 0.063)]
CEJA = [(-0.745, 0.236), (-0.680, 0.430), (-0.352, 0.462)]
OJO_R, CEJA_R = 1.05, 1.15           # radio del trazo en el centro (mm)
TRAZO_MIN = 0.58                     # radio en las puntas (sobresale >= 0,4 mm)
BOCA_ESQ = (0.63, -0.15)             # comisura (u, v): deja sitio a la gota
BOCA_ARRIBA = -0.105                 # centro del borde de arriba (v)
BOCA_ABAJO = -0.72                   # punto más bajo (v)
BOCA_HONDO = 4.5                     # profundidad del hueco de la boca (mm)
DIENTES_ABAJO = -0.30                # borde de abajo de los dientes en el centro (v)
DIENTES_HUNDIDOS = 0.8               # los dientes quedan 0,8 mm por dentro del labio
LAGRIMA_PUNTA = (-0.655, -0.005)     # nace bajo el rabillo del ojo
LAGRIMA_GOTA = (-0.83, -0.215)       # centro de la gota (sobre la cara, no en el canto)
LAGRIMA_R = (1.3, 0.16)              # radio en la punta (mm) y de la gota (fracción de R)


# =====================================================================
#  Ejes del disco (echado hacia atrás INCLINACION grados)
# =====================================================================
_A = np.radians(INCLINACION)
_CA, _SA = np.cos(_A), np.sin(_A)
CZ = R * _CA - HUNDIDO
CY = CENTRO_Y


def a_disco(X, Y, Z):
    """Mundo -> disco: x lateral, y fondo (la cara mira a -y), z hacia arriba del disco."""
    dy, dz = Y - CY, Z - CZ
    return np.broadcast_arrays(X, dy * _CA - dz * _SA, dy * _SA + dz * _CA)


# =====================================================================
#  Cuerpo: disco grueso de canto redondeado y caras abombadas
# =====================================================================
def cuerpo(p):
    x, y, z = p
    rho = np.sqrt(x * x + z * z)
    qx = rho - (R - RADIO_CANTO)
    qy = np.abs(y) - (H - RADIO_CANTO)
    disco = (np.hypot(np.maximum(qx, 0.0), np.maximum(qy, 0.0))
             + np.minimum(np.maximum(qx, qy), 0.0) - RADIO_CANTO)
    frente = np.maximum(elip(p, (0.0, 0.0, 0.0), (R - 2.5, H + DOMO_FRENTE, R - 2.5)), y)
    dorso = np.maximum(elip(p, (0.0, 0.0, 0.0), (R - 3.0, H + DOMO_DORSO, R - 3.0)), -y)
    d = smin(disco, frente, 5.0)
    return smin(d, dorso, 5.0)


# Tabla de la altura de la cara: YF(x, z) = y de la piel de delante (sin rasgos).
PASO = 0.1
_g = np.arange(-R, R + PASO / 2, PASO)
_GX, _GZ = np.meshgrid(_g, _g, indexing="ij")


def _tabla_frente():
    lo = np.full(_GX.shape, -(H + DOMO_FRENTE + 2.0))      # fuera
    hi = np.zeros(_GX.shape)                                # dentro (si rho < R)
    for _ in range(30):
        m = (lo + hi) / 2
        dentro = cuerpo((_GX, m, _GZ)) < 0
        hi = np.where(dentro, m, hi)
        lo = np.where(dentro, lo, m)
    yf = (lo + hi) / 2
    rho = np.hypot(_GX, _GZ)
    borde = R - 1.0                                         # fuera del canto: valor del borde
    if (rho > borde).any():
        from scipy.ndimage import distance_transform_edt
        _, idx = distance_transform_edt(rho > borde, return_indices=True)
        yf = yf[idx[0], idx[1]]
    return esc.Tabla2D(yf, -R, -R, PASO)


YF = _tabla_frente()


# =====================================================================
#  Trazos en relieve (ojos y cejas): distancia en el plano de la cara + altura sobre la piel
# =====================================================================
def _trazo_tabla(puntos_uv):
    izq = esc.bezier([(u * R, v * R) for u, v in puntos_uv], 60)
    der = izq * [-1.0, 1.0]
    d1, u1 = esc.distancia_a_linea(_GX, _GZ, izq)
    d2, u2 = esc.distancia_a_linea(_GX, _GZ, der[::-1])
    usar1 = d1 <= d2
    return (esc.Tabla2D(np.where(usar1, d1, d2), -R, -R, PASO, crecer_fuera=True),
            esc.Tabla2D(np.where(usar1, u1, u2), -R, -R, PASO))


T_OJOS = _trazo_tabla(OJO)
T_CEJAS = _trazo_tabla(CEJA)


def relieve_trazo(p, tablas, r_centro):
    """Trazo redondeado que sobresale de la piel: grueso en el centro y fino en las puntas."""
    x, y, z = p
    s = tablas[0](x, z)
    u = tablas[1](x, z)
    r = TRAZO_MIN + (r_centro - TRAZO_MIN) * np.maximum(np.sin(np.pi * np.clip(u, 0, 1)), 0.0) ** 0.7
    w = YF(x, z) - y                                        # altura sobre la piel (+ delante)
    return np.hypot(s, w + 0.12 * r) - r                    # centro del tubo algo hundido


# =====================================================================
#  Boca
# =====================================================================
def _redondear(contorno, sigma, paso=0.05):
    """Redondea las esquinas de un contorno cerrado (comisuras)."""
    c = np.vstack([contorno, contorno[:1]])
    s = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))])
    su = np.arange(0.0, s[-1], paso)
    xz = np.column_stack([np.interp(su, s, c[:, 0]), np.interp(su, s, c[:, 1])])
    return gaussian_filter1d(xz, sigma / paso, axis=0, mode="wrap")


XB = BOCA_ESQ[0] * R


def z_boca_arriba(x):
    return R * (BOCA_ARRIBA + (BOCA_ESQ[1] - BOCA_ARRIBA) * (x / XB) ** 2)


def z_boca_abajo(x):
    t = np.clip(1.0 - (np.asarray(x) / XB) ** 2, 0.0, 1.0) ** 0.8
    return R * (BOCA_ESQ[1] - (BOCA_ESQ[1] - BOCA_ABAJO) * t)


def _contorno_boca():
    xs = np.linspace(-XB, XB, 160)
    arriba = np.column_stack([xs, z_boca_arriba(xs)])
    abajo = np.column_stack([xs[::-1], z_boca_abajo(xs[::-1])])[1:-1]
    return _redondear(np.vstack([arriba, abajo]), sigma=1.4)


T_BOCA, _, _, _ = esc.silueta(_contorno_boca(), (-R, R), (-R, R), 0.05)


def z_dientes(x):
    """Borde de abajo de los dientes: curva de sonrisa (más bajo en el centro)."""
    return R * (DIENTES_ABAJO + (-0.245 - DIENTES_ABAJO) * (x / XB) ** 2)   # llega a las comisuras


# =====================================================================
#  Lágrimas: gota alargada que nace bajo el ojo y cae por el lado (algo aplastada)
# =====================================================================
def _lagrima_puntos(lado):
    pu, pv = LAGRIMA_PUNTA
    gu, gv = LAGRIMA_GOTA
    xt, zt = lado * pu * R, pv * R
    xb, zb = lado * gu * R, gv * R
    rb = LAGRIMA_R[1] * R
    yt = float(YF(xt, zt)) + 0.45
    yb = float(YF(xb, zb)) + 0.15
    return np.array([xt, yt, zt]), np.array([xb, yb, zb]), rb


LAGRIMAS = [_lagrima_puntos(1.0), _lagrima_puntos(-1.0)]
APLASTA = 0.82                                   # la gota es algo más plana de delante a atrás


def lagrima(p, punta, gota, rb):
    x, y, z = p
    yc = (punta[1] + gota[1]) / 2.0
    q = (x, yc + (y - yc) / APLASTA, z)
    a = (punta[0], yc + (punta[1] - yc) / APLASTA, punta[2])
    b = (gota[0], yc + (gota[1] - yc) / APLASTA, gota[2])
    return esc.cono_redondo(q, a, b, LAGRIMA_R[0], rb) * APLASTA


# =====================================================================
#  Figura completa
# =====================================================================
def emoji(p):
    """Disco con la cara, en coordenadas del disco."""
    x, y, z = p
    d = cuerpo(p)
    # boca: hueco hondo con el borde redondeado (el labio)
    w = YF(x, z) - y
    hueco = np.maximum(T_BOCA(x, z), -w - BOCA_HONDO)
    d = restar(d, hueco, 1.1)
    # dientes: banda lisa arriba, algo por dentro del labio
    dientes = cortar(z_dientes(x) - z, w + DIENTES_HUNDIDOS, 0.9)       # por detrás de su cara
    dientes = np.maximum(np.maximum(dientes, T_BOCA(x, z) - 1.5), -w - BOCA_HONDO - 1.5)   # llegan bajo el labio: sin ranura
    d = smin(d, dientes, 1.2)                     # redondeo que cierra el pliegue de la comisura
    # lengua: abultada en el fondo de la boca, de lado a lado
    zl = -0.64 * R
    lengua = elip(p, (0.0, float(YF(0.0, zl)) + BOCA_HONDO - 0.2, zl), (0.42 * R, 3.2, 0.165 * R))
    d = smin(d, lengua, 1.4)
    # ojos cerrados y cejas en relieve
    d = smin(d, relieve_trazo(p, T_OJOS, OJO_R), 0.5)
    d = smin(d, relieve_trazo(p, T_CEJAS, CEJA_R), 0.5)
    # lágrimas
    for punta, gota, rb in LAGRIMAS:
        d = smin(d, lagrima(p, punta, gota, rb), 0.9)
    return d


def campo(X, Y, Z):
    guardo = list(esc._SLAB)
    esc._SLAB[0], esc._SLAB[1] = -1.0e4, 1.0e4      # el disco va en sus ejes: sin recorte por z
    d = emoji(a_disco(X, Y, Z))
    esc._SLAB[0], esc._SLAB[1] = guardo
    # ensanche suave del apoyo, sobre todo hacia los lados: planta el disco en la base
    y0 = CY - R * _SA
    pie = np.maximum(np.hypot(X / 13.0, (Y - y0) / 5.0) * 5.0 - 5.0, Z - 0.6)
    d = smin(d, pie, 2.5)
    return np.maximum(d, -Z)                     # apoyo plano en z = 0


LIMITES = ((-26.0, 26.0), (-15.0, 14.0), (-0.8, 49.0))

if __name__ == "__main__":
    esc.principal(campo, LIMITES, "figura_v2.stl", res_final=RES_FINAL, suavizado=SUAVIZADO,
                  titulo="Closet Awards - El mas gracioso v2", carpeta=AQUI)
