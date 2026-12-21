# -*- coding: utf-8 -*-
"""
Imágenes de comprobación de cada premio separado (en Premios_Por_Partes/comprobaciones/):
  NN_<Nombre>_plano.png  vista desde arriba de la unión (huella de la figura, agujeros, tetones, centro
                         de masas) + corte vertical por los tetones con las piezas montadas.
  NN_<Nombre>_3d.png     vista 3D despiezada (figura levantada sobre su base) y montada.
  NN_<Nombre>_placa.png  la placa de la base nueva, de frente (título y fecha grabados).
Se dibuja a partir de los STL ya generados por separar_premios.py y de su informe.json.
Uso: python dibujar_comprobaciones.py [--solo mvp,correa]
"""
import argparse, json, os, sys

import numpy as np
import manifold3d as m3d
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MPoly, Circle
from scipy import ndimage

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import anclajes as A
import separar_premios as SP

RAIZ = os.path.dirname(AQUI)
DEST = os.path.join(RAIZ, "comprobaciones")
ORO = np.array([0.86, 0.68, 0.22])
NEGRO = np.array([0.13, 0.13, 0.14])
LEAN = np.radians(8.0)


# ---------------------------------------------------------------- render 3D sencillo (proyección paralela)
def _base_camara(vista, arriba=(0, 0, 1)):
    f = -np.asarray(vista, float); f /= np.linalg.norm(f)          # de la cámara hacia la escena
    r = np.cross(f, arriba); r /= np.linalg.norm(r)
    u = np.cross(r, f)
    return f, r, u


LUCES_ARRIBA = ([0.4, -0.8, 0.9], [-0.8, -0.3, 0.4], [0.3, 0.9, 0.6])
LUCES_ABAJO = ([0.4, -0.8, -0.9], [-0.8, -0.3, -0.4], [0.3, 0.9, -0.6])


