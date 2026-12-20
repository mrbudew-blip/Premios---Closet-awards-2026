# -*- coding: utf-8 -*-
"""
CORREA DEL AÑO — figura v1: cachorro sentado con collar y correa (estilo figura de vinilo).

Excepción a la norma "sin chibi / sin cara": la pidió el usuario para este premio (perro simpático
tipo figura de colección). Se mantiene: todo de oro liso, un solo color, sin pelo ni texturas.

Composición (vista de frente, la placa mira a -Y):
  - Cachorro sentado de frente, compacto, pecho algo fuera. Cabeza grande (casi la mitad de la
    altura), ladeada ~10° (la coronilla hacia la izquierda del público) y barbilla algo levantada,
    como si mirara a su dueño.
  - Cara: mofletes, hocico corto con nariz en relieve, sonrisa grabada y lengüita gruesa; ojos
    grandes y lisos, algo abombados. Orejas caídas y redondeadas, pegadas a la cabeza por arriba.
  - Patas delanteras cortas y gruesas; muslos redondos a los lados con las patas traseras asomando
    delante; cola corta sobre la base, en el lado contrario a la correa.
  - Collar liso con un mosquetón macizo (sin agujeros) en el lado derecho del público.
  - Correa: cinta plana (3,4 x 1,6 mm vista, más 2,5 mm metida en el cuerpo) que sale del mosquetón,
    baja por el costado y el muslo derechos, llega a la base y termina en un asa gruesa tumbada en
    la base, con el extremo cosido junto a la propia correa (como un asa de verdad).
    La cinta se calcula como un barrido de un rectángulo redondeado a lo largo de una curva pegada
    a la piel (proyectada sobre el cuerpo y el suelo), con el lado de dentro hundido en el cuerpo:
    toda la correa se apoya; nada queda al aire.

Salida: figura_v1.stl junto a este archivo. Escala 1, mm. Apoyo en z = 0, centrada.
Uso:   python figura_v1.py  (final) · --res 0.25 (prueba) · --revisar (grosores)
"""
import os
import sys

import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.spatial import cKDTree

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "..", "lib"))
import escultura as esc   # noqa: E402
from escultura import smin, restar, elip   # noqa: E402

RES_FINAL = 0.1
SUAVIZADO = 5
esc._SLAB[0], esc._SLAB[1] = -1.0e4, 1.0e4     # piezas en ejes girados: sin recorte por franjas

# =====================================================================
#  Medidas principales (mm, escala 1, coordenadas del perro: x=0 en su centro)
# =====================================================================
X_DESPLAZA = -7.55        # el perro va algo a la izquierda: perro + asa quedan centrados
Y_DESPLAZA = 0.0

CABEZA_C = np.array([0.0, 1.0, 31.0])
CABEZA_R = (11.5, 9.0, 10.0)
LADEO = 8.0               # grados (la coronilla hacia la izquierda del público)
BARBILLA = 6.0            # grados (barbilla levantada)

SURCO_R = 0.55            # radio de la media caña de la boca (1,1 mm de ancho, ~0,5 de hondo)

CORREA_ANCHO = 4.2        # cinta por el cuerpo
CORREA_ALTO = 1.8         # lo que sobresale de la piel
CORREA_HUNDE = 2.5        # lo que entra en el cuerpo (rellena los huecos de debajo)
ASA_ANCHO = 3.8           # cinta del asa (más gruesa)
ASA_ALTO = 2.4

_p, _r = np.radians(BARBILLA), np.radians(LADEO)
_U = np.array([1.0, 0.0, 0.0])
_F = np.array([0.0, -np.cos(_p), np.sin(_p)])
_H = np.array([0.0, np.sin(_p), np.cos(_p)])
HU = _U * np.cos(_r) + _H * np.sin(_r)          # ejes de la cabeza: a (lado), f (cara), h (arriba)
HF = _F
HH = _H * np.cos(_r) - _U * np.sin(_r)


