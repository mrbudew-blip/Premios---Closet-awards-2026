# -*- coding: utf-8 -*-
"""
EL MÁS SUERTUDO — figura v1: trébol de cuatro hojas de metal fundido.

Concepto: cuatro hojas grandes con forma de corazón, abombadas y con volumen, que se
funden en un centro común; tallo corto, grueso y algo curvado que apoya en la base.
Venas muy sutiles grabadas (0,4-0,5 mm). Oro liso, una sola pieza, sin juntas.

Cómo está hecha cada hoja (sin bolas ni piezas pegadas):
  1. Una silueta de corazón dibujada como curva (CONTORNO) -> distancia 2D al borde.
  2. Esa silueta se "infla" como una almohadilla: canto redondeado y caras abombadas
     (más por delante que por detrás). El abombado sale de la silueta difuminada,
     así que no hay aristas ni pliegues.
  3. Cada hoja se dobla un poco (nervio central en V suave, puntas hacia atrás) y
     tiene su propio giro, tamaño e inclinación: equilibrio con algo de naturalidad.
  4. Las hojas, el centro y el tallo se funden con uniones suaves.

Salida: figura_v1.stl junto a este archivo. Escala 1, mm. Apoyo en z = 0, mirando a -Y.

Uso:   python figura_v1.py              calidad final
       python figura_v1.py --res 0.25   prueba rápida
       python figura_v1.py --revisar    busca paredes finas y rendijas estrechas
"""
import os
import sys

import numpy as np
from scipy import ndimage
from scipy.interpolate import CubicSpline

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "..", "lib"))
import escultura as esc   # noqa: E402

# =====================================================================
#  Medidas principales (escala 1, mm)
# =====================================================================
INCLINACION = 12.0    # grados: el trébol se echa hacia atrás para mirar un poco hacia arriba
CENTRO_Z = 32.5       # altura del centro del trébol sobre la base
CENTRO_X = 0.45       # desplazamientos para centrar la figura sobre la base
CENTRO_Y = -0.1
TAM_HOJA = 1.12       # escala de las hojas (la silueta de abajo mide ~20,5 x 18,8)

# Sección de la hoja: canto redondeado que se abre en un abombado continuo (perfil elíptico).
ANCHO_CANTO = 2.4     # mm desde el borde hasta donde termina el redondeo del canto
FRENTE_BORDE = 1.55   # medio grosor delantero junto al borde / en el centro de la hoja
FRENTE_CENTRO = 3.0
DORSO_BORDE = 1.35    # ídem por detrás (más plano)
DORSO_CENTRO = 2.3
DIFUMINADO = 3.5      # mm: cuánto se suaviza la silueta para calcular el abombado
PLIEGUE = 0.07        # nervio central en V: los lados de la hoja vienen ~0,6 mm hacia delante
CURVA_PUNTAS = 1.0    # mm que se echan hacia atrás las puntas de las hojas

VENA_CENTRAL = 0.55   # profundidad de las venas (mm) antes del alisado; en la malla final
VENA_LATERAL = 0.53   # quedan en ~0,45 y ~0,42 mm (mínimo imprimible: 0,4)

R_TALLO_ARRIBA = 2.45  # radio del tallo junto a las hojas (4,9 mm de grueso)
R_TALLO_ABAJO = 2.85   # radio del tallo abajo (5,7 mm)
R_PIE = 4.2            # el tallo se ensancha al apoyar en la base

RES_FINAL = 0.12
SUAVIZADO = 6

# Las cuatro hojas: ángulo (grados, 0 = derecha de quien mira, 90 = arriba), tamaño
# relativo, giro sobre su nervio y cabeceo. Pequeñas diferencias = aspecto natural.
HOJAS = [
    dict(ang=43.0, tam=1.00, giro=+0.035, cabeceo=-0.010),   # arriba a la derecha
    dict(ang=136.0, tam=0.97, giro=-0.030, cabeceo=+0.015),  # arriba a la izquierda
    dict(ang=217.0, tam=1.02, giro=+0.025, cabeceo=0.000),   # abajo a la izquierda
    dict(ang=323.0, tam=0.985, giro=-0.035, cabeceo=+0.010), # abajo a la derecha
]                    # las de abajo, algo más abiertas: el tallo pasa entre ellas