def render(piezas, vista, ancho_px=1100, margen=0.06, arriba=(0, 0, 1), luces=LUCES_ARRIBA,
           paso_min=0.0, con_encuadre=False):
    """piezas: lista de (Manifold, función color(centros, normales) -> rgb). Devuelve imagen RGB
    (y, con con_encuadre, también (x0, x1, y0, y1) en mm del plano de la imagen)."""
    f, r, u = _base_camara(vista, arriba)
    # encuadre con las cajas de todas las piezas
    esquinas = []
    for m, _ in piezas:
        b = np.array(m.bounding_box()).reshape(2, 3)
        esquinas += [[b[i, 0], b[j, 1], b[k, 2]] for i in (0, 1) for j in (0, 1) for k in (0, 1)]
    E = np.array(esquinas)
    sx, sy = E @ r, E @ u
    x0, x1, y0, y1 = sx.min(), sx.max(), sy.min(), sy.max()
    w, h = x1 - x0, y1 - y0
    x0 -= margen * w; x1 += margen * w; y0 -= margen * h; y1 += margen * h
    esc = ancho_px / (x1 - x0)
    alto_px = int(np.ceil((y1 - y0) * esc))
    paso = max(0.7 / esc, paso_min)                               # triángulos más pequeños que un píxel
    Z = np.full(alto_px * ancho_px, np.inf)
    C = np.ones((alto_px * ancho_px, 3))
    luces = [np.array(l, float) / np.linalg.norm(l) for l in luces]
    pot = [0.75, 0.35, 0.25]
    for m, color in piezas:
        V, F = SP.malla(m.refine_to_length(paso))
        a, b, c = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]
        n = np.cross(b - a, c - a)
        n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
        vis = (n @ f) < 0
        a, b, c, n = a[vis], b[vis], c[vis], n[vis]
        cen = (a + b + c) / 3
        hv = luces[0] - f; hv /= np.linalg.norm(hv)

        def sombrear(P, n):
            lam = sum(p * np.clip(n @ l, 0, None) for p, l in zip(pot, luces))
            spec = np.clip(n @ hv, 0, None) ** 40
            return np.clip(color(P, n) * (0.22 + lam[:, None]) + 0.55 * spec[:, None], 0, 1)

        rgb = sombrear(cen, n)
        muestras = [(P, rgb) for P in (cen, a, b, c)]
        # refine_to_length deja algunos triángulos alargados mayores que un píxel (caras planas
        # grandes): se muestrean por dentro con una rejilla baricéntrica para no dejar huecos
        lado = np.max(np.linalg.norm(np.stack([b - a, c - b, a - c]), axis=2), axis=0) * esc
        N = np.ceil(lado / 0.6).astype(int)
        for k in np.unique(N[N >= 2]):
            sel = N == k
            ij = np.array([(i, j) for i in range(k + 1) for j in range(k + 1 - i)], float) / k
            w = np.c_[ij, 1 - ij.sum(1)]
            P = (w[None, :, 0, None] * a[sel][:, None] + w[None, :, 1, None] * b[sel][:, None]
                 + w[None, :, 2, None] * c[sel][:, None]).reshape(-1, 3)
            nn = np.repeat(n[sel], len(w), axis=0)
            muestras.append((P, sombrear(P, nn)))
        for P, rgb in muestras:
            px = ((P @ r - x0) * esc).astype(int)
            py = ((y1 - P @ u) * esc).astype(int)
            ok = (px >= 0) & (px < ancho_px) & (py >= 0) & (py < alto_px)
            idx = py[ok] * ancho_px + px[ok]
            d = (P @ f)[ok]
            col = rgb[ok]
            orden = np.lexsort((d, idx))
            idx, d, col = idx[orden], d[orden], col[orden]
            pri = np.r_[True, idx[1:] != idx[:-1]]
            idx, d, col = idx[pri], d[pri], col[pri]
            mejor = d < Z[idx]
            Z[idx[mejor]] = d[mejor]
            C[idx[mejor]] = col[mejor]
    lleno = np.isfinite(Z).reshape(alto_px, ancho_px)
    img = C.reshape(alto_px, ancho_px, 3)
    # tapar los píxeles sueltos que quedaron sin muestra dentro de las piezas
    for _ in range(3):
        vec = ndimage.uniform_filter(lleno.astype(float), 3)
        hueco = (~lleno) & (vec > 0.55)
        if not hueco.any():
            break
        suma = np.stack([ndimage.uniform_filter(img[..., k] * lleno, 3) for k in range(3)], -1)
        img[hueco] = suma[hueco] / vec[hueco][:, None]
        lleno |= hueco
    img[~lleno] = 1.0
    return (img, (x0, x1, y0, y1)) if con_encuadre else img


def color_fijo(rgb):
    return lambda cen, n: np.tile(rgb, (len(cen), 1))


def color_base(escala):
    """Base negra con la placa dorada y las letras grabadas en negro (como quedará pintada)."""
    p0 = np.array([0, -17.0, 7.0]) * escala                        # pie de la cara frontal del bloque
    nf = np.array([0, -np.cos(LEAN), np.sin(LEAN)])
    def col(cen, n):
        s = (cen - p0) @ nf
        oro = (n @ nf > 0.95) & (s > 0.25 * escala) & (s < 0.6 * escala)
        out = np.tile(NEGRO, (len(cen), 1))
        out[oro] = ORO
        return out
    return col


# ---------------------------------------------------------------- cortes 2D
def corte(m, origen, normal, eje_x):
    """Corta m con el plano (origen, normal); devuelve polígonos en coordenadas (eje_x, eje_y del plano)."""
    normal = np.asarray(normal, float) / np.linalg.norm(normal)
    ex = np.asarray(eje_x, float) / np.linalg.norm(eje_x)
    ey = np.cross(normal, ex)
    R = np.array([ex, ey, normal])                                 # mundo -> plano
    T = np.eye(4)[:3]
    T[:, :3] = R
    T[:, 3] = -R @ np.asarray(origen, float)
    mm = m.transform(T)
    return [np.asarray(p) for p in mm.slice(0.0).to_polygons()]


