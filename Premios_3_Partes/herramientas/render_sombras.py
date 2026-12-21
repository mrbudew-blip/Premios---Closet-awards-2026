# -*- coding: utf-8 -*-
"""
Render ortográfico CON SOMBRAS (mapas de sombra de las tres luces) para las vistas en las que importa
cómo se ven las letras perforadas de la placa: sin sombras, el fondo de una letra estrecha y honda sale
tan iluminado como la cara de la placa y las letras parecen claras. Mismo estilo que
dibujar_comprobaciones.render (colores, luces), algo más lento.
"""
import numpy as np
from scipy import ndimage

import separar_premios as SP
import dibujar_comprobaciones as DC


def _muestras(m, color, paso):
    """Puntos sobre la superficie (centros, vértices y rejilla dentro de los triángulos grandes)."""
    V, F = SP.malla(m.refine_to_length(paso))
    a, b, c = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]
    n = np.cross(b - a, c - a)
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
    P, N = [(a + b + c) / 3, a, b, c], [n] * 4
    lado = np.max(np.linalg.norm(np.stack([b - a, c - b, a - c]), axis=2), axis=0) / paso
    K = np.ceil(lado / 0.85).astype(int)
    for k in np.unique(K[K >= 2]):
        sel = K == k
        ij = np.array([(i, j) for i in range(k + 1) for j in range(k + 1 - i)], float) / k
        w = np.c_[ij, 1 - ij.sum(1)]
        P.append((w[None, :, 0, None] * a[sel][:, None] + w[None, :, 1, None] * b[sel][:, None]
                  + w[None, :, 2, None] * c[sel][:, None]).reshape(-1, 3))
        N.append(np.repeat(n[sel], len(w), axis=0))
    P, N = np.concatenate(P), np.concatenate(N)
    return P, N, color(P, N)


def _zbuf(P, d, r, u, res, encuadre=None):
    sx, sy = P @ r, P @ u
    if encuadre is None:
        encuadre = (sx.min(), sx.max(), sy.min(), sy.max())
    x0, x1, y0, y1 = encuadre
    W, H = int((x1 - x0) / res) + 1, int((y1 - y0) / res) + 1
    px = ((sx - x0) / res).astype(int)
    py = ((y1 - sy) / res).astype(int)
    ok = (px >= 0) & (px < W) & (py >= 0) & (py < H)
    idx = np.full(len(P), -1)
    idx[ok] = py[ok] * W + px[ok]
    Z = np.full(W * H, np.inf)
    np.minimum.at(Z, idx[ok], d[ok])
    return Z, idx, (W, H), encuadre


def render(piezas, vista, ancho_px=900, margen=0.04, arriba=(0, 0, 1), luces=DC.LUCES_ARRIBA, paso_min=0.0,
           brillo=0.55):
    f, r, u = DC._base_camara(vista, arriba)
    E = []
    for m, _ in piezas:
        b = np.array(m.bounding_box()).reshape(2, 3)
        E += [[b[i, 0], b[j, 1], b[k, 2]] for i in (0, 1) for j in (0, 1) for k in (0, 1)]
    E = np.array(E)
    x0, x1, y0, y1 = (E @ r).min(), (E @ r).max(), (E @ u).min(), (E @ u).max()
    w, h = x1 - x0, y1 - y0
    x0 -= margen * w; x1 += margen * w; y0 -= margen * h; y1 += margen * h
    res = (x1 - x0) / ancho_px
    paso = max(0.9 * res, paso_min)
    Ps, Ns, Cs, Pall = [], [], [], []
    for m, col in piezas:
        P, N, C = _muestras(m, col, paso)
        Pall.append(P[::2])                              # para las sombras basta la mitad
        vis = (N @ f) < 0
        Ps.append(P[vis]); Ns.append(N[vis]); Cs.append(C[vis])
        del P, N, C
    Pall = np.concatenate(Pall)
    P, N, C = np.concatenate(Ps), np.concatenate(Ns), np.concatenate(Cs)
    del Ps, Ns, Cs
    pot = [0.75, 0.35, 0.25]
    lam = np.zeros(len(P))
    spec = np.zeros(len(P))
    rs = max(res, paso) * 0.9
    for k, (pw, l) in enumerate(zip(pot, luces)):
        l = np.array(l, float); l /= np.linalg.norm(l)
        fl, rl, ul = DC._base_camara(l, (0.123, 0.456, 0.789) if abs(l[2]) > 0.99 else (0, 0, 1))
        Zl, _, (W, H), enc = _zbuf(Pall, Pall @ fl, rl, ul, rs)
        Zl = ndimage.minimum_filter(Zl.reshape(H, W), 2).ravel()
        pxs = np.clip(((P @ rl - enc[0]) / rs).astype(int), 0, W - 1)
        pys = np.clip(((enc[3] - P @ ul) / rs).astype(int), 0, H - 1)
        cl = np.clip(N @ l, 0, None)
        # margen que crece en las caras rasantes a la luz (si no, salen granos y rayas: "acné")
        sesgo = rs * (2.5 + 3.0 * np.sqrt(1 - cl ** 2) / np.maximum(cl, 0.15))
        luz = (P @ fl) <= Zl[pys * W + pxs] + sesgo
        lam += pw * cl * luz
        if k == 0:
            hv = l - f; hv /= np.linalg.norm(hv)
            spec = (np.clip(N @ hv, 0, None) ** 40) * luz
    rgb = np.clip(C * (0.22 + lam[:, None]) + brillo * spec[:, None], 0, 1)
    _, idx, (W, H), _ = _zbuf(P, P @ f, r, u, res, (x0, x1, y0, y1))
    ok = idx >= 0
    orden = np.lexsort((P @ f, idx))
    orden = orden[ok[orden]]
    prim = np.r_[True, idx[orden][1:] != idx[orden][:-1]]
    sel = orden[prim]
    img = np.ones((W * H, 3))
    img[idx[sel]] = rgb[sel]
    lleno = np.zeros(W * H, bool)
    lleno[idx[sel]] = True
    img, lleno = img.reshape(H, W, 3), lleno.reshape(H, W)
    for _ in range(3):                                  # tapar píxeles sueltos sin muestra
        vec = ndimage.uniform_filter(lleno.astype(float), 3)
        hueco = (~lleno) & (vec > 0.55)
        if not hueco.any():
            break
        sm = np.stack([ndimage.uniform_filter(img[..., k] * lleno, 3) for k in range(3)], -1)
        img[hueco] = sm[hueco] / vec[hueco][:, None]
        lleno |= hueco
    img[~lleno] = 1.0
    return img