def inter_r(a, b, r):
    """Intersección de dos zonas con la arista redondeada (radio r)."""
    q1, q2 = a + r, b + r
    return np.sqrt(np.maximum(q1, 0) ** 2 + np.maximum(q2, 0) ** 2) + np.minimum(np.maximum(q1, q2), 0) - r


def elip_ejes(q, c, ejes, r):
    """Elipsoide con ejes propios (tres vectores unitarios) en las coordenadas q."""
    d = [q[i] - c[i] for i in range(3)]
    loc = [d[0] * e[0] + d[1] * e[1] + d[2] * e[2] for e in ejes]
    return elip(loc, (0.0, 0.0, 0.0), r)


# =====================================================================
#  Cuerpo
# =====================================================================
def cuerpo(p):
    d = elip(p, (0.0, 2.6, 6.6), (9.4, 8.0, 6.9))                       # caderas (sentado)
    d = smin(d, elip(p, (0.0, 0.6, 13.5), (8.2, 6.6, 8.2)), 4.0)        # pecho
    d = smin(d, elip(p, (0.0, 1.4, 20.0), (6.0, 5.4, 4.2)), 3.0)        # cuello
    for s in (1.0, -1.0):
        muslo = esc.cono_redondo(p, (s * 6.4, 5.2, 6.6), (s * 7.0, -2.0, 4.6), 4.6, 4.0)
        d = smin(d, muslo, 2.5)
        d = smin(d, elip(p, (s * 7.2, -5.0, 1.4), (2.6, 3.6, 1.7)), 1.2)   # pata trasera
        pata = esc.cono_redondo(p, (s * 3.5, -2.4, 13.0), (s * 3.8, -4.9, 2.9), 3.0, 2.5)
        d = smin(d, pata, 2.2)                                               # pata delantera
        d = smin(d, elip(p, (s * 3.8, -6.1, 1.5), (2.8, 3.4, 1.8)), 1.2)     # mano
    # relleno bajo la correa donde baja del muslo al suelo: el muslo se mete hacia dentro junto al
    # suelo y la cinta quedaba de puente sobre ese hueco (burbuja cerrada y rendija)
    d = smin(d, elip(p, (11.0, 3.4, 1.2), (2.8, 3.2, 2.0)), 2.0)
    # suela: rellena por debajo entre patas, caderas y cola. Sin ella la huella en la base eran 5 islas
    # unidas por arriba y quedaban rendijas de < 1 mm entre el perro y la base (trampas de resina)
    # (pequeña, baja y metida bajo el cuerpo: más grande se veía como un charco entre las patas)
    suela = elip(p, (0.0, 1.5, 0.0), (8.8, 6.0, 1.0))
    suela = smin(suela, elip(p, (-7.8, 5.2, 0.0), (3.2, 3.0, 1.0)), 1.5)     # hacia la cola
    d = smin(d, suela, 1.2)
    cola = esc.tubo(p, [(-4.0, 8.6, 5.0), (-7.6, 8.4, 2.2), (-10.8, 6.4, 1.6), (-11.8, 3.2, 1.6)],
                    [2.2, 2.0, 1.8, 1.5], 0.8)
    return smin(d, cola, 2.0)


# =====================================================================
#  Cabeza y cara
# =====================================================================
def oreja(q, s):
    sw = np.radians(8.0)
    largo = (s * np.sin(sw), 0.0, -np.cos(sw))
    grueso = (s * np.cos(sw), 0.0, np.sin(sw))
    lobulo = elip_ejes(q, (s * 11.3, 0.9, 0.0), (grueso, (0.0, 1.0, 0.0), largo), (1.9, 4.6, 5.9))
    t = np.radians(38.0)                                   # pliegue de arriba, sobre la cabeza
    n1 = (s * np.sin(t), 0.0, np.cos(t))
    t1 = (s * np.cos(t), 0.0, -np.sin(t))
    raiz = elip_ejes(q, (s * 9.4, 0.8, 6.6), (n1, (0.0, 1.0, 0.0), t1), (2.0, 4.0, 2.8))
    return smin(lobulo, raiz, 2.0)