# Silueta de media hoja (s = desde el centro del trébol hacia fuera, t = a un lado).
# Arranca en la punta (junto al centro), se abre, forma los dos lóbulos y acaba en la muesca.
CONTORNO = [(1.0, 0.0), (2.6, 1.05), (4.5, 2.4), (7.0, 4.3), (9.8, 6.4), (12.6, 8.2),
            (15.3, 9.3), (17.8, 9.4), (19.9, 8.4), (21.2, 6.6), (21.5, 4.6), (20.9, 2.7),
            (19.8, 1.45), (18.7, 0.65), (18.1, 0.0)]          # muesca redondeada

# =====================================================================
#  Ejes del trébol: e1 a la derecha, e2 hacia arriba (en el plano), n hacia delante
# =====================================================================
_a = np.radians(INCLINACION)
O = np.array([CENTRO_X, CENTRO_Y, CENTRO_Z])
E1 = np.array([1.0, 0.0, 0.0])
E2 = np.array([0.0, np.sin(_a), np.cos(_a)])
N = np.array([0.0, -np.cos(_a), np.sin(_a)])


def _suave(x, a, b):
    t = np.clip((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


# =====================================================================
#  Tablas 2D de la hoja (se calculan una vez)
# =====================================================================
def _tablas():
    media = np.array(CONTORNO, float)
    otra = media[-2:0:-1] * [1.0, -1.0]                 # el otro lado, en espejo
    lazo = np.vstack([media, otra, media[:1]])
    u = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(lazo, axis=0), axis=1))])
    curva = CubicSpline(u, lazo, bc_type="periodic")(np.linspace(0, u[-1], 3000))

    paso = 0.04
    dist, mask, S, T = esc.silueta(curva, (-4.0, 26.0), (-14.0, 14.0), paso)

    # Abombado: silueta difuminada -> 0 en el borde, 1 en lo más ancho de la hoja
    B = ndimage.gaussian_filter(mask.astype(np.float32), DIFUMINADO / paso)
    u = np.clip((B - 0.5) / (0.93 - 0.5), 0.0, 1.0)
    g = 1.0 - (1.0 - u) ** 2
    # Grosor de cada cara (sin contar el canto, que se redondea en hoja())
    ff = FRENTE_BORDE + (FRENTE_CENTRO - FRENTE_BORDE) * g
    fb = DORSO_BORDE + (DORSO_CENTRO - DORSO_BORDE) * g

    # Venas: una central y una lateral a cada lado, hacia los lóbulos
    def surco(linea, prof, ancho, ini, fin):
        d, uu = esc.distancia_a_linea(S, T, linea)
        w = ancho * (1.0 - 0.35 * uu)
        perfil = np.clip(1.0 - (d / w) ** 2, 0.0, 1.0) ** 2
        return prof * perfil * _suave(uu, 0.0, ini) * (1.0 - _suave(uu, fin, 1.0))

    central = [(4.2, 0.0), (16.6, 0.0)]
    lado = esc.bezier([(7.4, 0.0), (11.2, 1.3), (15.6, 5.2)], 24)
    venas = surco(central, VENA_CENTRAL, 1.3, 0.18, 0.72)
    venas = np.maximum(venas, surco(lado, VENA_LATERAL, 1.05, 0.22, 0.60))
    venas = np.maximum(venas, surco(lado * [1.0, -1.0], VENA_LATERAL, 1.05, 0.22, 0.60))
    venas = ndimage.gaussian_filter(venas, 1.5)

    s0, t0 = S[0, 0], T[0, 0]
    return (dist,
            esc.Tabla2D(ff - venas, s0, t0, paso),    # grosor delantero, con las venas
            esc.Tabla2D(fb, s0, t0, paso))            # grosor trasero


T_DIST, T_FRENTE_VENAS, T_DORSO = _tablas()


def _elipse(x, z, a, b):
    """Distancia (aproximada) a una elipse de semiejes a (en x) y b (en z)."""
    k0 = np.sqrt((x / a) ** 2 + (z / b) ** 2)
    k1 = np.sqrt((x / (a * a)) ** 2 + (z / (b * b)) ** 2)
    return k0 * (k0 - 1.0) / np.maximum(k1, 1e-6)