def pintar(ax, polys, color, borde="k", lw=0.4, z=1):
    """Polígonos con agujeros (regla par-impar) como un único path."""
    from matplotlib.path import Path
    from matplotlib.patches import PathPatch
    if not polys:
        return
    verts, codes = [], []
    for p in polys:
        verts += list(p) + [p[0]]
        codes += [Path.MOVETO] + [Path.LINETO] * (len(p) - 1) + [Path.CLOSEPOLY]
    ax.add_patch(PathPatch(Path(np.array(verts), codes), facecolor=color, edgecolor=borde, lw=lw, zorder=z))


# ---------------------------------------------------------------- láminas
def lamina_plano(r, base, fig, ruta):
    an = r["anclaje"]
    zt = r["z_corte"]
    pos = np.array(an["posiciones"])
    fig_ax = plt.figure(figsize=(15, 7.6))
    ax1 = fig_ax.add_axes([0.03, 0.08, 0.45, 0.80])
    ax2 = fig_ax.add_axes([0.53, 0.08, 0.45, 0.80])
    # ---- vista desde arriba
    pintar(ax1, [np.asarray(p) for p in base.slice(zt - 0.02).to_polygons()], "#3a3a3a", z=1)
    pintar(ax1, [np.asarray(p) for p in fig.slice(zt + SP.DZ_FIG + 0.0005).to_polygons()], (0.95, 0.80, 0.35, 0.65), "#8a6d10", 1.0, z=2)
    R = an["agujero_d"] / 2
    for i, (x, y) in enumerate(pos):
        ax1.add_patch(Circle((x, y), R + an["chaflan_boca"], fill=False, ec="#d62728", lw=1.0, ls="--", zorder=4))
        ax1.add_patch(Circle((x, y), an["d"] / 2, fc="#b8860b", ec="k", lw=0.8, zorder=5))
        ax1.text(x, y + R + an["chaflan_boca"] + 0.6, f"T{i+1}  Ø{an['d']}", ha="center", va="bottom", fontsize=9, zorder=6,
                 bbox=dict(fc="white", ec="none", alpha=0.8, pad=1))
    if len(pos) == 2:
        ax1.plot(pos[:, 0], pos[:, 1], "k:", lw=0.8, zorder=5)
    cm = r["centro_masas"]
    ax1.plot(cm[0], cm[1], marker="+", ms=16, mew=2.2, color="#1f77b4", zorder=7)
    ax1.text(cm[0] + 0.8, cm[1] - 0.8, "centro de masas", color="#1f77b4", fontsize=8, va="top", zorder=7)
    hb = r["huella"]["bbox"]
    pad = 4
    ax1.set_xlim(min(hb[0], cm[0]) - pad, max(hb[2], cm[0]) + pad)
    ax1.set_ylim(min(hb[1], cm[1]) - pad, max(hb[3], cm[1]) + pad)
    ax1.set_aspect("equal")
    ax1.grid(alpha=0.25)
    ax1.set_xlabel("x (mm)  · frente de la placa abajo (-y)")
    ax1.set_title("Desde arriba: huella de la figura (dorado), tetones y boca de los agujeros (rojo)", fontsize=10)
    # ---- corte vertical por los tetones (montado)
    if len(pos) >= 2:
        p, q = pos[0], pos[1]
        ex = np.r_[q - p, 0]
    else:
        p = pos[0]; ex = np.array([1.0, 0, 0])
    ex /= np.linalg.norm(ex)
    normal = np.cross(ex, [0, 0, 1])
    org = np.r_[p, zt]
    pintar(ax2, corte(base, org, normal, ex), "#3a3a3a", z=1)
    pintar(ax2, corte(fig, org, normal, ex), ORO, "#6b5410", z=2)
    s = [(np.r_[x, y] - p) @ ex[:2] for x, y in pos]
    L = an["L"]
    ax2.set_xlim(min(s) - 6, max(s) + 6)
    ax2.set_ylim(-(L + 3.5), 7)
    ax2.axhline(0, color="#d62728", lw=0.6, ls=":")
    ax2.set_aspect("equal")
    ax2.grid(alpha=0.25)
    ax2.set_xlabel("mm a lo largo de la línea entre tetones")
    ax2.set_ylabel("mm respecto a la cara de arriba de la base")
    ax2.set_title(f"Corte vertical por los tetones, piezas montadas (holgura {an['holgura']} mm por lado)", fontsize=10)
    # (coordenadas del plano del corte: horizontal = a lo largo de los tetones, vertical = z - zt)
    txt = (f"{r['titulo']}  ·  {an['n']} tetones Ø{an['d']} x {an['L']} mm  ·  agujeros Ø{an['agujero_d']} x {an['agujero_prof']} mm"
           + (f"  ·  separación {r['separacion']} mm" if r.get("separacion") else "")
           + f"  ·  margen bajo la figura ≥ {r['margen_boca_min']:.2f} mm"
           + ("" if r["cm_dentro_huella"] else "  ·  FIGURA EN VOLADIZO: pegar"))
    fig_ax.suptitle(txt, fontsize=11)
    fig_ax.savefig(ruta, dpi=110)
    plt.close(fig_ax)


