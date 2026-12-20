# -*- coding: utf-8 -*-
"""
BOCA SUELTA (el que más veces ha dicho algo fuera de lugar) — figura v1:
burbuja de cómic con un "grawlix" ( #  @  *  ! ) en relieve.

Composición (la placa mira a -Y), sobre la idea de la burbuja de «Deja en visto»:
  - Burbuja de pie, gruesa, de canto redondeado y caras abombadas (se "infla" a partir de
    su silueta). El contorno tiene abultamientos suaves e irregulares, como un grito de
    cómic, pero sin puntas: todo curvas gordas.
  - El pico de la burbuja, abajo a la izquierda, baja curvándose hasta la base y se ensancha
    en un pie: la burbuja se apoya en su propio pico. Una sola forma.
  - Cuatro símbolos grandes en la cara delantera, dibujados con trazos gruesos (no con una
    tipografía), con lomo redondeado y fundidos con la cara. Algo ladeados y a distintas
    alturas para que tengan movimiento. La espalda queda lisa.

Salida: figura_v1.stl junto a este archivo. Escala 1, mm. Apoyo en z = 0, centrada.
Uso:   python figura_v1.py  (final) · --res 0.25 (prueba) · --revisar (grosores)
       python figura_v1.py --plano  (dibujo 2D de la composición en plano_v1.png)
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
CENTRO = (0.0, 25.4)          # centro de la burbuja (x, z)
MEDIO_ANCHO = 23.2            # semiejes de la burbuja (antes de los abultamientos)
MEDIO_ALTO = 17.4
CUADRADO = 2.7                # exponente: 2 = elipse; más = más rectangular
LOBULOS = 8                   # abultamientos del contorno
LOBULO_HONDO = 0.02           # cuánto entra el contorno entre dos abultamientos (fracción)
CIERRE = 2.4                  # redondeo de los entrantes entre abultamientos (mm)
PLANO_Y = 1.6                 # la burbuja se coloca aquí en Y (centra el conjunto)

ANCHO_CANTO = 3.6             # ancho del canto redondeado
FRENTE_BORDE, FRENTE_CENTRO = 4.0, 5.6     # grosor de la mitad delantera (borde -> centro)
DORSO_BORDE, DORSO_CENTRO = 4.0, 4.8       # grosor de la mitad trasera
DIFUMINADO = 6.0              # cuánto se suaviza la silueta para el abombado

TRAZO = 2.8                   # grosor de los trazos de los símbolos (el @, algo menos)
RELIEVE = 2.2                 # lo que sobresalen de la cara
FUSION = 0.8                  # unión suave de los símbolos con la cara
HOMBRO = 1.25                 # redondeo del lomo: casi un tubo (una cara plana refleja oscuro
                              # en el oro y el trazo parece hueco)
REDONDEO_SIMB = 0.45          # redondeo de los rincones entre trazos (mm)

# Símbolos: (tipo, centro x, centro z, alto, giro en grados (+ = antihorario), grosor del trazo)
SIMBOLOS = [
    ("#", -13.4, 32.0, 10.0, -10.0, TRAZO),
    ("@", -2.0, 20.8, 14.0, 8.0, 2.5),
    ("*", 8.8, 32.6, 10.2, 14.0, TRAZO),
    ("!", 16.6, 22.4, 14.6, -9.0, TRAZO),
]

# Pico + pie: baja desde la parte de abajo de la burbuja hasta la base (polígono x, z)
COLA = [(-19.6, 14.0), (-20.6, 8.0), (-21.4, 4.0), (-22.4, 1.2), (-23.6, -1.0), (-12.4, -1.0),
        (-14.4, 1.2), (-15.2, 4.0), (-13.6, 7.6), (-9.0, 11.6)]


def _elipse(x, z, a, b):
    """Distancia (aproximada) a una elipse de semiejes a (en x) y b (en z)."""
    k0 = np.sqrt((x / a) ** 2 + (z / b) ** 2)
    k1 = np.sqrt((x / (a * a)) ** 2 + (z / (b * b)) ** 2)
    return k0 * (k0 - 1.0) / np.maximum(k1, 1e-6)


def _contorno():
    """Contorno de la burbuja: superelipse con abultamientos suaves e irregulares (x, z).
    (Probadas puntas romas: la burbuja parecía una patata derretida.)"""
    th = np.linspace(0.0, 2 * np.pi, 1440, endpoint=False)
    c, s = np.cos(th), np.sin(th)
    r0 = (np.abs(c / MEDIO_ANCHO) ** CUADRADO + np.abs(s / MEDIO_ALTO) ** CUADRADO) ** (-1.0 / CUADRADO)
    # fase deformada: abultamientos de distinto tamaño
    t = LOBULOS * th + 0.9 * np.sin(2 * th + 0.5) + 0.7 * np.sin(3 * th + 1.9)
    amp = LOBULO_HONDO * (1.0 + 0.35 * np.sin(5 * th + 0.3))
    r = r0 * (1.0 - amp + amp * np.abs(np.cos(t / 2)) ** 0.8)
    return np.column_stack([CENTRO[0] + r * c, CENTRO[1] + r * s])


def _arco(cx, cz, r, a0, a1, n=48):
    a = np.radians(np.linspace(a0, a1, n))
    return np.column_stack([cx + r * np.cos(a), cz + r * np.sin(a)])


def _trazos(tipo, h, trazo):
    """Trazos de un símbolo en coordenadas locales (centro 0, alto h): lista de
    (polilínea, medio grosor al principio, medio grosor al final)."""
    w = trazo / 2
    if tipo == "#":
        dx, dz, ex = 0.25 * h, 0.24 * h, 0.44 * h
        lean = 0.07 * h
        return [(np.array([(-dx - lean, -h / 2), (-dx + lean, h / 2)]), w, w),
                (np.array([(dx - lean, -h / 2), (dx + lean, h / 2)]), w, w),
                (np.array([(-ex, dz), (ex, dz)]), w, w),
                (np.array([(-ex, -dz), (ex, -dz)]), w, w)]
    if tipo == "@":
        ri, ro = 0.18 * h, 0.465 * h
        anillo = _arco(0.0, 0.0, ri, 0, 360, 64)
        tallo = np.array([(ri, ri * 1.1), (ri, -0.45 * ri)])
        gancho = esc.bezier(np.array([(ri, -0.45 * ri), (ri + 0.2, -ri - 0.9),
                                      (ro * 0.93, -ro * 0.55), (ro * np.cos(np.radians(-22)),
                                                                 ro * np.sin(np.radians(-22)))]), 24)
        exterior = _arco(0.0, 0.0, ro, -22, 300, 96)
        return [(anillo, w, w), (np.vstack([tallo, gancho[1:], exterior[1:]]), w, w)]
    if tipo == "*":
        brazo = 0.5 * h
        out = []
        for k in range(5):
            a = np.radians(90 + 72 * k)
            out.append((np.array([(0.0, 0.0), (brazo * np.cos(a), brazo * np.sin(a))]), w * 1.08, w))
        return out
    if tipo == "!":
        return [(np.array([(0.0, 0.5 * h), (0.0, -0.06 * h)]), w * 1.35, w * 0.95),
                (np.array([(0.0, -0.4 * h), (0.0, -0.4 * h + 1e-3)]), w * 1.4, w * 1.4)]
    raise ValueError(tipo)


def _tablas():
    paso = 0.05
    ss = np.arange(-27.0, 27.0 + paso / 2, paso)
    tt = np.arange(-4.0, 46.0 + paso / 2, paso)
    S, T = np.meshgrid(ss, tt, indexing="ij")
    from skimage.draw import polygon2mask

    def a_rejilla(pol):
        pol = np.asarray(pol)
        return np.column_stack([(pol[:, 0] - ss[0]) / paso, (pol[:, 1] - tt[0]) / paso])

    # --- silueta: burbuja con abultamientos + pico, con los entrantes redondeados ---
    mask = polygon2mask(S.shape, a_rejilla(_contorno())) | polygon2mask(S.shape, a_rejilla(COLA))
    dil = ndimage.distance_transform_edt(~mask) * paso <= CIERRE
    mask = ndimage.distance_transform_edt(dil) * paso > CIERRE
    d_out = ndimage.distance_transform_edt(~mask) * paso
    d_in = ndimage.distance_transform_edt(mask) * paso
    sdf = ndimage.gaussian_filter(np.where(mask, -d_in + paso / 2, d_out - paso / 2), 4.0)

    B = ndimage.gaussian_filter(mask.astype(np.float32), DIFUMINADO / paso)
    u = np.clip((B - 0.5) / (0.95 - 0.5), 0.0, 1.0)
    g = 1.0 - (1.0 - u) ** 2
    ff = FRENTE_BORDE + (FRENTE_CENTRO - FRENTE_BORDE) * g
    fb = DORSO_BORDE + (DORSO_CENTRO - DORSO_BORDE) * g
    pie = 1.6 * (1.0 - esc.rampa(T, 0.0, 6.0))       # el pie se ensancha hacia la base
    ff, fb = ff + pie, fb + pie

    # --- símbolos: zona ocupada por los trazos (grosor variable a lo largo de cada trazo) ---
    q = np.full(S.shape, np.inf)
    masks = []
    for tipo, cx, cz, h, giro, trazo in SIMBOLOS:
        qi = np.full(S.shape, np.inf)
        a = np.radians(giro)
        rot = np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]])
        # solo la ventana del símbolo (más rápido)
        i0, i1 = np.searchsorted(ss, [cx - h, cx + h])
        j0, j1 = np.searchsorted(tt, [cz - h, cz + h])
        Sv, Tv = S[i0:i1, j0:j1], T[i0:i1, j0:j1]
        for linea, w0, w1 in _trazos(tipo, h, trazo):
            L = linea @ rot.T + (cx, cz)
            d, uu = esc.distancia_a_linea(Sv, Tv, L)
            qi[i0:i1, j0:j1] = np.minimum(qi[i0:i1, j0:j1], d - (w0 + (w1 - w0) * uu))
        q = np.minimum(q, qi)
        masks.append(qi < 0.0)
    # separación mínima entre símbolos y hasta el canto (para revisar la composición)
    for a in range(len(masks)):
        da = ndimage.distance_transform_edt(~masks[a]) * paso
        for b in range(a + 1, len(masks)):
            print(f"hueco {SIMBOLOS[a][0]}-{SIMBOLOS[b][0]}: {da[masks[b]].min():.2f} mm")
    print(f"distancia símbolos-borde mínima: {d_in[q < 0].min():.2f} mm (canto {ANCHO_CANTO})")
    simb = q < 0.0
    # redondeo de los rincones entre trazos (cierre): sin rendijas en V entre los brazos
    dil = ndimage.distance_transform_edt(~simb) * paso <= REDONDEO_SIMB
    simb = ndimage.distance_transform_edt(dil) * paso > REDONDEO_SIMB
    qs = np.where(simb, -ndimage.distance_transform_edt(simb) * paso + paso / 2,
                  ndimage.distance_transform_edt(~simb) * paso - paso / 2)
    qs = ndimage.gaussian_filter(qs, 3.0)

    s0, t0 = ss[0], tt[0]
    return (esc.Tabla2D(sdf, s0, t0, paso, crecer_fuera=True), esc.Tabla2D(ff, s0, t0, paso),
            esc.Tabla2D(fb, s0, t0, paso), esc.Tabla2D(qs, s0, t0, paso, crecer_fuera=True),
            (ss, tt, mask, simb))


T_DIST, T_FRENTE, T_DORSO, T_SIMB, _PLANO = _tablas()


def campo(X, Y, Z):
    S, T = np.broadcast_arrays(X, Z)
    d2, ff, fb, qs = T_DIST(S, T), T_FRENTE(S, T), T_DORSO(S, T), T_SIMB(S, T)
    n = PLANO_Y - Y                                  # hacia delante (hacia el público)
    e = -d2                                          # mm hacia dentro desde el borde
    canto = _elipse(ANCHO_CANTO - e, n, ANCHO_CANTO, np.where(n >= 0.0, ff, fb))
    caras = np.maximum(n - ff, -fb - n)
    d = np.where(e < ANCHO_CANTO, canto, caras)
    # símbolos en relieve: cara de arriba casi plana y hombros redondeados (como un relieve
    # repujado); un lomo de tubo refleja una raya oscura en el centro y parece un contorno
    sb = _elipse(np.maximum(qs + HOMBRO, 0.0), n - ff, HOMBRO, RELIEVE)
    sb = np.maximum(sb, -(n - ff) - 1.0)             # solo por delante de la cara
    d = smin(d, sb, FUSION)
    return np.maximum(d, -Z)


LIMITES = ((-26.0, 26.0), (-11.0, 9.0), (-0.8, 44.0))


def plano():
    """Dibujo 2D de la composición (silueta + símbolos) para revisarla antes de esculpir."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    ss, tt, mask, simb = _PLANO
    img = np.where(simb, 2, np.where(mask, 1, 0)).T
    fig, ax = plt.subplots(figsize=(7, 7 * (tt[-1] - tt[0]) / (ss[-1] - ss[0])))
    ax.imshow(img, origin="lower", extent=(ss[0], ss[-1], tt[0], tt[-1]), cmap="copper")
    ax.add_patch(plt.Rectangle((-25, -1), 50, 0.2, color="r"))
    ax.set_title("Boca suelta v1 - plano (zona libre 50 mm en rojo)")
    fig.savefig(os.path.join(AQUI, "plano_v1.png"), dpi=160)
    print("plano ->", os.path.join(AQUI, "plano_v1.png"))


if __name__ == "__main__":
    if "--plano" in sys.argv:
        plano()
    else:
        esc.principal(campo, LIMITES, "figura_v1.stl", res_final=RES_FINAL, suavizado=SUAVIZADO,
                      titulo="Closet Awards - Boca suelta v1", carpeta=AQUI)