# =====================================================================
#  Partes
# =====================================================================
def coords_trebol(X, Y, Z):
    """Coordenadas en los ejes del trébol: (a la derecha, hacia arriba, hacia delante)."""
    dx, dy, dz = X - O[0], Y - O[1], Z - O[2]
    cx = dx * E1[0]
    cy = dy * E2[1] + dz * E2[2]
    cn = dy * N[1] + dz * N[2]
    return cx, cy, cn


def hoja(cx, cy, cn, h):
    sc = TAM_HOJA * h["tam"]
    a = np.radians(h["ang"])
    sm = cx * np.cos(a) + cy * np.sin(a)          # mm a lo largo de la hoja
    tm = -cx * np.sin(a) + cy * np.cos(a)         # mm a un lado
    s, t = sm / sc, tm / sc
    d2 = T_DIST(s, t) * sc
    # la hoja se dobla: nervio en V suave, puntas hacia atrás, giro y cabeceo propios
    z = cn - (PLIEGUE * (np.sqrt(tm * tm + 1.0) - 1.0) - CURVA_PUNTAS * (sm / 22.0) ** 2
              + h["giro"] * tm + h["cabeceo"] * sm)
    ff, fb = T_FRENTE_VENAS(s, t), T_DORSO(s, t)
    e = -d2                                       # mm hacia dentro desde el borde
    # canto: media elipse por delante y otra por detrás (de ANCHO_CANTO de ancho)
    canto = _elipse(ANCHO_CANTO - e, z, ANCHO_CANTO, np.where(z >= 0.0, ff, fb))
    # resto de la hoja: caras abombadas (la delantera, con las venas)
    caras = np.maximum(z - ff, -fb - z)
    return np.where(e < ANCHO_CANTO, canto, caras)


def centro(cx, cy, cn):
    """Nudo central donde se juntan las hojas: bajo y ancho, se funde con ellas."""
    return esc.elip((cx, cy, cn + 0.1), (0, 0, 0), (3.7, 3.7, 1.95))


_P0 = O - N * 0.5 - E2 * 2.8          # arranque escondido dentro del nudo: sin "tapón" redondo
_P1 = O - E2 * 12.0 - N * 0.5                               # baja entre las hojas de abajo
_P2 = np.array([CENTRO_X + 2.8, CENTRO_Y - 2.6, 12.0])      # se curva un poco a un lado
_P3 = np.array([CENTRO_X + 0.5, CENTRO_Y - 0.7, 5.0])       # y vuelve, llegando en vertical
_PIE = np.array([CENTRO_X + 0.3, CENTRO_Y - 0.6, 0.0])
TALLO = esc.bezier([_P0, _P1, _P2, _P3, _PIE], 22)


def tallo(p):
    radios = np.linspace(R_TALLO_ARRIBA, R_TALLO_ABAJO, len(TALLO))
    d = esc.FAR
    for i in range(len(TALLO) - 1):               # tramos seguidos sin fusión: sin "anillos"
        d = esc.hmin(d, esc.cono_redondo(p, tuple(TALLO[i]), tuple(TALLO[i + 1]), radios[i], radios[i + 1]))
    pie = esc.cono_redondo(p, tuple(_PIE + [0, 0, 3.4]), tuple(_PIE + [0, 0, 0.5]), R_TALLO_ABAJO, R_PIE)
    return esc.smin(d, pie, 1.8)


def campo(X, Y, Z):
    """Distancia a la superficie del trébol (negativa dentro)."""
    p = (X, Y, Z)
    d = esc.FAR
    if not esc.fuera(CENTRO_Z - 28.0, CENTRO_Z + 28.0):
        cx, cy, cn = coords_trebol(X, Y, Z)
        for h in HOJAS:
            d = esc.smin(d, hoja(cx, cy, cn, h), 1.8)
        d = esc.smin(d, centro(cx, cy, cn), 3.2)
    # el tallo se funde del todo con las hojas junto al centro y se separa más abajo
    d = esc.smin(d, tallo(p), 1.2 + 2.6 * esc.rampa(Z, CENTRO_Z - 21.0, CENTRO_Z - 13.0))
    return np.maximum(d, -Z)                      # apoyo plano en z = 0


LIMITES = ((-27.0, 27.0), (-12.0, 12.5), (-0.8, 64.0))

if __name__ == "__main__":
    esc.principal(campo, LIMITES, "figura_v1.stl", res_final=RES_FINAL, suavizado=SUAVIZADO,
                  titulo="Closet Awards - El mas suertudo v1", carpeta=AQUI)