def lamina_3d(r, base, fig, ruta, escala):
    alto_fig = fig.bounding_box()[5] - fig.bounding_box()[2] if fig is not None else 0
    sube = max(14.0, 0.35 * alto_fig)
    vista = (0.62, -1.0, 0.62)
    piezas = [(base, color_base(escala))]
    if fig is not None:
        piezas.append((fig.translate((0, 0, sube)), color_fijo(ORO)))
    img1 = render(piezas, vista, 900)
    if fig is not None:
        img2 = render([(base, color_base(escala)), (fig, color_fijo(ORO))], vista, 900)
        h = max(img1.shape[0], img2.shape[0])
        pad = lambda im: np.vstack([np.ones((h - im.shape[0], im.shape[1], 3)), im])
        img = np.hstack([pad(img1), np.ones((h, 30, 3)), pad(img2)])
    else:
        img = img1
    plt.imsave(ruta, np.clip(img, 0, 1))


def lamina_placa(r, base, ruta, escala):
    nf = np.array([0, -np.cos(LEAN), np.sin(LEAN)])
    p0 = np.array([0, -17.0, 7.0]) * escala
    ex = np.array([1.0, 0, 0])                                     # visto de frente, +x queda a la derecha
    polys = corte(base, p0 + nf * 0.1 * escala, nf, ex)
    fig_ax = plt.figure(figsize=(14, 4.6))
    ax = fig_ax.add_axes([0.02, 0.04, 0.96, 0.86])
    ax.set_facecolor("#151515")
    pintar(ax, polys, ORO, "#7a5c00", 0.3)
    w = 32 * escala
    ax.set_xlim(-w, w)
    ax.set_ylim(-0.5 * escala, 20.8 * escala)
    ax.set_aspect("equal")
    ax.set_xticks([]); ax.set_yticks([])
    ax.set_title(f"Placa de la BASE separada ({os.path.basename(r['base'])}): corte 0,1 mm por encima de la cara; "
                 f"en negro lo grabado", fontsize=10)
    fig_ax.savefig(ruta, dpi=120)
    plt.close(fig_ax)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--solo", default="")
    a = ap.parse_args()
    solo = [s.strip() for s in a.solo.split(",") if s.strip()]
    inf = json.load(open(os.path.join(DEST, "informe.json"), encoding="utf-8"))
    for num, (carpeta, nombre, titulo, escala) in enumerate(A.PREMIOS, 1):
        if (solo and carpeta not in solo) or carpeta not in inf:
            continue
        r = inf[carpeta]
        pre = os.path.join(DEST, f"{num:02d}_{nombre}")
        base = SP.cargar(os.path.join(RAIZ, r["base"]))
        fig = SP.cargar(os.path.join(RAIZ, r["figura"])) if r.get("figura") else None
        if fig is not None:
            lamina_plano(r, base, fig, pre + "_plano.png")
        lamina_3d(r, base, fig, pre + "_3d.png", escala)
        lamina_placa(r, base, pre + "_placa.png", escala)
        print("listo", carpeta)


if __name__ == "__main__":
    main()