def cabeza(p):
    q = esc.a_local(p, tuple(CABEZA_C), HU, HF, HH)
    a, f, h = q
    d = elip(q, (0.0, 0.0, 0.0), CABEZA_R)
    for s in (1.0, -1.0):
        d = smin(d, elip(q, (s * 5.2, 4.6, -4.0), (4.4, 4.0, 3.8)), 3.0)     # mofletes
    d = smin(d, elip(q, (0.0, 6.9, -3.5), (5.2, 3.8, 3.4)), 2.0)              # hocico
    d = smin(d, elip(q, (0.0, 5.8, -6.6), (3.4, 2.8, 1.9)), 1.4)              # barbilla
    nariz = smin(elip(q, (0.0, 10.3, -1.5), (2.3, 1.5, 1.3)), elip(q, (0.0, 10.1, -2.4), (1.2, 1.3, 1.0)), 0.8)
    d = smin(d, nariz, 0.35)
    # sonrisa: media caña redonda sobre la piel, solo por delante
    S, T = np.broadcast_arrays(a, h)
    dm = esc.FAR
    for s in (1.0, -1.0):
        linea = [(0.0, -3.5), (0.0, -4.3), (s * 1.3, -5.1), (s * 2.7, -4.9), (s * 3.6, -4.1)]
        dm = np.minimum(dm, esc.distancia_a_linea(S, T, linea)[0])
    d = restar(d, np.maximum(np.sqrt(dm * dm + d * d) - SURCO_R, 5.0 - f), 0.2)
    d = smin(d, elip(q, (0.9, 9.4, -6.3), (1.9, 1.4, 2.2)), 0.5)               # lengüita
    for s in (1.0, -1.0):                                                      # ojos
        g = np.radians(22.0) * s
        ejes = ((np.cos(g), -np.sin(g), 0.0), (np.sin(g), np.cos(g), 0.0), (0.0, 0.0, 1.0))
        d = smin(d, elip_ejes(q, (s * 4.6, 7.6, 0.9), ejes, (2.5, 1.7, 3.0)), 0.3)
        d = smin(d, oreja(q, s), 1.5)
    return d


# =====================================================================
#  Collar y mosquetón
# =====================================================================
COLLAR_C = np.array([0.0, 1.4, 21.4])
_t = np.radians(12.0)
COLLAR_N = np.array([0.0, -np.sin(_t), np.cos(_t)])     # más bajo por delante


def collar(p, d0):
    plano = (p[0] - COLLAR_C[0]) * COLLAR_N[0] + (p[1] - COLLAR_C[1]) * COLLAR_N[1] + (p[2] - COLLAR_C[2]) * COLLAR_N[2]
    banda = inter_r(np.abs(plano) - 1.4, d0 - 1.1, 0.5)
    # sin pasar de un cilindro alrededor del cuello: en el pliegue de la nuca (bajo la cabeza)
    # la banda rellenaba el hueco y se veía como una repisa plana
    radio = np.hypot(p[0] - COLLAR_C[0], (p[1] - COLLAR_C[1]) * 1.1) - 7.6
    return inter_r(banda, radio, 0.6)


MOSQ_A = (4.0, -4.3, 20.2)
MOSQ_B = (5.0, -4.9, 17.6)


def mosqueton(p):
    return esc.cono_redondo(p, MOSQ_A, MOSQ_B, 1.5, 1.75)


# =====================================================================
#  Correa: curva pegada a la piel + barrido de una cinta
# =====================================================================
PUNTOS_CORREA = [
    # del mosquetón baja en diagonal por delante del pecho, rodea el costado y el muslo derechos
    (5.0, -4.6, 18.2), (6.6, -4.4, 15.0), (8.6, -3.0, 12.0), (10.6, -0.5, 9.0), (12.0, 2.0, 5.5),
    (12.6, 3.4, 2.0), (13.2, 4.0, 0.0), (14.2, 1.5, 0.0), (14.8, -1.5, 0.0),
    # asa: lazo alargado hacia la derecha; vuelve y se cose junto a la propia correa
    (15.0, -3.8, 0.0), (16.0, -6.6, 0.0), (18.5, -8.2, 0.0), (22.0, -8.6, 0.0), (25.6, -7.8, 0.0),
    (27.8, -5.4, 0.0), (27.4, -2.6, 0.0), (25.2, -1.0, 0.0), (21.6, -0.4, 0.0), (18.2, 0.0, 0.0),
    (16.0, 0.4, 0.0), (14.6, 0.6, 0.0)]
