# -*- coding: utf-8 -*-
"""
Láminas para ver cómo queda cada pieza (en Premios_Por_Partes/imagenes/):
  NN_<Nombre>_piezas.png   BASE sola (3/4 y desde arriba, con los agujeros y el contorno de la figura),
                           FIGURA sola (3/4 y desde abajo, con los tetones) y el premio MONTADO.
  00_Todos_los_premios.png las 11 parejas base + figura, despiezadas (con --resumen).
Colores como quedará pintado: base negra, placa dorada con letras negras, figura dorada.
Uso: python dibujar_piezas.py [--solo mvp,correa] [--resumen]
"""
import argparse, json, os, sys

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.gridspec import GridSpec

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import anclajes as A
import separar_premios as SP
import dibujar_comprobaciones as DC

RAIZ = os.path.dirname(AQUI)
DEST = os.path.join(RAIZ, "imagenes")
SOMBRA = np.array([0.035, 0.035, 0.04])

V_BASE = (0.62, -1.0, 0.55)
V_FIG = (0.55, -1.0, 0.28)
V_ABAJO = (0.5, -0.9, -0.7)
V_MONT = (0.62, -1.0, 0.45)
V_ARRIBA = (0, 0, 1)


def color_base_agujeros(escala, r):
    """Base pintada y el interior de los agujeros en sombra."""
    base_col = DC.color_base(escala)
    if not r.get("anclaje"):
        return base_col
    an = r["anclaje"]
    pos = np.array(an["posiciones"])
    Rb = an["agujero_d"] / 2 + an["chaflan_boca"] + 0.02
    zt = r["z_corte"]
    def col(cen, n):
        out = base_col(cen, n)
        d = np.min(np.hypot(cen[:, None, 0] - pos[None, :, 0], cen[:, None, 1] - pos[None, :, 1]), axis=1)
        out[(d < Rb) & (cen[:, 2] < zt - 0.01)] = SOMBRA
        return out
    return col


def mostrar(ax, img, titulo):
    ax.imshow(np.clip(img, 0, 1))
    ax.set_title(titulo, fontsize=11, pad=4)
    ax.axis("off")


def lamina(num, carpeta, nombre, titulo, escala, r):
    base = SP.cargar(os.path.join(RAIZ, r["base"]))
    fig = SP.cargar(os.path.join(RAIZ, r["figura"])) if r.get("figura") else None
    cb = color_base_agujeros(escala, r)
    oro = DC.color_fijo(DC.ORO)
    pm = 0.05 * escala
    base_nom = os.path.basename(r["base"])

    hoja = plt.figure(figsize=(19, 11.5))
    hoja.patch.set_facecolor("white")
    gs = GridSpec(2, 3, figure=hoja, left=0.01, right=0.99, top=0.88, bottom=0.07, wspace=0.03, hspace=0.12)

    # ---- BASE
    img = DC.render([(base, cb)], V_BASE, 850, paso_min=pm)
    mostrar(hoja.add_subplot(gs[0, 0]), img, f"BASE  ·  {base_nom}")
    ax = hoja.add_subplot(gs[1, 0])
    img, (x0, x1, y0, y1) = DC.render([(base, cb)], V_ARRIBA, 1000, margen=0.0, arriba=(0, 1, 0),
                                       paso_min=pm, con_encuadre=True)
    ax.imshow(np.clip(img, 0, 1), extent=(x0, x1, y0, y1))
    if fig is not None:
        zf = r["z_corte"] + SP.DZ_FIG + 0.0005
        for p in fig.slice(zf).to_polygons():
            p = np.asarray(p)
            p = np.vstack([p, p[:1]])
            ax.plot(p[:, 0], p[:, 1], color=DC.ORO, lw=1.4, ls="--")
        an = r["anclaje"]
        for k, (x, y) in enumerate(an["posiciones"]):
            ax.annotate(f"agujero Ø{an['agujero_d']:.1f}", (x, y), xytext=(0, 22 + 10 * (k % 2)),
                        textcoords="offset points", ha="center", fontsize=9, color="white",
                        arrowprops=dict(arrowstyle="-", color="white", lw=0.6))
        hb = r["huella"]["bbox"]
        cx, cy = (hb[0] + hb[2]) / 2, (hb[1] + hb[3]) / 2
        semi = max(hb[2] - hb[0], (hb[3] - hb[1]) * 1.6) / 2 + 6 * escala
        ax.set_xlim(cx - semi, cx + semi)
        ax.set_ylim(cy - semi / 1.6, cy + semi / 1.6)
        ax.set_title("BASE desde arriba  ·  línea dorada = dónde apoya la figura", fontsize=11, pad=4)
    else:
        ax.set_title("BASE desde arriba (sin agujeros: este premio no tiene figura)", fontsize=11, pad=4)
    ax.axis("off")

    if fig is not None:
        # ---- FIGURA
        img = DC.render([(fig, oro)], V_FIG, 700, paso_min=pm)
        mostrar(hoja.add_subplot(gs[0, 1]), img, f"FIGURA  ·  {os.path.basename(r['figura'])}")
        img = DC.render([(fig, oro)], V_ABAJO, 700, luces=DC.LUCES_ABAJO, paso_min=pm)
        an = r["anclaje"]
        mostrar(hoja.add_subplot(gs[1, 1]), img,
                f"FIGURA desde abajo  ·  {an['n']} tetones Ø{an['d']} x {an['L']} mm")
        # ---- MONTADO
        img = DC.render([(base, cb), (fig, oro)], V_MONT, 900, paso_min=pm)
        mostrar(hoja.add_subplot(gs[:, 2]), img, "MONTADO (igual que el premio original)")
        bf = np.array(fig.bounding_box()).reshape(2, 3)
        tam_f = bf[1] - bf[0]
        pie = (f"Figura: {tam_f[0]:.1f} x {tam_f[1]:.1f} x {tam_f[2]:.1f} mm (con tetones)  ·  "
               f"Agujeros de la base: Ø{an['agujero_d']} x {an['agujero_prof']} mm  ·  "
               "Base: plana sobre la bandeja, sin soportes  ·  Figura: de pie, con soportes solo por debajo"
               + ("  ·  VOLADIZO: pegar" if not r["cm_dentro_huella"] else ""))
    else:
        ax = hoja.add_subplot(gs[:, 1:])
        ax.axis("off")
        ax.text(0.5, 0.5, "Desaparecid@ no tiene figura (a propósito).\n\nSu base es el premio completo,\n"
                "idéntica al original y sin agujeros.", ha="center", va="center", fontsize=20)
        pie = "Base: plana sobre la bandeja, sin soportes"
    bb = np.array(base.bounding_box()).reshape(2, 3)
    tam_b = bb[1] - bb[0]
    hoja.suptitle(f"Premio {num:02d}  ·  {titulo}", fontsize=20, fontweight="bold", y=0.975)
    hoja.text(0.5, 0.915, f"Base: {tam_b[0]:.1f} x {tam_b[1]:.1f} x {tam_b[2]:.1f} mm  ·  escala {escala:g}",
              ha="center", fontsize=12)
    hoja.text(0.5, 0.025, pie, ha="center", fontsize=11.5)
    ruta = os.path.join(DEST, f"{num:02d}_{nombre}_piezas.png")
    hoja.savefig(ruta, dpi=100, facecolor="white")
    plt.close(hoja)
    print("listo", ruta, flush=True)


