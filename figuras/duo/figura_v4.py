# -*- coding: utf-8 -*-
"""
DÚO DEL AÑO — figuras v4: refinado de la v3 (pose APROBADA por el usuario: no se toca ninguna
articulación; solo volúmenes, cabeza, manos y ropa).
  Cambios de la v4: cuerpo, cuello y miembros más llenos; cabeza con nuca y frente; manos 15 %
  mayores con dedos más gruesos y fundidos entre sí; muñecas sin anillo; pliegues en camiseta y
  pantalón; tela en axilas y entrepierna. Ajustes mínimos para imprimir (sin cambiar la pose): la
  mano alzada sube 2 mm (el antebrazo ya no roza la cabeza) y los brazos que cuelgan se separan
  1-3 mm de la cadera (sin rendijas finas donde se queda la resina).
v3 (pedido por el usuario, foto de referencia refs/referencia_dap_up.png): los dos están A PUNTO DE
HACER UN «DAP UP» (saludo chocando las manos), calvos y sin cara. Camiseta, pantalón y zapatillas.
  · IZQUIERDA: casi de perfil, mirando al compañero, dando un paso hacia él; adelanta la mano
    DERECHA abierta a la altura de la cintura, con la palma hacia arriba y el pulgar arriba, para
    recibir el choque; el brazo izquierdo cae relajado.
  · DERECHA: echado hacia delante, la cabeza baja (se ríe), dando un paso hacia el compañero;
    levanta la mano DERECHA por encima de la cabeza, abierta y con la palma hacia abajo, a punto
    de bajarla para chocar; el brazo izquierdo cae relajado.
(v1-v2: pelo y otra pose; el usuario las descartó.)

Técnica: "arcilla digital" (volúmenes de distancia fundidos con uniones suaves -> marching cubes ->
alisado). Brazos, piernas, tronco, cuello, dedos y mechones son BARRIDOS: un eje curvo con una
sección (superelipse) que cambia a lo largo; así no hay tubos ni bolas encadenadas y la ropa se
marca con cambios de volumen reales (bajo de la camiseta, mangas, bajos del pantalón, cuello).

Coordenadas (escala 1, mm): las dos figuras se escriben "mirando al compañero hacia +X", con el
público en -Y y los pies en z = 0. La de la izquierda sale tal cual (coordenadas de su base: su lado
de unión es +X). La de la derecha se refleja (x -> -x) al final: su lado de unión queda en -X.
Cada figura va desplazada hacia el lado de unión (DESPLAZA_*) para que las manos se encuentren.

Uso:   python figura_v4.py                 las dos figuras, calidad final (malla 0,12 mm)
       python figura_v4.py --res 0.25      prueba rápida
       python figura_v4.py --quien izq     solo una (izq | der)
       python figura_v4.py --revisar       paredes finas y rendijas (escala 1)
Salida: figura_izq_v4.stl y figura_der_v4.stl junto a este archivo.
"""
import argparse
import os
import sys
import time

import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.spatial import cKDTree

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "..", "lib"))
import escultura as esc  # noqa: E402

VERSION = "v4"
RES_FINAL = 0.12
SUAVIZADO = 6

# ---------------------------------------------------------------- composición (mm)
DESPLAZA_IZQ = 11.0     # la figura izquierda se acerca a la unión (pelvis a 11 mm del centro de su base)
DESPLAZA_DER = 11.0     # la figura derecha se acerca a la unión
UNION_X = 35.0          # plano de unión, medido desde el centro de cada base
# punta del índice de la derecha, en coordenadas del CONJUNTO (x = 0 en la unión)
MUNECA_ALTA = (1.8, -2.5, 73.5)        # muñeca de la mano levantada (derecha), conjunto
# muñeca de la mano abierta de la izquierda, en coordenadas del conjunto
MUNECA_ABAJO = (-7.0, -5.0, 49.0)      # muñeca de la mano que espera (izquierda), conjunto

# ---------------------------------------------------------------- proporciones (8 cabezas ≈ 75 mm)
MUSLO, PIERNA = 18.6, 18.0          # cadera-rodilla, rodilla-tobillo
BRAZO, ANTEBRAZO = 12.6, 10.9       # hombro-codo, codo-muñeca
TOBILLO_Z = 4.0                     # altura del tobillo (dentro de la zapatilla)
CABEZA = 1.04                       # escala de la cabeza (la del MVP v5, algo mayor)
MANO = 1.15                         # escala de las manos (algo grandes: se leen mejor)
CAMISETA = 0.5                      # escalón del bajo de la camiseta y de las mangas (>= 0,4)

FAR = 1.0e3


# =====================================================================
#  Utilidades geométricas
# =====================================================================
def nrm(v):
    v = np.asarray(v, float)
    return v / np.linalg.norm(v)


def rad(g):
    return np.radians(g)


def dir_yaw(g):
    """Dirección horizontal: 0° = mira al público (-Y), 90° = mira al compañero (+X)."""
    return np.array([np.sin(rad(g)), -np.cos(rad(g)), 0.0])


def izq_yaw(g):
    """Izquierda del personaje que mira en la dirección dir_yaw(g)."""
    return np.array([np.cos(rad(g)), np.sin(rad(g)), 0.0])


def marco(adelante, arriba=(0.0, 0.0, 1.0)):
    """Columnas (L, F, U): F adelante, U arriba (corregido), L a la izquierda de quien mira a F."""
    F = nrm(adelante)
    U = np.asarray(arriba, float)
    U = nrm(U - (U @ F) * F)
    return np.column_stack([np.cross(U, F), F, U])


def marco_cabeza(yaw, cabeceo=0.0, ladeo=0.0):
    """Cabeza: giro (yaw), cabeceo (+ barbilla arriba) y ladeo (+ hacia su izquierda)."""
    F0, U0 = dir_yaw(yaw), np.array([0.0, 0.0, 1.0])
    L0 = np.cross(U0, F0)
    c, s = np.cos(rad(cabeceo)), np.sin(rad(cabeceo))
    F, U = F0 * c + U0 * s, U0 * c - F0 * s
    c, s = np.cos(rad(ladeo)), np.sin(rad(ladeo))
    U = U * c + L0 * s
    return marco(F, U)


def local(P, c, R):
    dx, dy, dz = P[0] - c[0], P[1] - c[1], P[2] - c[2]
    return (dx * R[0, 0] + dy * R[1, 0] + dz * R[2, 0],
            dx * R[0, 1] + dy * R[1, 1] + dz * R[2, 1],
            dx * R[0, 2] + dy * R[1, 2] + dz * R[2, 2])


def a_mundo(c, R, q):
    """Punto en coordenadas locales (L, F, U) -> mundo."""
    return np.asarray(c, float) + R @ np.asarray(q, float)


def ik(a, objetivo, l1, l2, polo):
    """Codo / rodilla de una cadena de dos huesos: devuelve (articulación, extremo alcanzado)."""
    a = np.asarray(a, float)
    t = np.asarray(objetivo, float)
    w = nrm(t - a)
    L = min(np.linalg.norm(t - a), (l1 + l2) * 0.998)
    t = a + w * L
    x = (l1 * l1 - l2 * l2 + L * L) / (2 * L)
    h = np.sqrt(max(l1 * l1 - x * x, 0.0))
    p = np.asarray(polo, float)
    p = nrm(p - (p @ w) * w)
    return a + w * x + p * h, t