INICIO_ASA = 9            # índice del primer punto del asa


def apoyo(P):
    """Superficie sobre la que se pega la correa: cuerpo + cabeza fundidos con el suelo."""
    p = (P[:, 0], P[:, 1], P[:, 2])
    d = smin(cuerpo(p), cabeza(p), 2.5)
    return smin(d, P[:, 2], 3.0)      # (unión con el suelo amplia: la cinta dobla sin esquina)


def _gradiente(P, e=0.03):
    g = np.zeros_like(P)
    for i in range(3):
        dp = np.zeros(3)
        dp[i] = e
        g[:, i] = (apoyo(P + dp) - apoyo(P - dp)) / (2 * e)
    return g


def _proyectar(P, veces):
    for _ in range(veces):
        d = apoyo(P)
        g = _gradiente(P)
        P = P - (d / np.maximum((g * g).sum(1), 1e-6))[:, None] * g
    return P


def _sacar(P, veces):
    """Como _proyectar, pero solo mueve los puntos que están dentro del apoyo."""
    for _ in range(veces):
        d = apoyo(P)
        g = _gradiente(P)
        mover = np.minimum(d, 0.0)
        P = P - (mover / np.maximum((g * g).sum(1), 1e-6))[:, None] * g
    return P


def _hacer_correa(paso=0.05):
    K = np.array(PUNTOS_CORREA, float)
    s = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(K, axis=0), axis=1))])
    # tramos rectos entre los puntos y luego suavizado: como una B-spline, nunca se pasa de largo
    # ni hace bucles en los giros cerrados (con CubicSpline la curva se doblaba sobre sí misma al
    # llegar al suelo y el borde de la cinta salía "moteado")
    ss = np.arange(0.0, s[-1], paso)
    P = np.stack([np.interp(ss, s, K[:, i]) for i in range(3)], 1)
    P = gaussian_filter1d(P, 25, axis=0, mode="nearest")
    P = _proyectar(P, 6)
    # al proyectar sobre el rincón muslo-suelo la curva se dobla en un radio de 0,5 mm; se suaviza
    # otra vez y solo se empujan hacia fuera los puntos que quedan dentro del cuerpo: la cinta
    # redondea el rincón y la parte hundida rellena lo de debajo
    for _ in range(12):                    # suavizar y sacar, varias veces: converge a una curva
        P = gaussian_filter1d(P, 15, axis=0, mode="nearest")   # lisa pegada a la piel o justo encima
        P = _sacar(P, 2)
    P = gaussian_filter1d(P, 15, axis=0, mode="nearest")
    N = _gradiente(P)
    N /= np.linalg.norm(N, axis=1)[:, None]
    N = gaussian_filter1d(N, 40, axis=0, mode="nearest")
    T = np.gradient(P, axis=0)
    T /= np.linalg.norm(T, axis=1)[:, None]
    B = np.cross(T, N)
    B /= np.linalg.norm(B, axis=1)[:, None]
    N = np.cross(B, T)
    asa = rampa_np(ss, s[INICIO_ASA] - 3.0, s[INICIO_ASA])
    ancho = CORREA_ANCHO + (ASA_ANCHO - CORREA_ANCHO) * asa
    alto = CORREA_ALTO + (ASA_ALTO - CORREA_ALTO) * asa
    return P, T, N, B, ancho / 2.0, alto


