# -*- coding: utf-8 -*-
"""
EL MÁS SABIO — figura v1: búho sentado leyendo un libro abierto.

Composición (vista de frente, la placa mira a -Y):
  - Búho sentado y erguido (la lechuza de Atenea: símbolo clásico de la sabiduría). Cuerpo de pera
    alargada: vientre ancho, pecho que se estrecha, asiento ensanchado y cola apoyada detrás.
  - Cabeza ancha sin cuello, inclinada ~10° hacia el libro, con dos penachos cortos y suaves.
  - Cara: dos discos hundidos que se juntan en una cresta central (donde nace el pico); en cada uno,
    un ojo grande abombado con el iris en cuenco, pupila taladrada y párpado de arriba algo caído
    (expresión serena). Pico corto y curvado hacia abajo.
    Excepción a la norma "sin cara": el usuario pidió ojos y pico (es un búho).
  - Alas: el cuerpo se "engorda" en los costados con la silueta del ala (no son piezas pegadas);
    el borde de delante llega hasta el pecho y las puntas, por detrás, tienen 3 surcos de plumas.
    Por delante, las puntas de las alas sujetan las esquinas del libro por debajo.
  - Libro abierto a la altura del pecho, casi horizontal e inclinado hacia el búho (atril). Páginas
    gruesas con líneas de hojas en el canto y líneas de texto muy suaves. El lomo se funde con la
    barriga.
  - Barriga con siete escamas suaves en tresbolillo (plumas insinuadas). Patas: dos almohadillas lisas bajo la barriga.

Salida: figura_v1.stl junto a este archivo. Escala 1, mm. Apoyo en z = 0, centrada.
Uso:   python figura_v1.py  (final) · --res 0.25 (prueba) · --revisar (grosores)
"""
import functools
import os
import sys

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "..", "lib"))
import escultura as esc   # noqa: E402
from escultura import smin, restar, hmin, cortar, elip, rampa   # noqa: E402

RES_FINAL = 0.1
SUAVIZADO = 5

# =====================================================================
#  Medidas principales (mm, escala 1)
# =====================================================================
YC = 2.6                  # y del eje del cuerpo (el libro sobresale por delante)
Y_AJUSTE = 0.25           # desplazamiento final para centrar la figura en Y

CABEZA_C = np.array([0.0, YC - 0.4, 35.0])
CABEZA_R = (12.0, 8.5, 10.0)
INCLINA = 10.0            # grados que baja la cara hacia el libro
OJO_A = 4.9               # separación de cada ojo al centro
OJO_H = 0.9               # altura de los ojos (ejes de la cabeza)
OJO_R = 3.3               # radio del ojo (unos 6,6 mm de diámetro)
PARPADO = 1.25            # el párpado de arriba tapa el ojo desde esta altura

LIBRO_U = 10.5            # medio ancho del libro abierto
LIBRO_V = 4.8             # media altura de la página
LIBRO_BETA = 20.0         # inclinación hacia el búho (grados)
LIBRO_Z = 16.6            # altura del lomo

SURCO = 0.27              # medio ancho de los surcos (0,54 mm: tras el alisado quedan >= 0,4)
SURCO_PROF = 0.55

# ejes de la cabeza: a (lado), f (hacia donde mira la cara), h (arriba)
_i = np.radians(INCLINA)
HU = np.array([1.0, 0.0, 0.0])
HF = np.array([0.0, -np.cos(_i), -np.sin(_i)])
HH = np.array([0.0, -np.sin(_i), np.cos(_i)])

# ejes del libro: u (lado), v (de la barriga hacia el público, sube un poco), w (arriba)
_b = np.radians(LIBRO_BETA)
BU = np.array([1.0, 0.0, 0.0])
BV = np.array([0.0, -np.cos(_b), np.sin(_b)])
BW = np.array([0.0, np.sin(_b), np.cos(_b)])


def de_cabeza(a, f, h):
    return tuple(CABEZA_C + a * HU + f * HF + h * HH)


