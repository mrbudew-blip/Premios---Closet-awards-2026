# -*- coding: utf-8 -*-
"""
Láminas para ver cómo queda cada premio en TRES piezas (en Premios_3_Partes/imagenes/):
  NN_<Nombre>_piezas.png   RESTO DE LA BASE (negro, con el cajeado y los agujeros), PLACA (de frente, con
                           las letras perforadas, y por detrás, con los tetones y los puentes ocultos),
                           FIGURA (y desde abajo, con sus tetones), DESPIECE y premio MONTADO.
  00_Todos_los_premios.png los 11 premios despiezados (con --resumen).
Colores como quedará pintado: base negra, placa y figura doradas. Las vistas de la placa, el despiece y el
montado llevan sombras (render_sombras.py): así se ve de verdad lo oscuras que quedan las letras.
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
import dividir_bases as DB
import render_sombras as RS

RAIZ = os.path.dirname(AQUI)
DEST = os.path.join(RAIZ, "imagenes")
SOMBRA = np.array([0.035, 0.035, 0.04])

V_BASE = (0.62, -1.0, 0.55)
V_FIG = (0.55, -1.0, 0.28)
V_ABAJO = (0.5, -0.9, -0.7)
V_MONT = (0.62, -1.0, 0.45)
V_DESPIECE = (1.25, -1.0, 0.6)
V_PLACA = (0.3, -1.0, 0.35)
V_PLACA_DETRAS = (-0.35, 1.0, 0.25)
LUCES_DETRAS = ([0.4, 0.8, 0.9], [-0.8, 0.3, 0.4], [0.3, -0.9, 0.6])


def rutas(num, nombre):
    return (os.path.join(RAIZ, "bases", "resto_base", f"Premio_{num:02d}_{nombre}_Resto_Base.stl"),
            os.path.join(RAIZ, "bases", "placa", f"Premio_{num:02d}_{nombre}_Placa.stl"),
            os.path.join(RAIZ, "figuras", f"Premio_{num:02d}_{nombre}_Figura.stl"))


def normal_placa():
    Q, _ = DB.marco(1.0)
    return Q[:, 2]                     # hacia fuera de la cara frontal (mundo)


def color_resto(escala, r, rp):
    """Base negra; el interior de los agujeros (de la figura y de la placa), en sombra."""
    agujeros = []
    if r.get("anclaje"):
        an = r["anclaje"]
        Rb = an["agujero_d"] / 2 + an["chaflan_boca"] + 0.02
        agujeros = [(x, y, Rb) for x, y in an["posiciones"]]
    zt = r.get("z_corte", r["base_bbox"][5])   # Desaparecid@ no tiene figura ni corte
    Q, T = DB.marco(escala)
    Rp = DB.TETON["d"] / 2 + DB.HOLGURA + DB.TETON["ch"] + 0.02
    tet = np.array(rp["tetones_placa"])

    def col(cen, n):
        out = np.tile(DC.NEGRO, (len(cen), 1))
        for x, y, R in agujeros:
            out[(np.hypot(cen[:, 0] - x, cen[:, 1] - y) < R) & (cen[:, 2] < zt - 0.01)] = SOMBRA
        P = (cen - T) @ Q                       # coordenadas de la placa
        for x, y in tet:
            out[(np.hypot(P[:, 0] - x, P[:, 1] - y) < Rp) & (P[:, 2] < -DB.FONDO - 0.01)] = SOMBRA
        return out
    return col


def mostrar(ax, img, titulo):
    ax.imshow(np.clip(img, 0, 1))
    ax.set_title(titulo, fontsize=11, pad=4)
    ax.axis("off")


def texto(ax, t):
    ax.axis("off")
    ax.text(0.5, 0.5, t, ha="center", va="center", fontsize=15)


def lamina(num, carpeta, nombre, titulo, escala, r, rp):
    rr, rpl, rf = rutas(num, nombre)
    resto, placa = SP.cargar(rr), SP.cargar(rpl)
    fig = SP.cargar(rf) if r.get("figura") else None
    cr = color_resto(escala, r, rp)
    oro = DC.color_fijo(DC.ORO)
    pm = 0.05 * escala
    n = normal_placa()

    hoja = plt.figure(figsize=(22, 11.5))
    hoja.patch.set_facecolor("white")
    gs = GridSpec(2, 4, figure=hoja, left=0.01, right=0.99, top=0.87, bottom=0.08, wspace=0.03, hspace=0.14)

    # ---- RESTO DE LA BASE
    img = DC.render([(resto, cr)], V_BASE, 800, paso_min=pm)
    mostrar(hoja.add_subplot(gs[0, 0]), img, f"RESTO DE LA BASE  ·  {os.path.basename(rr)}")
    # ---- PLACA de frente y por detrás
    img = RS.render([(placa, oro)], V_PLACA, 760)
    mostrar(hoja.add_subplot(gs[0, 1]), img, f"PLACA  ·  {os.path.basename(rpl)}\nletras y adornos perforados")
    img = RS.render([(placa, oro)], V_PLACA_DETRAS, 760, luces=LUCES_DETRAS)
    mostrar(hoja.add_subplot(gs[1, 1]), img,
            f"PLACA por detrás  ·  2 tetones Ø{DB.TETON['d']:g} x {DB.TETON['L']:g} mm\n"
            f"y {rp['puentes']} puentes ocultos que sujetan el oro de dentro de las letras")
    # ---- DESPIECE
    piezas = [(resto, cr), (placa.translate(tuple(26 * escala * n + np.array([0, 0, 4 * escala]))), oro)]
    img = RS.render(piezas, V_DESPIECE, 760)
    mostrar(hoja.add_subplot(gs[1, 0]), img, "DESPIECE DE LA BASE: los tetones de la placa\nentran en los agujeros del cajeado")
    if fig is not None:
        # ---- FIGURA
        img = DC.render([(fig, oro)], V_FIG, 640, paso_min=pm)
        en_pp = os.path.exists(os.path.join(os.path.dirname(RAIZ), "Premios_Por_Partes", "figuras", os.path.basename(rf)))
        mostrar(hoja.add_subplot(gs[0, 2]), img, f"FIGURA  ·  {os.path.basename(rf)}\n"
                + ("(la misma de Premios_Por_Partes)" if en_pp else "(con sus tetones debajo de los pies)"))
        img = DC.render([(fig, oro)], V_ABAJO, 640, luces=DC.LUCES_ABAJO, paso_min=pm)
        an = r["anclaje"]
        mostrar(hoja.add_subplot(gs[1, 2]), img, f"FIGURA desde abajo  ·  {an['n']} tetones Ø{an['d']} x {an['L']} mm")
    else:
        texto(hoja.add_subplot(gs[:, 2]), "Desaparecid@\nno tiene figura\n(a propósito)")
    # ---- MONTADO
    img = RS.render([(resto, cr), (placa, oro)] + ([(fig, oro)] if fig is not None else []), V_MONT, 820, paso_min=pm)
    mostrar(hoja.add_subplot(gs[:, 3]), img, "MONTADO (igual que el premio original)")

    bb = np.array(resto.bounding_box()).reshape(2, 3)
    tb = bb[1] - bb[0]
    tr = DB.trapecio(escala)
    x0, y0, x1, y1 = tr.bounds
    grosor = rp["placa_delante_z"] - rp["placa_atras_z"]
    cuantas = "tres piezas" if fig is not None else "dos piezas (no tiene figura)"
    hoja.suptitle(f"Premio {num:02d}  ·  {titulo}  ·  {cuantas}", fontsize=20, fontweight="bold", y=0.975)
    hoja.text(0.5, 0.915, f"Base: {tb[0]:.1f} x {tb[1]:.1f} x {tb[2]:.1f} mm  ·  Placa: {x1 - x0:.1f} x {y1 - y0:.1f} mm, "
              f"{grosor:.1f} mm de grueso ({rp['placa_delante_z']:.1f} por fuera + {DB.FONDO:g} dentro del cajeado)  ·  escala {escala:g}",
              ha="center", fontsize=12)
    pie = (f"Agujeros de la placa en la base: Ø{DB.TETON['d'] + 2 * DB.HOLGURA:.1f} x {DB.TETON['L'] + A.FONDO_EXTRA:.1f} mm  ·  "
           f"Cajeado: {DB.FONDO:g} mm de hondo, {DB.HOLGURA_CAJEADO:g} mm de holgura por lado")
    if fig is not None:
        an = r["anclaje"]
        en_pp = os.path.exists(os.path.join(os.path.dirname(RAIZ), "Premios_Por_Partes", "figuras", os.path.basename(rf)))
        pie += f"  ·  Agujeros de la figura: Ø{an['agujero_d']} x {an['agujero_prof']} mm" + (" (sin cambios)" if en_pp else "")
        if not r["cm_dentro_huella"]:
            pie += "  ·  FIGURA EN VOLADIZO: pegar"
    hoja.text(0.5, 0.03, pie, ha="center", fontsize=11.5)
    ruta = os.path.join(DEST, f"{num:02d}_{nombre}_piezas.png")
    hoja.savefig(ruta, dpi=100, facecolor="white")
    plt.close(hoja)
    print("listo", ruta, flush=True)


def resumen(inf, infp):
    tiles = []
    n = normal_placa()
    for num, (carpeta, nombre, titulo, escala) in enumerate(A.PREMIOS, 1):
        r = inf[carpeta]
        rr, rpl, rf = rutas(num, nombre)
        piezas = [(SP.cargar(rr), color_resto(escala, r, infp[carpeta])),
                  (SP.cargar(rpl).translate(tuple(12 * escala * n)), DC.color_fijo(DC.ORO))]
        if r.get("figura"):
            fig = SP.cargar(rf)
            bz = fig.bounding_box()
            piezas.append((fig.translate((0, 0, max(12.0, 0.3 * (bz[5] - bz[2])))), DC.color_fijo(DC.ORO)))
        tiles.append((num, titulo, RS.render(piezas, (0.9, -1.0, 0.5), 560, paso_min=0.1 * escala)))
        print("resumen", carpeta, flush=True)
    filas = -(-(len(tiles) + 1) // 4)            # 4 por fila y un hueco más para la explicación
    hoja = plt.figure(figsize=(20, 16 * filas / 3))
    for i, (num, titulo, img) in enumerate(tiles):
        ax = hoja.add_subplot(filas, 4, i + 1)
        ax.imshow(np.clip(img, 0, 1))
        ax.set_title(f"{num:02d} · {titulo}", fontsize=13)
        ax.axis("off")
    ax = hoja.add_subplot(filas, 4, filas * 4)
    ax.axis("off")
    ax.text(0.5, 0.5, "Cada premio en tres piezas:\n\n1. Figura dorada (con tetones)\n2. Placa dorada con las letras\n"
            "    perforadas (con 2 tetones detrás)\n3. Base negra (con agujeros\n    y el cajeado de la placa)\n\n"
            "La figura y la placa aparecen\nseparadas para que se vea la unión.\n\n(Desaparecid@: solo placa y base,\nno tiene figura)\n\n"
            "(Dúo del año: dos premios, izquierdo\ny derecho, que encajan por la base)",
            ha="center", va="center", fontsize=14)
    hoja.suptitle("Closet Awards 2026 · Premios en 3 partes", fontsize=22, fontweight="bold")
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
    infp = json.load(open(os.path.join(RAIZ, "comprobaciones", "informe_placas.json"), encoding="utf-8"))
    if a.resumen:
        resumen(inf, infp)
        return
    solo = [s.strip() for s in a.solo.split(",") if s.strip()]
    for num, (carpeta, nombre, titulo, escala) in enumerate(A.PREMIOS, 1):
        if solo and carpeta not in solo:
            continue
        lamina(num, carpeta, nombre, titulo, escala, inf[carpeta], infp[carpeta])


if __name__ == "__main__":
    main()