def resumen(inf):
    tiles = []
    for num, (carpeta, nombre, titulo, escala) in enumerate(A.PREMIOS, 1):
        r = inf[carpeta]
        base = SP.cargar(os.path.join(RAIZ, r["base"]))
        piezas = [(base, color_base_agujeros(escala, r))]
        if r.get("figura"):
            fig = SP.cargar(os.path.join(RAIZ, r["figura"]))
            bz = fig.bounding_box()
            sube = max(12.0, 0.3 * (bz[5] - bz[2]))
            piezas.append((fig.translate((0, 0, sube)), DC.color_fijo(DC.ORO)))
        tiles.append((num, titulo, DC.render(piezas, (0.62, -1.0, 0.5), 520, paso_min=0.12 * escala)))
        print("resumen", carpeta, flush=True)
    hoja = plt.figure(figsize=(20, 16))
    for i, (num, titulo, img) in enumerate(tiles):
        ax = hoja.add_subplot(3, 4, i + 1)
        ax.imshow(np.clip(img, 0, 1))
        ax.set_title(f"{num:02d} · {titulo}", fontsize=13)
        ax.axis("off")
    ax = hoja.add_subplot(3, 4, 12)
    ax.axis("off")
    ax.text(0.5, 0.5, "Cada premio en dos piezas:\nbase (negra, con agujeros)\ny figura (dorada, con tetones).\n\n"
            "La figura aparece levantada\npara que se vea la unión.", ha="center", va="center", fontsize=14)
    hoja.suptitle("Closet Awards 2026 · Premios por partes", fontsize=22, fontweight="bold")
    hoja.tight_layout(rect=(0, 0, 1, 0.96))
    ruta = os.path.join(DEST, "00_Todos_los_premios.png")
    hoja.savefig(ruta, dpi=100, facecolor="white")
    plt.close(hoja)
    print("listo", ruta)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--solo", default="")
    ap.add_argument("--resumen", action="store_true")
    a = ap.parse_args()
    os.makedirs(DEST, exist_ok=True)
    inf = json.load(open(os.path.join(RAIZ, "comprobaciones", "informe.json"), encoding="utf-8"))
    if a.resumen:
        resumen(inf)
        return
    solo = [s.strip() for s in a.solo.split(",") if s.strip()]
    for num, (carpeta, nombre, titulo, escala) in enumerate(A.PREMIOS, 1):
        if solo and carpeta not in solo:
            continue
        lamina(num, carpeta, nombre, titulo, escala, inf[carpeta])


if __name__ == "__main__":
    main()