def de_libro(u, v, w):
    return tuple(LIBRO_O + u * BU + v * BV + w * BW)


def suave(t):
    t = np.clip(t, 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def mx(*zonas):
    """Intersección (máximo) de varias zonas con formas distintas."""
    return functools.reduce(np.maximum, zonas)


def inter_r(a, b, r):
    """Intersección de dos zonas con la arista redondeada (radio r)."""
    q1, q2 = a + r, b + r
    return np.sqrt(np.maximum(q1, 0) ** 2 + np.maximum(q2, 0) ** 2) + np.minimum(np.maximum(q1, q2), 0) - r


# =====================================================================
#  Cuerpo y alas
# =====================================================================
def cuerpo(p):
    d = elip(p, (0.0, YC, 12.0), (10.8, 6.2, 12.5))                    # vientre
    d = smin(d, elip(p, (0.0, YC + 0.3, 24.3), (10.3, 6.0, 8.5)), 5.0)   # pecho y hombros
    d = smin(d, elip(p, (0.0, YC + 0.4, 2.6), (9.2, 6.0, 3.6)), 3.0)     # asiento
    d = smin(d, elip(p, (0.0, YC + 5.4, 3.8), (4.6, 2.4, 5.6)), 3.0)     # cola
    d = smin(d, elip(p, (0.0, YC + 1.8, 28.0), (8.8, 5.2, 7.0)), 5.0)    # nuca: sin escalón entre cabeza y espalda
    return d


ALA_C = (np.radians(95.0) * 9.0, 15.5)    # centro de la silueta del ala en (s, z)
ALA_A, ALA_B = 8.8, 13.0                  # semiejes (ancho por el costado, alto)
ALA_GIRO = np.radians(25.0)               # la punta del ala va hacia atrás


def ala_silueta(p):
    """Distancia aproximada (mm) al borde del ala, medida sobre el costado del cuerpo."""
    x, y, z = p
    s = np.arctan2(np.abs(x), -(y - YC)) * 9.0          # 0 delante, ~28 en la espalda
    ds, dz = s - ALA_C[0], z - ALA_C[1]
    a1 = ds * np.cos(ALA_GIRO) + dz * np.sin(ALA_GIRO)
    b1 = -ds * np.sin(ALA_GIRO) + dz * np.cos(ALA_GIRO)
    return (np.hypot(a1 / ALA_A, b1 / ALA_B) - 1.0) * ALA_A, z


def alas(p):
    """Lo que las alas engordan el cuerpo (mm): borde redondeado y surcos de las plumas largas."""
    sd, z = ala_silueta(p)
    grosor = (2.1 + 0.7 * rampa(z, 8.0, 20.0)) * (1.0 - rampa(z, 22.0, 28.5))   # se funde bajo la cabeza
    b = grosor * suave(-sd / 2.0)
    abajo = 1.0 - rampa(z, 12.0, 16.0)                    # surcos solo en la mitad de abajo
    for c in (-2.0, -3.8, -5.6):
        b = b - SURCO_PROF * np.exp(-((sd - c) / (SURCO * 1.15)) ** 2) * abajo * (sd < 0)
    return b


def uves_pecho(p, dcuerpo):
    """Plumas de la barriga, bajo el libro: siete escamas pequeñas en tresbolillo (como en la
    lechuza de las monedas griegas), en media caña suave que se desvanece en las puntas.
    Tres arcos largos de lado a lado parecían costillas."""
    x, y, z = p
    S, T = np.broadcast_arrays(x, z + 0 * y)
    d = np.full(S.shape, esc.FAR)
    tt = np.zeros(S.shape)
    for zc, xs in ((11.4, (-2.3, 2.3)), (8.7, (-4.4, 0.0, 4.4)), (6.0, (-2.3, 2.3))):
        for xc in xs:
            escama = [(xc - 1.35, zc + 0.95), (xc - 0.7, zc + 0.18), (xc, zc), (xc + 0.7, zc + 0.18),
                      (xc + 1.35, zc + 0.95)]
            di, ti = esc.distancia_a_linea(S, T, escama)
            tt = np.where(di < d, ti, tt)
            d = np.minimum(d, di)
    r = 0.6 - 0.32 * (2.0 * tt - 1.0) ** 2
    return np.maximum(np.sqrt(d * d + dcuerpo * dcuerpo) - r, y - (YC - 2.0))


# =====================================================================
#  Cabeza y cara
# =====================================================================
def cabeza_bruta(p):
    d = elip(p, tuple(CABEZA_C), CABEZA_R)
    for s in (1.0, -1.0):                                  # penachos cortos y suaves
        d = smin(d, esc.cono_redondo(p, de_cabeza(s * 6.8, 0.4, 6.6), de_cabeza(s * 9.6, 1.0, 10.3), 3.0, 1.25), 3.0)
    return d


def cara(p, d):
    q = esc.a_local(p, tuple(CABEZA_C), HU, HF, HH)
    a, f, h = q
    for s in (1.0, -1.0):
        d = restar(d, elip(q, (s * 5.1, 10.9, 0.4), (8.0, 4.0, 8.4)), 1.6)          # discos de la cara (anchos: si
        #                                       abrazan el ojo de cerca, parecen unas gafas)
    for s in (1.0, -1.0):
        oa = a - s * OJO_A
        ojo = elip(q, (s * OJO_A, 6.4, OJO_H), (OJO_R, 2.0, OJO_R))                # ojo abombado
        # párpado de arriba algo caído y un poco más bajo por fuera (mirada serena)
        parpado = cortar(ojo - 0.4, PARPADO - 0.14 * s * oa - (h - OJO_H), 0.3)
        d = smin(d, ojo, 0.7)
        d = smin(d, parpado, 0.15)
        # ojo de escultura clásica: iris en cuenco poco hondo y pupila taladrada, algo bajadas
        # (mira al libro). Sin anillo del iris: con él y el borde del ojo, parecían unas gafas.
        d = restar(d, elip(q, (s * OJO_A, 8.4 + 3.0 - 0.6, OJO_H - 0.45), (3.0, 3.0, 3.0)), 0.25)    # iris
        d = restar(d, elip(q, (s * OJO_A, 7.8 + 0.9 - 0.6, OJO_H - 0.55), (0.95, 0.95, 0.95)), 0.12)  # pupila
    # pico corto, curvado hacia abajo
    pico = hmin(esc.cono_redondo(p, de_cabeza(0.0, 7.2, 0.0), de_cabeza(0.0, 9.0, -2.2), 1.75, 1.05),
                esc.cono_redondo(p, de_cabeza(0.0, 9.0, -2.2), de_cabeza(0.0, 8.6, -3.3), 1.05, 0.78))
    return smin(d, pico, 0.9)


# =====================================================================
#  Libro abierto
# =====================================================================
LIBRO_O = np.array([0.0, YC - 7.9, LIBRO_Z])


def libro(p):
    u, v, w = esc.a_local(p, tuple(LIBRO_O), BU, BV, BW)
    au = np.abs(u)
    U, V = LIBRO_U, LIBRO_V
    c = au * np.tan(np.radians(7.0))                                      # tapas en V muy abierta
    T = 0.6 + 2.7 * (1.0 - np.exp(-au / 1.6)) - 0.4 * rampa(au, U - 2.2, U)     # grosor de las hojas
    top = c + T
    paginas = inter_r(inter_r(np.maximum(c - w, w - top), au - U, 0.3), np.abs(v) - V, 0.3)
    tapas = inter_r(inter_r(np.maximum(c - 0.85 - w, w - c - 0.05), au - U - 0.45, 0.35), np.abs(v) - V - 0.45, 0.35)
    lomo = inter_r(np.sqrt(u ** 2 + (w + 0.5) ** 2) - 1.1, np.abs(v) - V - 0.45, 0.3)
    d = smin(smin(paginas, tapas, 0.12), lomo, 0.3)
    # Todos los surcos van acotados por los dos lados: si no, siguen más allá del libro y cortan
    # el pecho o las alas (túneles).
    # líneas de las hojas en el canto de delante y en los de los lados (doblan la esquina enteras:
    # si se cortan antes, la esquina queda como un puente sobre el surco = túnel)
    g = esc.FAR
    for frac in (0.36, 0.70):
        lvl = c + T * frac
        # (no llegan al lomo, donde las hojas son finas, ni a las esquinas: si los surcos de dos
        # caras se tocan bajo una esquina, la esquina queda como un puente = túnel)
        g = np.minimum(g, mx(np.abs(w - lvl) - SURCO * 0.8, (V - SURCO_PROF) - v, v - (V + 1.0),
                             au - (U - 1.2), 3.0 - au))
        g = np.minimum(g, mx(np.abs(w - lvl) - SURCO * 0.8, (U - SURCO_PROF) - au, au - (U + 1.0),
                             np.abs(v) - (V - 1.2)))
    # líneas de texto (párrafos de largo distinto)
    # (empiezan lejos del pecho: si una línea pasa a < 1 mm de él, la unión suave con el pecho
    # hace de puente sobre el surco = túnel; pasó con una línea en v = -1,9)
    for vk, corto in ((-0.25, 0.4), (1.15, 0.0), (2.55, 1.2), (3.9, 3.6)):
        g = np.minimum(g, mx(np.abs(v - vk) - SURCO, (top - SURCO_PROF) - w, w - (top + 1.0),
                             au - (U - 1.5 - corto), 2.0 - au))
    return restar(d, g, 0.08)


def manos(p):
    """Puntas de las alas que suben por delante y sujetan las esquinas del libro por debajo."""
    d = esc.FAR
    for s in (1.0, -1.0):
        d = np.minimum(d, elip(p, de_libro(s * (LIBRO_U - 2.0), -0.8, -1.5), (2.7, 3.4, 1.8)))
    # y la barriga sube a recibir el lomo: el libro no queda en el aire (se imprime sin soportes
    # y no quedan túneles entre el libro, las alas y el pecho)
    d = smin(d, elip(p, de_libro(0.0, -1.2, -2.0), (7.5, 3.4, 2.2)), 1.5)
    # el canto de atrás del libro se hunde en el pecho en todo su ancho (sin huecos detrás)
    return smin(d, elip(p, de_libro(0.0, -LIBRO_V - 0.8, 0.4), (LIBRO_U - 0.8, 2.0, 1.9)), 1.0)


# =====================================================================
#  Patas
# =====================================================================
def patas(p):
    d = esc.FAR
    for s in (1.0, -1.0):
        d = np.minimum(d, elip(p, (s * 3.8, YC - 5.0, 0.9), (2.7, 3.0, 1.5)))
    return d


def campo(X, Y, Z):
    # sin recorte por franjas: cabeza y libro van en ejes girados
    esc._SLAB[0], esc._SLAB[1] = -1.0e4, 1.0e4
    p = (X, Y + Y_AJUSTE, Z)
    d = cuerpo(p) - alas(p)
    d = smin(d, manos(p), 2.0)
    d = restar(d, uves_pecho(p, d), 0.3)
    d = smin(d, patas(p), 1.2)
    d = smin(d, cabeza_bruta(p), 5.0)
    d = cara(p, d)
    d = smin(d, libro(p), 0.8)
    return np.maximum(d, -Z)


LIMITES = ((-16.0, 16.0), (-13.0, 13.0), (-0.8, 52.0))

if __name__ == "__main__":
    esc.principal(campo, LIMITES, "figura_v1.stl", res_final=RES_FINAL, suavizado=SUAVIZADO,
                  titulo="Closet Awards - El mas sabio v1", carpeta=AQUI)