def rampa_np(x, a, b):
    t = np.clip((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def _partes():
    """La correa en dos tramos que se solapan 3 mm: la cinta (mosquetón -> principio del asa) y el
    asa. Cada tramo se calcula aparte y se funden con smin: así la punta del asa, cosida sobre la
    cinta, y la esquina de la gota quedan rellenas (un solo barrido que se pisa a sí mismo dejaba
    rendijas y la punta mal tapada)."""
    P, T, N, B, HW, ALTO = _hacer_correa()
    s = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    K = np.array(PUNTOS_CORREA, float)
    corte = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(K, axis=0), axis=1))])[INICIO_ASA]
    corte *= s[-1] / np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(K, axis=0), axis=1))])[-1]
    partes = []
    for m in (s <= corte + 1.5, s >= corte - 1.5):
        Pm = P[m]
        partes.append((Pm, T[m], N[m], B[m], HW[m], ALTO[m], cKDTree(Pm), (Pm.min(0) - 4.5, Pm.max(0) + 4.5)))
    return partes


PARTES = _partes()


def _tramo(P, parte, k=24, trozo=150000):
    """Distancia a un tramo de cinta = unión de rodajas finas (una por muestra de la curva, de
    largo igual al paso entre muestras), con las k muestras más cercanas a cada punto.
    Tomar solo la muestra más cercana daba saltos en la distancia en las curvas cerradas
    (trocitos sueltos en la malla final)."""
    C_P, C_T, C_N, C_B, C_HW, C_ALTO, arbol, caja = parte
    paso = np.linalg.norm(np.diff(C_P, axis=0), axis=1)
    # rodajas que se solapan de sobra: en la cara de fuera de las curvas se abren en abanico
    medio = 2.0 * np.maximum(np.concatenate([[paso[0]], paso]), np.concatenate([paso, [paso[-1]]]))
    out = np.full(len(P), esc.FAR)
    sel = np.flatnonzero(np.all((P >= caja[0]) & (P <= caja[1]), axis=1))
    if len(sel):
        dist, _ = arbol.query(P[sel], k=1, distance_upper_bound=4.5, workers=-1)
        sel = sel[np.isfinite(dist)]
    hunde, rr = CORREA_HUNDE, 0.6
    for j in range(0, len(sel), trozo):
        s = sel[j:j + trozo]
        sub = P[s]
        _, idx = arbol.query(sub, k=k, workers=-1)
        o = sub[:, None, :] - C_P[idx]
        t = (o * C_T[idx]).sum(2)
        a = (o * C_B[idx]).sum(2)
        n = (o * C_N[idx]).sum(2)
        hw, alto = C_HW[idx], C_ALTO[idx]
        nc = (alto - hunde) / 2.0
        ht = (alto + hunde) / 2.0
        qx = np.abs(a) - hw + rr
        qy = np.abs(n - nc) - ht + rr
        d2 = np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - rr
        dt = np.abs(t) - medio[idx]
        # dentro de la rodaja vale la distancia de la sección (no la del grosor de la rodaja, que es
        # finísimo); fuera de ella, la distancia a la rodaja (así se cierran los extremos)
        caja3 = np.where(dt <= 0, d2, np.hypot(np.maximum(d2, 0), dt))
        out[s] = caja3.min(1)
    return out


def correa(p):
    X, Y, Z = np.broadcast_arrays(*p)
    P = np.stack([X.ravel(), Y.ravel(), Z.ravel()], 1).astype(np.float64)
    return smin(_tramo(P, PARTES[0]), _tramo(P, PARTES[1]), 0.8).reshape(X.shape)


def campo(X, Y, Z):
    esc._SLAB[0], esc._SLAB[1] = -1.0e4, 1.0e4
    p = (X - X_DESPLAZA, Y - Y_DESPLAZA, Z)
    d0 = smin(cuerpo(p), cabeza(p), 2.5)
    d = smin(d0, collar(p, d0), 1.0)      # (1,0: el borde de arriba se funde con la cabeza, sin rendija)
    d = smin(d, mosqueton(p), 0.5)
    d = smin(d, correa(p), 0.8)
    return np.maximum(d, -Z)


LIMITES = ((-24.0, 24.0), (-13.0, 13.0), (-0.8, 46.0))

if __name__ == "__main__":
    esc.principal(campo, LIMITES, "figura_v1.stl", res_final=RES_FINAL, suavizado=SUAVIZADO,
                  titulo="Closet Awards - Correa del ano v1", carpeta=AQUI)