def suave(t):
    t = np.clip(t, 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def smin(a, b, k):
    if np.isscalar(k) and k <= 0:
        return np.minimum(a, b)
    k = np.maximum(k, 1e-4)
    h = np.maximum(k - np.abs(a - b), 0.0) / k
    return np.minimum(a, b) - h * h * k * 0.25


# =====================================================================
#  Dónde se calcula: rejilla (por bloques) o lista de puntos
# =====================================================================
class Dom:
    def __init__(self, X, Y, Z):
        X, Y, Z = (np.asarray(a, np.float32) for a in (X, Y, Z))
        if X.ndim == 3 and X.shape[1:] == (1, 1) and Y.shape[0] == 1 and Y.shape[2] == 1 \
                and Z.shape[:2] == (1, 1):
            self.rej = True
            self.ejes = (X.ravel(), Y.ravel(), Z.ravel())
            self.forma = tuple(len(e) for e in self.ejes)
        else:
            self.rej = False
            X, Y, Z = np.broadcast_arrays(X, Y, Z)
            self.forma = X.shape
            self.pts = (X.ravel(), Y.ravel(), Z.ravel())

    def rango(self, bb):
        if bb is None:
            return (0, self.forma[0], 0, self.forma[1], 0, self.forma[2])
        r = []
        for e, lo, hi in zip(self.ejes, bb[0::2], bb[1::2]):
            r += [int(np.searchsorted(e, lo, "left")), int(np.searchsorted(e, hi, "right"))]
        if r[0] >= r[1] or r[2] >= r[3] or r[4] >= r[5]:
            return None
        return tuple(r)

    def coords(self, r):
        x, y, z = self.ejes
        return (x[r[0]:r[1], None, None], y[None, r[2]:r[3], None], z[None, None, r[4]:r[5]])


class Pieza:
    def __init__(self, f, bb):
        self.f = f
        self.bb = bb

    def __call__(self, P):
        return self.f(P)


def caja(c, ext):
    return (c[0] - ext, c[0] + ext, c[1] - ext, c[1] + ext, c[2] - ext, c[2] + ext)


def caja_pts(pts, ext):
    p = np.asarray(pts, float)
    lo, hi = p.min(axis=0) - ext, p.max(axis=0) + ext
    return (lo[0], hi[0], lo[1], hi[1], lo[2], hi[2])


def union_bb(bbs):
    bbs = [b for b in bbs if b is not None]
    return (min(b[0] for b in bbs), max(b[1] for b in bbs), min(b[2] for b in bbs),
            max(b[3] for b in bbs), min(b[4] for b in bbs), max(b[5] for b in bbs))


class Acum:
    """Volumen que se va formando: cada pieza se calcula solo dentro de su caja."""

    def __init__(self, dom, bb=None):
        self.dom = dom
        if dom.rej:
            self.r = dom.rango(bb)
            self.a = None if self.r is None else np.full(
                (self.r[1] - self.r[0], self.r[3] - self.r[2], self.r[5] - self.r[4]), FAR, np.float32)
        else:
            self.a = np.full(dom.forma, FAR, np.float32).ravel()

    def _sub(self, bb):
        if self.a is None:
            return None, None
        if not self.dom.rej:
            return slice(None), self.dom.pts
        r = self.dom.rango(bb)
        if r is None:
            return None, None
        ri = (max(r[0], self.r[0]), min(r[1], self.r[1]), max(r[2], self.r[2]),
              min(r[3], self.r[3]), max(r[4], self.r[4]), min(r[5], self.r[5]))
        if ri[0] >= ri[1] or ri[2] >= ri[3] or ri[4] >= ri[5]:
            return None, None
        loc = (slice(ri[0] - self.r[0], ri[1] - self.r[0]), slice(ri[2] - self.r[2], ri[3] - self.r[2]),
               slice(ri[4] - self.r[4], ri[5] - self.r[4]))
        return loc, self.dom.coords(ri)

    def op(self, pieza, k, modo="unir"):
        loc, P = self._sub(None if modo == "cortar" else pieza.bb)
        if loc is None:
            return self
        b = pieza(P)
        kk = k(P) if callable(k) else k
        A = self.a[loc]
        if modo == "unir":
            r = smin(A, b, kk)
        elif modo == "restar":
            r = -smin(-A, b, kk)
        else:
            r = -smin(-A, -b, kk)
        self.a[loc] = np.broadcast_to(r, A.shape)
        return self


def grupo(items):
    """Varias piezas fundidas entre sí: [(pieza, k, modo), ...] (la primera, con k cualquiera)."""
    bb = union_bb([p.bb for p, _, m in items if m == "unir"])

    def f(P):
        d = None
        for p, k, m in items:
            v = p(P)
            if d is None:
                d = v
                continue
            kk = k(P) if callable(k) else k
            if m == "unir":
                d = smin(d, v, kk)
            elif m == "restar":
                d = -smin(-d, v, kk)
            else:
                d = -smin(-d, -v, kk)
        return d
    return Pieza(f, bb)


# =====================================================================
#  Volúmenes
# =====================================================================
def elipsoide(c, r, R=None, margen=3.0):
    c = np.asarray(c, float)
    r = tuple(float(x) for x in r)
    R = np.eye(3) if R is None else R

    def f(P):
        x, y, z = local(P, c, R)
        x, y, z = x / r[0], y / r[1], z / r[2]
        k0 = np.sqrt(x * x + y * y + z * z)
        k1 = np.sqrt((x / r[0]) ** 2 + (y / r[1]) ** 2 + (z / r[2]) ** 2)
        return k0 * (k0 - 1.0) / np.maximum(k1, 1e-6)
    return Pieza(f, caja(c, max(r) + margen))


def superelipsoide(c, r, n, R=None, margen=3.0):
    c = np.asarray(c, float)
    r = tuple(float(x) for x in r)
    R = np.eye(3) if R is None else R

    def f(P):
        x, y, z = local(P, c, R)
        ax, ay, az = np.abs(x) / r[0], np.abs(y) / r[1], np.abs(z) / r[2]
        F = (ax ** n + ay ** n + az ** n) ** (1.0 / n)
        Fn = np.maximum(F, 1e-6) ** (1.0 - n)
        g = np.sqrt((Fn * ax ** (n - 1) / r[0]) ** 2 + (Fn * ay ** (n - 1) / r[1]) ** 2
                    + (Fn * az ** (n - 1) / r[2]) ** 2)
        return np.maximum((F - 1.0) / np.maximum(g, 1e-6), -min(r))
    return Pieza(f, caja(c, max(r) + margen))


def plano(punto, normal):
    """Semiespacio: negativo del lado contrario a la normal."""
    p0, n = np.asarray(punto, float), nrm(normal)

    def f(P):
        return (P[0] - p0[0]) * n[0] + (P[1] - p0[1]) * n[1] + (P[2] - p0[2]) * n[2]
    return Pieza(f, None)


def _afinar(pts, rc):
    """Añade puntos a rc mm de cada esquina para que el redondeo se quede cerca de la articulación."""
    P = [np.asarray(pts[0], float)]
    for i in range(1, len(pts) - 1):
        a, b, c = (np.asarray(pts[j], float) for j in (i - 1, i, i + 1))
        la, lc = np.linalg.norm(b - a), np.linalg.norm(c - b)
        if la > 2.2 * rc:
            P.append(b + (a - b) / la * rc)
        P.append(b)
        if lc > 2.2 * rc:
            P.append(b + (c - b) / lc * rc)
    P.append(np.asarray(pts[-1], float))
    return np.array(P)


def _chaikin(P, n=4):
    for _ in range(n):
        Q = [P[0]]
        for i in range(len(P) - 1):
            Q += [0.75 * P[i] + 0.25 * P[i + 1], 0.25 * P[i] + 0.75 * P[i + 1]]
        Q.append(P[-1])
        P = np.array(Q)
    return P


class Barrido(Pieza):
    """Volumen a lo largo de un eje curvo con una sección superelíptica que cambia:
    semiancho 'lado', 'frente' (hacia 'delante') y 'detras'.
    perfil: lista de (ancla, desplazamiento_mm, lado, frente, detras); ancla = índice del punto de
    control desde el que se mide el desplazamiento a lo largo del eje.
    relieve(t, ang): mm de más (pliegues); ang = 0 hacia +lado, 90 hacia delante.
    tapas: "plana" (borde redondeado 'borde') o "redonda" (casquete) al inicio y al final."""

    def __init__(self, ctrl, delante, perfil, n=2.0, esquina=1.5, relieve=None,
                 tapas=("plana", "plana"), borde=0.3, casquete=None, margen=3.0, lado_mas=None,
                 muestras_mm=0.08, tramo=None):
        ctrl = np.asarray(ctrl, float)
        P = _chaikin(_afinar(ctrl, esquina), 4) if len(ctrl) > 2 else ctrl
        seg = np.linalg.norm(np.diff(P, axis=0), axis=1)
        s = np.concatenate([[0.0], np.cumsum(seg)])
        m = max(int(s[-1] / muestras_mm), 8)
        st = np.linspace(0.0, s[-1], m)
        S = np.column_stack([np.interp(st, s, P[:, i]) for i in range(3)])
        W = np.gradient(S, axis=0)
        W /= np.linalg.norm(W, axis=1, keepdims=True)
        # dirección "delante" a lo largo del eje (constante o por anclas)
        s_ctrl = np.array([st[np.argmin(np.linalg.norm(S - c, axis=1))] for c in ctrl])
        if not isinstance(delante, list):
            D = np.tile(np.asarray(delante, float), (m, 1))
        else:
            D = np.column_stack([np.interp(st, [s_ctrl[i] for i, _ in delante],
                                           [v[j] for _, v in delante]) for j in range(3)])
        V = D - np.einsum("ij,ij->i", D, W)[:, None] * W
        V /= np.linalg.norm(V, axis=1, keepdims=True)
        U = np.cross(W, V)
        if lado_mas is not None and np.mean(U @ np.asarray(lado_mas, float)) < 0:
            U = -U
        # perfiles
        sp = np.array([s_ctrl[a] + d for a, d, *_ in perfil])
        orden = np.argsort(sp, kind="stable")
        sp = sp[orden]
        vals = np.array([v[2:] for v in perfil], float)[orden]
        sp = np.maximum.accumulate(sp + np.arange(len(sp)) * 1e-6)
        tab = []
        for j in range(3):
            f = PchipInterpolator(sp, vals[:, j], extrapolate=False)
            tab.append(f(np.clip(st, sp[0], sp[-1])))
        if tramo is not None:      # solo un trozo del eje: ((ancla, mm) | None, (ancla, mm) | None)
            a0 = 0.0 if tramo[0] is None else s_ctrl[tramo[0][0]] + tramo[0][1]
            a1 = st[-1] if tramo[1] is None else s_ctrl[tramo[1][0]] + tramo[1][1]
            k = (st >= a0) & (st <= a1)
            S, st, U, V, W = S[k], st[k] - st[k][0], U[k], V[k], W[k]
            tab = [v[k] for v in tab]
        self.S, self.st, self.total = S, st, st[-1]
        self.U, self.V, self.W = U, V, W
        self.tab = tab
        self.dtab = [np.gradient(v, st) for v in self.tab]
        self.n = n
        self.relieve = relieve
        self.tapas = tapas
        self.borde = borde
        self.casquete = casquete
        self.arbol = cKDTree(S)
        self.lmax = (np.linalg.norm(S[1] - S[0]))
        rmax = max(np.nanmax(v) for v in self.tab)
        super().__init__(self.f, caja_pts(S, rmax + margen))

    def f(self, P):
        X, Y, Z = np.broadcast_arrays(*P)
        forma = X.shape
        p = np.column_stack([X.ravel(), Y.ravel(), Z.ravel()]).astype(np.float64)
        if len(p) == 0:
            return np.zeros(forma, np.float32)
        _, i = self.arbol.query(p, workers=-1)
        m = len(self.S)
        mejor = None
        for j in (np.clip(i - 1, 0, m - 2), np.clip(i, 0, m - 2)):
            a = self.S[j]
            ab = self.S[j + 1] - a
            l2 = np.einsum("ij,ij->i", ab, ab)
            s = np.einsum("ij,ij->i", p - a, ab) / np.maximum(l2, 1e-12)
            lo = np.where(j == 0, -np.inf, 0.0)
            hi = np.where(j == m - 2, np.inf, 1.0)
            s = np.clip(s, lo, hi)
            c = a + s[:, None] * ab
            d2 = np.einsum("ij,ij->i", p - c, p - c)
            if mejor is None:
                mejor = [d2, j, s, c]
            else:
                mm = d2 < mejor[0]
                mejor = [np.where(mm, d2, mejor[0]), np.where(mm, j, mejor[1]),
                         np.where(mm, s, mejor[2]), np.where(mm[:, None], c, mejor[3])]
        _, j, s, c = mejor
        seg = self.st[j + 1] - self.st[j]
        sarc_ext = self.st[j] + s * seg                  # sin recortar: < 0 o > total fuera del eje
        sarc = np.clip(sarc_ext, 0.0, self.total)
        sc = np.clip(s, 0.0, 1.0)[:, None]
        U = self.U[j] * (1 - sc) + self.U[j + 1] * sc
        V = self.V[j] * (1 - sc) + self.V[j + 1] * sc
        q = p - c
        du = np.einsum("ij,ij->i", q, U)
        dv = np.einsum("ij,ij->i", q, V)
        a = np.interp(sarc, self.st, self.tab[0])
        bf = np.interp(sarc, self.st, self.tab[1])
        bd = np.interp(sarc, self.st, self.tab[2])
        da = np.interp(sarc, self.st, self.dtab[0])
        dbf = np.interp(sarc, self.st, self.dtab[1])
        dbd = np.interp(sarc, self.st, self.dtab[2])
        b = np.where(dv >= 0, bf, bd)
        db = np.where(dv >= 0, dbf, dbd)
        rho = np.sqrt(du * du + dv * dv)
        rs = np.maximum(rho, 1e-9)
        cu, cv = du / rs, dv / rs
        n = self.n
        Rdir = 1.0 / (np.abs(cu / a) ** n + np.abs(cv / b) ** n) ** (1.0 / n)
        if self.relieve is not None:
            Rdir = Rdir + self.relieve(sarc / self.total, np.degrees(np.arctan2(dv, du)))
        Rs = cu * cu * da + cv * cv * db
        d = (rho - Rdir) / np.sqrt(1.0 + Rs * Rs)
        # tapas
        fin = sarc_ext - self.total
        ini = -sarc_ext
        bordes = self.borde if isinstance(self.borde, tuple) else (self.borde, self.borde)
        for extremo, fuera, tipo in ((0, ini, self.tapas[0]), (1, fin, self.tapas[1])):
            if tipo == "plana":
                br = bordes[extremo]
                q1, q2 = d + br, fuera + br
                cerca = q2 > -2 * br - 0.5
                dd = np.minimum(np.maximum(q1, q2), 0.0) + np.hypot(np.maximum(q1, 0), np.maximum(q2, 0)) - br
                d = np.where(cerca, dd, d)
            else:  # casquete: medio elipsoide más allá del extremo
                mask = fuera > 0
                if np.any(mask):
                    ia = 0 if extremo == 0 else -1
                    ae, be_f, be_d = self.tab[0][ia], self.tab[1][ia], self.tab[2][ia]
                    be = np.where(dv >= 0, be_f, be_d)
                    cl = self.casquete if self.casquete else min(ae, be_f, be_d)
                    x, y, z = du / ae, dv / be, fuera / cl
                    k0 = np.sqrt(x * x + y * y + z * z)
                    k1 = np.sqrt((x / ae) ** 2 + (y / be) ** 2 + (z / cl) ** 2)
                    de = k0 * (k0 - 1.0) / np.maximum(k1, 1e-6)
                    d = np.where(mask, de, d)
        return d.reshape(forma).astype(np.float32)


def anillo(c, R, ra, rb, sec_r, sec_h, caida=0.0, margen=2.0):
    """Cuello de la camiseta: anillo elíptico (ra x rb) en el plano (L, F) del marco R,
    sección de sec_r (hacia fuera) x sec_h (alto); 'caida' baja la parte de delante."""
    c = np.asarray(c, float)
    rm = 0.5 * (ra + rb)

    def f(P):
        x, y, z = local(P, c, R)
        z = z + caida * np.clip(y / rb, 0.0, None) ** 2
        rho = np.sqrt((x * rm / ra) ** 2 + (y * rm / rb) ** 2)
        u, w = (rho - rm) / sec_r, z / sec_h
        k0 = np.sqrt(u * u + w * w)
        k1 = np.sqrt((u / sec_r) ** 2 + (w / sec_h) ** 2)
        return k0 * (k0 - 1.0) / np.maximum(k1, 1e-6)
    return Pieza(f, caja(c, max(ra, rb) + sec_r + caida + margen))


def pliegues(lista):
    """Relieve para un Barrido: [(t0, ang0, pendiente, largo_ang, ancho_t, alto), ...].
    Cada pliegue es un lomo suave que recorre la sección de ang0 - largo/2 a ang0 + largo/2;
    su posición a lo largo del eje es t0 + pendiente * (ang - ang0) / 90 (pendiente != 0: diagonal)."""
    def f(tt, ang):
        r = 0.0
        for t0, a0, pend, largo, ancho, alto in lista:
            da = (ang - a0 + 180.0) % 360.0 - 180.0
            ventana = np.clip(1.0 - (np.abs(da) / (0.5 * largo)) ** 2, 0.0, 1.0) ** 1.5
            tc = t0 + pend * da / 90.0
            r = r + alto * ventana * np.exp(-((tt - tc) / ancho) ** 2)
        return r
    return f


def mascara_cara(H, Rh, s):
    """Zona de la cara que el pelo no puede tapar (línea del pelo curva: alta en la frente,
    baja en las sienes)."""
    return elipsoide(a_mundo(H, Rh, np.array((0.0, 4.3, -1.3)) * s), np.array((3.45, 3.6, 4.05)) * s, Rh)


# =====================================================================
#  Partes del cuerpo
# =====================================================================
def tronco(g):
    """Tronco = cuerpo con la cintura del pantalón + camiseta, que es una capa aparte (CAMISETA mm
    más gruesa) que empieza en el bajo con el borde redondeado: el bajo sale limpio, sin dientes.
    Los hombros caen desde el cuello (trapecio) en vez de salir en horizontal."""
    B, P, Wc, C, N = g["B"], g["P"], g["W"], g["C"], g["N"]
    yp, yc = g["yaw_p"], g["yaw_c"]
    ym = 0.5 * (yp + yc)
    delante = [(0, dir_yaw(yp)), (1, dir_yaw(yp)), (2, dir_yaw(ym)), (3, dir_yaw(yc)), (4, dir_yaw(yc))]
    h = g["bajo"]                      # mm desde B hasta el bajo de la camiseta
    piel = [  # (ancla, mm, lado, frente, detrás)
        (0, 0.0, 6.1, 3.5, 4.2),
        (1, 0.0, 7.3, 4.6, 5.2),
        (0, h, 7.1, 4.4, 4.85),
        (2, 0.0, 6.75, 4.3, 4.2),
        (2, 3.5, 6.9, 4.65, 4.4),
        (3, 0.0, 7.5, 5.2, 4.8),
        (3, 3.6, 8.3, 5.0, 4.75),
        (4, -3.0, 8.6, 4.5, 4.55),
        (4, -1.9, 8.0, 3.95, 4.15),
        (4, -1.0, 6.6, 3.4, 3.65),
        (4, -0.35, 4.7, 3.05, 3.3),
        (4, 0.0, 3.5, 2.9, 3.1),
    ]
    e = CAMISETA
    camiseta = [(a, d, l + e, f + e, b + e) for a, d, l, f, b in piel]
    cuerpo = Barrido([B, P, Wc, C, N], delante, piel, n=2.15, esquina=2.0,
                     tapas=("redonda", "plana"), casquete=1.3, borde=0.6)
    tela = Barrido([B, P, Wc, C, N], delante, camiseta, n=2.15, esquina=2.0,
                   relieve=g.get("pliegues_tronco"), tapas=("plana", "plana"), borde=(0.28, 0.6),
                   tramo=((0, h), None))
    return grupo([(cuerpo, 0, "unir"), (tela, 0.06, "unir")])


# cráneo de referencia (coordenadas de la cabeza L, F, U; las mismas medidas que la cabeza aprobada
# del MVP v5): el pelo se construye ENGORDANDO este cráneo, así no hay borde de casco ni piezas pegadas
CRANEO_C = np.array((0.0, 0.0, 0.6))
CRANEO_R = np.array((3.6, 4.2, 4.0))


def cuello_y_cabeza(g):
    """Cabeza lisa y sin rasgos (como la del MVP v5): cráneo, plano de la cara, mandíbula con sus
    ángulos y barbilla. Cuello: barrido que entra por detrás de la mandíbula."""
    H, Rh = g["H"], g["Rh"]
    s = CABEZA
    base = g["N"] - g["espina"] * 2.6
    tope = a_mundo(H, Rh, (0.0, -0.6 * s, -2.3 * s))
    cuello = Barrido([base, g["N"] + g["espina"] * 1.6, tope], Rh[:, 1],
                     [(0, 0.0, 2.9, 2.75, 2.95), (1, 0.0, 2.55, 2.4, 2.6), (2, 0.0, 2.35, 2.2, 2.4)],
                     tapas=("plana", "plana"), borde=0.5)

    def e(q, r, k):
        return (elipsoide(a_mundo(H, Rh, np.asarray(q) * s), np.asarray(r) * s, Rh), k, "unir")
    craneo = [
        e(CRANEO_C, CRANEO_R, 0),                          # cráneo
        e((0, -1.6, 0.2), (3.25, 2.7, 3.2), 1.6),         # nuca del cráneo (occipital): calva con forma
        e((0, 2.55, 0.75), (2.85, 1.05, 1.0), 1.5),       # frente y arco de las cejas, ancho y suave
        e((0, 1.4, -0.8), (3.1, 3.0, 3.3), 1.5),          # plano de la cara
        e((0, 1.3, -2.7), (2.7, 2.8, 1.9), 1.4),          # mandíbula
        e((2.4, 0.2, -2.5), (1.0, 1.0, 1.0), 1.2),        # ángulos de la mandíbula
        e((-2.4, 0.2, -2.5), (1.0, 1.0, 1.0), 1.2),
        e((0, 3.4, -3.7), (1.2, 0.9, 0.9), 1.0),          # barbilla
    ]
    if g.get("garganta"):
        # garganta: rellena la cuña fina entre barbilla y camiseta (rendija de resina) con una curva suave
        craneo.append(e((0, 1.6, -5.0), (1.9, 1.7, 1.5), 1.0))
    return cuello, grupo(craneo)


def _capa_pelo(g, grosor):
    """Pelo como capa sobre el cráneo: distancia al cráneo menos un grosor que crece desde la línea
    del pelo (un escalón suave de 0,3 mm para que se lea, sin visera). grosor(u) -> mm, con u la
    dirección (L, F, U) desde el centro del cráneo."""
    H, Rh, s = g["H"], g["Rh"], CABEZA
    c, r = CRANEO_C * s, CRANEO_R * s
    p0 = np.array((0.0, 3.0, 1.7)) * s                  # línea del pelo: frente, sienes y nuca
    nl = nrm((0.0, -0.537, 0.844))

    def f(P):
        x, y, z = local(P, H, Rh)
        lx, ly, lz = (x - c[0]) / r[0], (y - c[1]) / r[1], (z - c[2]) / r[2]
        k0 = np.sqrt(lx * lx + ly * ly + lz * lz)
        k1 = np.sqrt((lx / r[0]) ** 2 + (ly / r[1]) ** 2 + (lz / r[2]) ** 2)
        d = k0 * (k0 - 1.0) / np.maximum(k1, 1e-6)
        kk = np.maximum(k0, 1e-6)
        u = (lx / kk, ly / kk, lz / kk)
        sl = (x - p0[0]) * nl[0] + (y - p0[1]) * nl[1] + (z - p0[2]) * nl[2]
        gro = 0.3 * suave((sl + 0.15) / 0.3) + (grosor(u) - 0.3) * suave(sl / 1.4)
        return d - gro
    return Pieza(f, caja(H, (max(CRANEO_R) + 4.5) * s + 3.0))


def _lse(vals, k):
    m = np.max(vals, axis=0)
    return m + k * np.log(np.sum(np.exp((vals - m) / k), axis=0))


def pelo_punta(g):
    """Pelo corto de punta, despeinado: capa fina sobre el cráneo y mechones grandes que nacen
    tumbados sobre ella (siguiendo el peinado hacia arriba y atrás) y se levantan al final en una
    púa ancha y aplanada que se afina hasta una punta roma de 1,6 mm."""
    H, Rh, s = g["H"], g["Rh"], CABEZA
    m = lambda q: a_mundo(H, Rh, np.asarray(q, float) * s)  # noqa: E731
    items = [(_capa_pelo(g, lambda u: 0.9), 0, "unir")]
    c, r = CRANEO_C, CRANEO_R
    azar = np.random.default_rng(5)
    # (dirección donde nace, dirección donde acaba, cuánto se levanta, semiancho)
    mechones = [
        ((0.0, 0.62, 0.78), (0.0, 0.12, 1.0), 2.7, 2.0),       # flequillo de punta, sube
        ((0.5, 0.55, 0.66), (0.55, 0.02, 0.85), 2.3, 1.8),
        ((-0.5, 0.55, 0.66), (-0.55, 0.02, 0.85), 2.4, 1.8),
        ((0.0, 0.35, 0.95), (0.0, -0.55, 0.85), 3.0, 2.2),     # coronilla, arriba y atrás
        ((0.45, 0.25, 0.85), (0.62, -0.5, 0.6), 2.6, 2.0),
        ((-0.45, 0.25, 0.85), (-0.62, -0.5, 0.62), 2.7, 2.0),
        ((0.0, -0.2, 0.95), (0.0, -0.95, 0.35), 2.4, 2.1),     # detrás
        ((0.4, -0.3, 0.85), (0.55, -0.85, 0.05), 2.0, 1.9),
        ((-0.4, -0.3, 0.85), (-0.55, -0.85, 0.08), 2.1, 1.9),
        ((0.0, -0.7, 0.55), (0.0, -0.95, -0.3), 1.5, 1.9),
        ((0.8, 0.45, 0.4), (0.9, -0.35, 0.25), 1.3, 1.6),       # sienes
        ((-0.8, 0.45, 0.4), (-0.9, -0.35, 0.27), 1.3, 1.6),
    ]
    for d0, d1, sube, w in mechones:
        d0, d1 = nrm(d0), nrm(np.asarray(d1, float) + azar.normal(0, 0.04, 3))
        pts, radiales = [], []
        for tt in np.linspace(0.0, 1.0, 7):
            u = nrm(d0 * (1 - tt) + d1 * tt)
            alc = 1.0 / np.sqrt(np.sum((u / r) ** 2))
            pts.append(m(c + u * (alc + 0.35 + sube * tt ** 2.2)))
            radiales.append(Rh @ u)
        prof = [(0, 0.0, w * 0.7, 0.75, 0.75), (2, 0.0, w, 0.95, 0.95), (4, 0.0, w * 0.75, 0.95, 0.95),
                (6, 0.0, 0.8, 0.78, 0.78)]
        items.append((Barrido(pts, [(i, radiales[i]) for i in range(7)], prof, n=2.0,
                              tapas=("redonda", "redonda"), casquete=0.8, margen=2.0, muestras_mm=0.06),
                      0.45, "unir"))
    return grupo(items)


def pelo_redondo(g):
    """Pelo voluminoso y redondeado: la capa sobre el cráneo engorda en ondas grandes (máximo suave
    de abultamientos), con surcos entre ellas: silueta festoneada, sin piezas pegadas."""
    ondas = [((0.0, 0.55, 0.83), 1.5), ((0.0, -0.05, 1.0), 1.8), ((0.0, -0.6, 0.8), 1.8),
             ((0.0, -0.95, 0.2), 1.5), ((0.0, -0.85, -0.4), 1.0),
             ((0.65, 0.3, 0.7), 1.45), ((-0.65, 0.3, 0.7), 1.45),
             ((0.7, -0.45, 0.55), 1.6), ((-0.7, -0.45, 0.55), 1.6),
             ((0.95, -0.05, 0.1), 1.15), ((-0.95, -0.05, 0.1), 1.15),
             ((0.6, -0.7, -0.2), 1.15), ((-0.6, -0.7, -0.2), 1.15)]
    D = np.array([nrm(d) for d, _ in ondas])
    A = np.array([a for _, a in ondas])

    def grosor(u):
        cosang = D[:, 0, None] * np.ravel(u[0])[None] + D[:, 1, None] * np.ravel(u[1])[None] \
            + D[:, 2, None] * np.ravel(u[2])[None]
        bultos = A[:, None] * np.exp(-(1.0 - cosang) / 0.085)
        return (1.25 + _lse(bultos, 0.22)).reshape(np.shape(u[0]))
    return _capa_pelo(g, grosor)


def pierna(g, lado):
    """Pernera del pantalón (barrido cadera-rodilla-tobillo) con el bajo sobre la zapatilla."""
    c, r, t = g["cadera"][lado], g["rodilla"][lado], g["tobillo"][lado]
    ini = c + np.array((0.0, 0.0, 2.6)) + (g["P"] - c) * 0.25
    fin = t + nrm(t - r) * 0.9
    delante = nrm(g["pie_dir"][lado] * 0.7 + nrm(r - 0.5 * (c + t)) * 0.3 + np.array((0, 0, 0.05)))
    perfil = [(0, 0.0, 4.45, 4.25, 4.6), (1, 0.0, 4.35, 4.15, 4.45), (1, 6.0, 4.05, 3.85, 4.0),
              (2, -4.0, 3.45, 3.35, 3.35), (2, 0.0, 3.3, 3.25, 3.15), (2, 2.5, 3.25, 3.1, 3.25),
              (2, 8.0, 3.15, 3.0, 3.15), (3, -2.0, 3.2, 3.05, 3.1), (4, 0.0, 3.4, 3.3, 3.3)]
    relieve = g.get("pliegues_pierna", {}).get(lado)
    return Barrido([ini, c, r, t, fin], delante, perfil, n=2.2, esquina=3.0, relieve=relieve,
                   tapas=("plana", "plana"), borde=0.25)


def zapatilla(g, lado):
    t = g["tobillo"][lado]
    Rf = marco(g["pie_dir"][lado])
    o = np.array((t[0], t[1], 0.0))
    m = lambda q: a_mundo(o, Rf, q)  # noqa: E731
    suela = grupo([
        (superelipsoide(m((0, -0.2, 0.45)), (2.0, 3.2, 0.75), 3.0, Rf), 0, "unir"),
        (superelipsoide(m((0, 5.1, 0.45)), (2.45, 4.4, 0.75), 3.0, Rf), 1.6, "unir"),
    ])
    pala = grupo([
        (superelipsoide(m((0, 5.4, 1.3)), (2.05, 3.75, 1.12), 2.3, Rf), 0, "unir"),
        (superelipsoide(m((0, -1.2, 2.0)), (1.8, 1.9, 1.95), 2.4, Rf), 1.6, "unir"),
        (elipsoide(m((0, 2.2, 2.4)), (1.85, 2.9, 1.5), Rf), 1.6, "unir"),
        (elipsoide(m((0, 0.3, 4.0)), (1.75, 1.95, 1.6), Rf), 1.4, "unir"),
    ])
    return grupo([(suela, 0, "unir"), (pala, 0.3, "unir")])


# ---------------------------------------------------------------- brazos y manos
def brazo(g, lado):
    """Brazo desnudo del hombro a la muñeca + manga corta (capa aparte que se abre un poco en la
    boca, con el borde redondeado)."""
    S, E, Wr = g["hombro"][lado], g["codo"][lado], g["muneca"][lado]
    ini = S + nrm(g["C"] - S) * 1.8 + np.array((0, 0, -0.3))
    fin = Wr + nrm(Wr - E) * 1.6
    frente = -g["polo_codo"][lado]          # el pliegue del codo mira al contrario que el codo
    e = CAMISETA
    manga = g.get("manga", 5.4)
    piel = [(0, 0.0, 2.75, 2.65, 2.65), (1, 0.0, 2.55, 2.4, 2.45), (1, 2.6, 2.38, 2.25, 2.3),
            (1, manga, 2.25, 2.15, 2.2), (1, manga + 3.0, 2.08, 2.02, 2.1),
            (2, -1.5, 1.9, 1.82, 1.92), (2, 0.0, 1.82, 1.7, 1.98), (2, 2.2, 2.05, 1.8, 1.8),
            (2, 6.0, 1.68, 1.45, 1.45), (3, 0.0, 1.32, 1.02, 1.05), (4, 0.0, 1.3, 1.0, 1.02)]
    tela = [(0, 0.0, 2.75 + e, 2.65 + e, 2.65 + e), (1, 0.0, 2.55 + e, 2.4 + e, 2.45 + e),
            (1, 2.6, 2.4 + e, 2.28 + e, 2.32 + e), (1, manga, 2.42 + e, 2.32 + e, 2.36 + e),
            (2, 0.0, 2.4, 2.3, 2.3), (4, 0.0, 2.2, 2.2, 2.2)]
    ejes = [ini, S, E, Wr, fin]
    cuerpo = Barrido(ejes, frente, piel, n=2.0, esquina=2.2, tapas=("plana", "plana"), borde=0.3)
    mang = Barrido(ejes, frente, tela, n=2.0, esquina=2.2, tapas=("plana", "plana"), borde=(0.3, 0.25),
                   tramo=(None, (1, manga)))
    return grupo([(cuerpo, 0, "unir"), (mang, 0.05, "unir")])


def _dedo(m, puntos, r_ancho, r_grueso, Rref, punta=0.6, k=0.0):
    pts = [m(q) for q in puntos]
    r_ancho, r_grueso, punta = r_ancho * MANO, r_grueso * MANO, punta * MANO
    prof = [(0, 0.0, r_ancho, r_grueso, r_grueso), (len(pts) - 1, 0.0, r_ancho * 0.92, r_grueso * 0.95,
                                                     r_grueso * 0.95)]
    return Barrido(pts, Rref[:, 1], prof, tapas=("plana", "redonda"), casquete=punta, margen=1.5,
                   muestras_mm=0.05)


def mano(g, lado):
    """Manos simplificadas pero legibles. Marco de la mano: a = hacia el pulgar, n = normal de la
    palma (hacia donde mira la palma), l = de la muñeca a los dedos."""
    Wr = g["muneca"][lado]
    Ul, Np, tipo, quien = g["mano_dir"][lado], g["palma"][lado], g["tipo_mano"][lado], g["quien_mano"][lado]
    Ul = nrm(Ul)
    Np = nrm(np.asarray(Np) - (np.asarray(Np) @ Ul) * Ul)
    pulgar = quien * np.cross(Np, Ul)          # quien: +1 mano izquierda, -1 derecha
    R = np.column_stack([pulgar, Np, Ul])     # (a, n, l)
    m = lambda q: a_mundo(Wr, R, np.asarray(q, float) * MANO)  # noqa: E731
    items = [(superelipsoide(m((0.0, -0.05, 2.1)), np.array((1.72, 0.86, 2.1)) * MANO, 2.6, R), 0, "unir")]   # palma
    items.append((elipsoide(m((0.75, 0.3, 1.5)), np.array((0.95, 0.75, 1.5)) * MANO, R), 0.8, "unir"))       # base del pulgar
    if tipo == "abierta":       # presenta: dedos juntos y algo curvados hacia arriba, pulgar abierto
        for a, largo in ((1.12, 3.5), (0.38, 3.8), (-0.38, 3.6), (-1.1, 3.0)):
            pts = [(a, 0.0, 3.4), (a * 1.03, 0.25, 3.4 + largo * 0.55), (a * 1.06, 0.85, 3.4 + largo)]
            items.append((_dedo(m, pts, 0.55, 0.74, R), 0.4, "unir"))
        items.append((_dedo(m, [(0.9, 0.0, 1.2), (2.0, 0.45, 2.5), (2.55, 1.35, 3.7)], 0.8, 0.8, R,
                            punta=0.7), 0.6, "unir"))
    elif tipo == "relajada":    # cuelga: dedos juntos, poco curvados; pulgar pegado delante
        for a, largo in ((1.1, 3.4), (0.37, 3.7), (-0.37, 3.5), (-1.08, 2.9)):
            pts = [(a, 0.0, 3.4), (a, 0.35, 3.4 + largo * 0.55), (a, 1.05, 3.4 + largo * 0.95)]
            items.append((_dedo(m, pts, 0.55, 0.74, R), 0.4, "unir"))
        items.append((_dedo(m, [(0.9, 0.1, 1.2), (1.55, 0.75, 2.6), (1.45, 1.2, 3.6)], 0.8, 0.8, R,
                            punta=0.7), 0.7, "unir"))
    else:                       # puño (cerrado) o señala (puño + índice estirado)
        items.append((superelipsoide(m((-0.05, 0.55, 3.75)), np.array((1.68, 1.25, 1.45)) * MANO, 2.4, R), 1.0, "unir"))
        items.append((elipsoide(m((-0.2, 1.35, 3.2)), np.array((1.45, 0.75, 1.0)) * MANO, R), 0.6, "unir"))
        if tipo == "senala":
            items.append((_dedo(m, [(1.05, -0.05, 3.3), (1.12, -0.1, 5.4), (1.18, -0.15, 7.6)],
                                0.82, 0.82, R, punta=0.8), 0.45, "unir"))
            items.append((_dedo(m, [(1.2, 0.35, 1.6), (1.55, 1.0, 3.0), (0.6, 1.55, 3.85)], 0.8, 0.8, R,
                                punta=0.7), 0.5, "unir"))
        else:
            items.append((_dedo(m, [(1.2, 0.35, 1.6), (1.6, 1.0, 3.0), (0.7, 1.6, 3.95)], 0.8, 0.8, R,
                                punta=0.7), 0.5, "unir"))
    return grupo(items)


# =====================================================================
#  Poses
# =====================================================================
def _tronco_y_brazos(g, yaw_p, yaw_c, P, inclina, sube_int, baja_ext):
    """Columna, hombros y caderas a partir de la pelvis. inclina > 0 hacia delante, < 0 atrás."""
    g["yaw_p"], g["yaw_c"] = yaw_p, yaw_c
    Fc = dir_yaw(yaw_c)
    espina = nrm(np.array((0, 0, 1.0)) * np.cos(rad(inclina)) + Fc * np.sin(rad(inclina)))
    g["espina"] = espina
    g["P"] = P
    g["B"] = P + np.array((0, 0, -1.8))
    g["W"] = P + espina * 7.2 + dir_yaw(0.5 * (yaw_p + yaw_c)) * 0.3
    g["C"] = P + espina * 15.0
    g["N"] = P + espina * 22.8
    g["bajo"] = 3.6
    Lc = izq_yaw(yaw_c)
    li = g.get("lado_int", 1)            # +1: el compañero queda a su izquierda; -1: a su derecha
    g["hombro"] = {"int": g["N"] + Lc * 7.4 * li - Fc * 0.4 + np.array((0, 0, -2.8 + sube_int)),
                   "ext": g["N"] - Lc * 7.4 * li - Fc * 0.4 + np.array((0, 0, -2.8 - baja_ext))}
    Lp = izq_yaw(yaw_p)
    return Fc, Lc, Lp


def _piernas(g, P_xy, Lp, caida_int, caida_ext, tobillos, pies, recta, polos):
    """Coloca la pelvis a la altura justa para que la pierna 'recta' quede casi estirada (5°) y
    resuelve las rodillas. caida_*: cuánto baja cada cadera respecto a la pelvis (inclinación)."""
    li = g.get("lado_int", 1)
    off = {"int": Lp * 4.0 * li + np.array((0, 0, -0.5 - caida_int)),
           "ext": -Lp * 4.0 * li + np.array((0, 0, -0.5 - caida_ext))}
    L = (MUSLO + PIERNA) * 0.9985
    c_xy = np.array((P_xy[0], P_xy[1], 0.0)) + off[recta] * np.array((1, 1, 0))
    dxy = np.linalg.norm((tobillos[recta] - c_xy)[:2])
    z_cad = tobillos[recta][2] + np.sqrt(L * L - dxy * dxy)
    P = np.array((P_xy[0], P_xy[1], z_cad - off[recta][2]))
    g["cadera"] = {l: P + off[l] for l in ("int", "ext")}
    g["tobillo"] = dict(tobillos)
    g["pie_dir"] = dict(pies)
    g["rodilla"] = {}
    for l in ("int", "ext"):
        g["rodilla"][l], fin = ik(g["cadera"][l], tobillos[l], MUSLO, PIERNA, polos[l])
        dobla = 180 - np.degrees(np.arccos(np.clip(nrm(g["cadera"][l] - g["rodilla"][l]) @ nrm(fin - g["rodilla"][l]), -1, 1)))
        g.setdefault("info", []).append(f"rodilla {l}: {dobla:.0f}° doblada, llega a {np.linalg.norm(fin - tobillos[l]):.2f} mm del tobillo")
    return P


def pose_izq():
    """Casi de perfil, mirando al compañero y dando un paso hacia él (pierna izquierda delante, algo
    doblada; el peso en la derecha, estirada atrás). Adelanta la mano DERECHA abierta a la altura de la
    cintura, palma arriba y pulgar arriba, esperando el choque. El brazo izquierdo cae relajado.
    El compañero queda delante; su lado derecho mira al público."""
    g = {"nombre": "izq", "lado_int": -1}           # 'int' = lado derecho (el de la mano que choca)
    yaw_p, yaw_c = 62.0, 72.0
    Lp = izq_yaw(yaw_p)
    tob = {"int": np.array((-5.5, -4.0, TOBILLO_Z)), "ext": np.array((5.8, 3.5, TOBILLO_Z))}
    pies = {"int": dir_yaw(55.0), "ext": dir_yaw(80.0)}
    polos = {"int": dir_yaw(55.0), "ext": dir_yaw(80.0) + np.array((0.0, 0.0, 0.1))}
    P = _piernas(g, (0.0, 0.0), Lp, -0.2, 0.3, tob, pies, "int", polos)
    Fc, Lc, _ = _tronco_y_brazos(g, yaw_p, yaw_c, P, 6.0, 0.0, 0.3)
    mu = np.array(MUNECA_ABAJO) + np.array((UNION_X - DESPLAZA_IZQ, 0, 0))
    g["polo_codo"] = {"int": nrm((-0.2, -0.8, -1.0)), "ext": nrm(-Fc + Lc * 0.6 + np.array((0.0, 0.0, 0.1)))}
    g["codo"], g["muneca"] = {}, {}
    g["codo"]["int"], g["muneca"]["int"] = ik(g["hombro"]["int"], mu, BRAZO, ANTEBRAZO, g["polo_codo"]["int"])
    S = g["hombro"]["ext"]
    g["codo"]["ext"], g["muneca"]["ext"] = ik(S, S + Lc * 4.3 - Fc * 1.6 + np.array((0.0, 0.0, -21.9)),
                                              BRAZO, ANTEBRAZO, g["polo_codo"]["ext"])
    g["mano_dir"] = {"int": (1.0, -0.05, 0.3), "ext": tuple(-Fc * 0.1 + np.array((0.0, 0.0, -1.0)))}
    g["palma"] = {"int": (0.2, 0.45, 0.85), "ext": tuple(-Lc)}
    g["tipo_mano"] = {"int": "abierta", "ext": "relajada"}
    g["quien_mano"] = {"int": -1, "ext": +1}        # derecha / izquierda
    g["H"] = g["N"] + g["espina"] * 6.6 + Fc * 0.2
    g["Rh"] = marco_cabeza(78.0, -5.0, 0.0)         # mira al compañero
    g["pelo"] = None                                # calvo
    g["desplaza"] = DESPLAZA_IZQ
    _pliegues_ropa(g, 180.0)                        # trabaja el brazo derecho
    return g


def _pliegues_ropa(g, lado_brazo):
    """Pocos pliegues amplios. Camiseta: dos diagonales que bajan desde la axila del brazo que
    trabaja (lado_brazo: ángulo de ese costado, 0 = izquierda del autor, 180 = derecha) hacia la
    cadera contraria, por delante y por detrás. Pantalón: el bajo se recoge sobre la zapatilla y la
    pierna doblada hace pliegue detrás de la rodilla."""
    s = 1.0 if lado_brazo == 0 else -1.0       # sentido de la diagonal
    a_del, a_det = (55.0, -55.0) if lado_brazo == 0 else (125.0, -125.0)
    g["pliegues_tronco"] = pliegues([
        (0.58, a_del, -0.38 * s, 120.0, 0.035, 0.32),
        (0.40, a_del, -0.34 * s, 110.0, 0.032, 0.26),
        (0.55, a_det, 0.36 * s, 110.0, 0.035, 0.26),
    ])
    rodilla_doblada = max(("int", "ext"), key=lambda l: np.linalg.norm(
        g["cadera"][l] - g["tobillo"][l]) * -1)
    g["pliegues_pierna"] = {}
    for l in ("int", "ext"):
        lista = [(0.935, 90.0, 0.0, 300.0, 0.016, 0.24),            # bajo recogido sobre la zapatilla
                 (0.875, -90.0, 0.08, 220.0, 0.016, 0.18)]
        if l == rodilla_doblada:
            lista += [(0.47, -90.0, 0.0, 130.0, 0.028, 0.3),       # detrás de la rodilla
                      (0.40, 90.0, 0.12, 110.0, 0.03, 0.2)]        # muslo, por delante
        g["pliegues_pierna"][l] = pliegues(lista)


def pose_der():
    """(Se escribe mirando a +X y se refleja: el lado 'izquierdo' del autor es su DERECHO real.)
    Echado hacia delante, la cabeza algo baja hacia las manos; da un paso hacia el compañero con la
    pierna del fondo (doblada) y la del público estirada atrás. Levanta la mano DERECHA por
    encima de la cabeza, el codo alto y afuera, la mano abierta con la palma hacia abajo, a punto
    de bajarla para chocar. El brazo izquierdo cuelga relajado."""
    g = {"nombre": "der", "lado_int": +1}           # 'int' = izquierda del autor = DERECHA real
    yaw_p, yaw_c = 55.0, 68.0
    Lp = izq_yaw(yaw_p)
    tob = {"int": np.array((2.6, 3.6, TOBILLO_Z)), "ext": np.array((-8.5, -5.0, TOBILLO_Z))}
    pies = {"int": dir_yaw(78.0), "ext": dir_yaw(45.0)}
    polos = {"int": dir_yaw(78.0) + np.array((0.0, 0.0, 0.1)), "ext": dir_yaw(45.0)}
    P = _piernas(g, (0.0, 0.0), Lp, 0.3, -0.2, tob, pies, "ext", polos)
    Fc, Lc, _ = _tronco_y_brazos(g, yaw_p, yaw_c, P, 18.0, 1.0, 0.2)
    mu = np.array((UNION_X - MUNECA_ALTA[0], MUNECA_ALTA[1], MUNECA_ALTA[2])) - np.array((DESPLAZA_DER, 0, 0))
    g["polo_codo"] = {"int": nrm((-0.4, 0.7, 0.65)), "ext": nrm(-Fc - Lc * 1.0 + np.array((0.0, 0.0, 0.1)))}
    g["codo"], g["muneca"] = {}, {}
    g["codo"]["int"], g["muneca"]["int"] = ik(g["hombro"]["int"], mu, BRAZO, ANTEBRAZO, g["polo_codo"]["int"])
    S = g["hombro"]["ext"]
    g["codo"]["ext"], g["muneca"]["ext"] = ik(S, S - Lc * 4.4 + np.array((0.8, 0.0, -21.9)),
                                              BRAZO, ANTEBRAZO, g["polo_codo"]["ext"])
    g["mano_dir"] = {"int": (1.0, 0.0, 0.08), "ext": (0.05, 0.0, -1.0)}
    g["palma"] = {"int": (0.35, -0.1, -1.0), "ext": tuple(Lc)}
    g["tipo_mano"] = {"int": "abierta", "ext": "relajada"}
    g["quien_mano"] = {"int": +1, "ext": -1}        # izquierda del autor = derecha real al reflejar
    g["H"] = g["N"] + nrm(g["espina"] + Fc * 0.3) * 6.6
    g["Rh"] = marco_cabeza(75.0, -13.0, 4.0)        # cabeza algo baja, mirando las manos (se ríe)
    g["garganta"] = True     # con la cabeza baja, la barbilla casi toca el cuello de la camiseta
    g["pelo"] = None                                # calvo
    g["desplaza"] = DESPLAZA_DER
    _pliegues_ropa(g, 0.0)                          # trabaja el brazo izquierdo del autor (su derecho)
    return g


def _desplazar(g, dx):
    v = np.array((dx, 0.0, 0.0))
    for k, x in list(g.items()):
        if k in ("espina", "Rh", "polo_codo", "pie_dir", "mano_dir", "palma"):
            continue
        if isinstance(x, np.ndarray) and x.shape == (3,):
            g[k] = x + v
        elif isinstance(x, dict) and all(isinstance(y, np.ndarray) and y.shape == (3,) for y in x.values()):
            g[k] = {kk: y + v for kk, y in x.items()}
    return g


# =====================================================================
#  Figura completa
# =====================================================================
def piezas(g):
    """Todas las piezas de una figura (se construyen una vez)."""
    pz = {"tronco": tronco(g)}
    pz["cuello"], pz["cabeza"] = cuello_y_cabeza(g)
    if g["pelo"]:
        pz["pelo"] = pelo_punta(g) if g["pelo"] == "punta" else pelo_redondo(g)
    Fc = dir_yaw(g["yaw_c"])
    Rcol = marco(Fc * 0.0 + dir_yaw(g["yaw_c"]), g["espina"])
    pz["cuello_camiseta"] = anillo(g["N"] + g["espina"] * 0.05, Rcol, 3.2, 3.0, 0.45, 0.6, caida=0.9)
    if g.get("asiento"):
        Fp, Lp = dir_yaw(g["yaw_p"]), izq_yaw(g["yaw_p"])
        Rp = marco(Fp)
        pz["asiento"] = grupo([(elipsoide(g["P"] - Fp * 2.4 + Lp * l * 2.3 + np.array((0, 0, -1.8)),
                                          (2.9, 2.4, 3.2), Rp), 0 if l > 0 else 1.0, "unir") for l in (1, -1)])
    Fp = dir_yaw(g["yaw_p"])
    pz["entrepierna"] = elipsoide(g["P"] + np.array((0.0, 0.0, -3.4)), (2.3, 3.2, 2.0), marco(Fp))
    for l in ("int", "ext"):
        pz["pierna_" + l] = pierna(g, l)
        pz["zapa_" + l] = zapatilla(g, l)
        pz["brazo_" + l] = brazo(g, l)
        # axila de la camiseta: un poco de tela que redondea el fondo de la axila (sin rendija)
        S = g["hombro"][l]
        dentro = g["N"] - S
        dentro = nrm(dentro - (dentro @ g["espina"]) * g["espina"])
        brazo_dir = nrm(g["codo"][l] - S)
        pz["axila_" + l] = elipsoide(S + dentro * 1.6 - g["espina"] * 5.6 + brazo_dir * 1.0, (1.5, 1.9, 2.3),
                                     marco(dir_yaw(g["yaw_c"]), g["espina"]))
        pz["mano_" + l] = mano(g, l)
    return pz


def ensamblar(g, pz, dom, bb):
    A = Acum(dom, bb)
    A.op(pz["tronco"], 0)
    A.op(pz["cuello_camiseta"], 0.35)
    A.op(pz["cuello"], 0.9)
    A.op(pz["cabeza"], 1.1)
    if "pelo" in pz:
        A.op(pz["pelo"], 0.3)
    z_ent = g["P"][2] - 2.2                                  # entrepierna
    Lp = izq_yaw(g["yaw_p"])

    def k_pierna(P):
        lat = np.abs((P[0] - g["P"][0]) * Lp[0] + (P[1] - g["P"][1]) * Lp[1])   # distancia al plano medio
        return 0.7 + 2.2 * np.maximum(suave((P[2] - (z_ent - 1.0)) / 3.5), suave((lat - 3.0) / 2.0))
    if "asiento" in pz:
        A.op(pz["asiento"], 1.4)
    for l in ("int", "ext"):
        A.op(pz["pierna_" + l], k_pierna)
    A.op(pz["entrepierna"], 1.2)
    for l in ("int", "ext"):
        A.op(pz["zapa_" + l], 0.25)
        S = g["hombro"][l]

        def k_brazo(P, S=S):
            dist = np.sqrt((P[0] - S[0]) ** 2 + (P[1] - S[1]) ** 2 + (P[2] - S[2]) ** 2)
            return 0.25 + 1.5 * (1.0 - suave((dist - 3.5) / 3.5))
        A.op(pz["brazo_" + l], k_brazo)
        A.op(pz["axila_" + l], 0.9)
        A.op(pz["mano_" + l], 0.65)
    A.op(plano((0, 0, 0), (0, 0, -1)), 0, "cortar")          # suelas planas en z = 0
    return A.a


def preparar(quien):
    g = pose_izq() if quien == "izq" else pose_der()
    g = _desplazar(g, g["desplaza"])
    for linea in g.get("info", []):
        print(f"   [{quien}] {linea}")
    pz = piezas(g)
    bb = union_bb([p.bb for p in pz.values()])
    bb = (bb[0], bb[1], bb[2], bb[3], -1.0, bb[5])
    return g, pz, bb


_CACHE = {}


def campo_autor(quien):
    if quien not in _CACHE:
        _CACHE[quien] = preparar(quien)
    g, pz, bb = _CACHE[quien]

    def f(X, Y, Z):
        dom = Dom(X, Y, Z)
        if dom.rej:
            return ensamblar(g, pz, dom, None)
        return ensamblar(g, pz, dom, None).reshape(dom.forma)
    return f


def campo(quien):
    """Campo en coordenadas de la base de cada figura (la derecha, reflejada)."""
    fa = campo_autor(quien)
    if quien == "izq":
        return fa

    def f(X, Y, Z):
        X = np.asarray(X)
        if X.ndim == 3 and X.shape[1:] == (1, 1):
            return fa(-X[::-1], Y, Z)[::-1]
        return fa(-X, Y, Z)
    return f


def limites(quien):
    if quien not in _CACHE:
        _CACHE[quien] = preparar(quien)
    _, _, bb = _CACHE[quien]
    x0, x1 = bb[0] + 1.0, bb[1] - 1.0
    if quien == "der":
        x0, x1 = -x1, -x0
    return ((x0, x1), (bb[2] + 1.0, bb[3] - 1.0), (-0.6, bb[5] - 1.0))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--res", type=float, default=RES_FINAL)
    ap.add_argument("--quien", default="ambas", choices=["izq", "der", "ambas"])
    ap.add_argument("--revisar", action="store_true")
    a = ap.parse_args()
    quienes = ["izq", "der"] if a.quien == "ambas" else [a.quien]
    for q in quienes:
        t0 = time.time()
        f, lim = campo(q), limites(q)
        print(f"--- figura {q}: caja {np.round(lim, 1).tolist()}")
        if a.revisar:
            esc.revisar(f, lim)
            continue
        ruta = os.path.join(AQUI, f"figura_{q}_{VERSION}.stl")
        esc.generar(f, lim, a.res, ruta, SUAVIZADO, f"Closet Awards - Duo {q} {VERSION}")
        print(f"({time.time() - t0:.0f} s)")


if __name__ == "__main__":
    main()
