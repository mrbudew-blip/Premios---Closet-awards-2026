# -*- coding: utf-8 -*-
"""
Planos de las placas (en Premios_3_Partes/comprobaciones/):
  NN_<Nombre>_placa_plano.png  la placa de frente, a escala: oro, letras perforadas (negro = se ve la base),
                               oro de dentro de las letras ("islas", más claro), puentes ocultos (azul,
                               solo por detrás) y tetones (círculos). Debajo, un corte por un tetón.
  placa_detalle_letras.png     (con --detalle) primer plano con sombras del logo de una placa montada:
                               de frente, en ángulo y la placa por detrás (puentes).
Uso: python dibujar_placas.py [--solo mvp] [--detalle gracioso]
"""
import argparse, json, os, sys

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Polygon as MPoly

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import anclajes as A
import separar_premios as SP
import dibujar_comprobaciones as DC
import dividir_bases as DB

RAIZ = os.path.dirname(AQUI)
DEST = os.path.join(RAIZ, "comprobaciones")
ORO, ORO_ISLA, NEGRO, AZUL = "#d4a017", "#f0cf6a", "#151515", "#2f6fd6"


def pinta(ax, g, **kw):
    for p in DB.partes(g):
        ax.add_patch(MPoly(np.asarray(p.exterior.coords), closed=True, **kw))
        for h in p.interiors:
            ax.add_patch(MPoly(np.asarray(h.coords), closed=True, fc=NEGRO, ec="none"))


def cargar_placa(num, nombre):
    return SP.cargar(os.path.join(RAIZ, "bases", "placa", f"Premio_{num:02d}_{nombre}_Placa.stl"))


def cargar_resto(num, nombre):
    return SP.cargar(os.path.join(RAIZ, "bases", "resto_base", f"Premio_{num:02d}_{nombre}_Resto_Base.stl"))


def plano(num, carpeta, nombre, titulo, escala, rp):
    s = escala
    placa_p = DB.a_placa(cargar_placa(num, nombre), s)
    resto_p = DB.a_placa(cargar_resto(num, nombre), s)
    tr = DB.trapecio(s)
    # dibujo de la placa sacado del STL guardado: corte por delante (letras) y por detrás (puentes)
    oro = DB.poligonos(placa_p.slice(0.5 * DB.PLACA_RELIEVE * s)).intersection(tr.buffer(0.01))
    atras = DB.poligonos(placa_p.slice(-DB.FONDO + 0.05)).intersection(tr.buffer(0.01))
    puentes = atras.difference(oro.buffer(1e-3))
    trozos = DB.partes(oro)
    letras = tr.difference(oro)
    hoja = plt.figure(figsize=(16, 9.6))
    ax = hoja.add_axes([0.04, 0.31, 0.93, 0.63])
    ax.add_patch(MPoly(np.asarray(DB.trapecio(s).buffer(DB.HOLGURA_CAJEADO, resolution=16).exterior.coords),
                       closed=True, fc=NEGRO, ec="none"))
    pinta(ax, trozos[0], fc=ORO, ec="none")
    for t in trozos[1:]:
        pinta(ax, t, fc=ORO_ISLA, ec="none")
    pinta(ax, puentes, fc=AZUL, ec="none", alpha=0.9)
    r = DB.TETON["d"] / 2
    for x, y in rp["tetones_placa"]:
        ax.add_patch(Circle((x, y), r, fill=False, ec="#00c8ff", lw=1.6, ls="--"))
        ax.add_patch(Circle((x, y), r + DB.HOLGURA + DB.TETON["ch"], fill=False, ec="#ff4040", lw=0.8, ls=":"))
    x0, y0, x1, y1 = tr.bounds
    ax.set_xlim(x0 - 1, x1 + 1)
    ax.set_ylim(y0 - 1, y1 + 1)
    ax.set_aspect("equal")
    ax.set_xlabel("mm (ancho de la placa)")
    ax.set_ylabel("mm (alto, por la cara inclinada)")
    ax.set_title(f"Premio {num:02d} · {titulo} · placa vista de frente (a escala)", fontsize=15, fontweight="bold")
    # corte por un tetón: perfil de la placa, el tetón y el agujero
    x, y = rp["tetones_placa"][0]
    ax2 = hoja.add_axes([0.06, 0.04, 0.36, 0.2])
    gira = np.array([[0, 1, 0, 0], [0, 0, 1, 0], [1, 0, 0, 0]], float)      # (Y, Z, X): cortar a X = x
    for m, col in ((resto_p, "#333333"), (placa_p, ORO)):
        sec = DB.poligonos(m.transform(gira).slice(x))
        if not sec.is_empty:
            for p in DB.partes(sec.intersection(DB.box(y - 6, -8, y + 6, 3))):
                ax2.add_patch(MPoly(np.asarray(p.exterior.coords), closed=True, fc=col, ec="none"))
                for h in p.interiors:
                    ax2.add_patch(MPoly(np.asarray(h.coords), closed=True, fc="white", ec="none"))
    ax2.set_xlim(y - 5, y + 5)
    ax2.set_ylim(-5.5, 2)
    ax2.set_aspect("equal")
    ax2.set_title("Corte por un tetón (de lado): placa dorada, base gris oscuro", fontsize=10)
    ax2.set_xlabel("mm")
    ley = (f"Oro: la placa  ·  Oro claro: {len(trozos) - 1} trozos de dentro de las letras (o, a, e, 8, 0, A, R...)\n"
           f"Azul: {rp['puentes']} puentes que los sujetan, SOLO por detrás (por delante no se ven)\n"
           f"Negro: letras perforadas (por ellas se ve la base negra)\n"
           f"Círculo azul claro: tetón Ø{DB.TETON['d']:g} x {DB.TETON['L']:g} mm  ·  rojo: boca de su agujero en la base\n\n"
           f"Letras perforadas de lado a lado: {rp['letras_pasantes_pct']:.1f} % (el resto lo tapan los puentes, por detrás)\n"
           f"Grosor: {rp['placa_delante_z']:.1f} mm por fuera de la cara + {DB.FONDO:g} mm dentro del cajeado\n"
           f"Holgura del cajeado {DB.HOLGURA_CAJEADO:g} mm por lado  ·  holgura medida de los tetones "
           f"{min(rp['holgura_medida']):.3f} mm")
    hoja.text(0.47, 0.14, ley, fontsize=10.5, va="center")
    ruta = os.path.join(DEST, f"{num:02d}_{nombre}_placa_plano.png")
    hoja.savefig(ruta, dpi=100, facecolor="white")
    plt.close(hoja)
    print("listo", ruta, flush=True)


def detalle(carpeta):
    import render_sombras as RS
    num, (_, nombre, titulo, s) = [(i + 1, p) for i, p in enumerate(A.PREMIOS) if p[0] == carpeta][0]
    placa, resto = cargar_placa(num, nombre), cargar_resto(num, nombre)
    zona = DB.caja(-29.5 * s, 2.0 * s, -1.6, -2.5 * s, 18.8 * s, 1.5)     # el logo, en coordenadas de la placa
    pl = DB.a_mundo(DB.a_placa(placa, s) ^ zona, s)
    rb = DB.a_mundo(DB.a_placa(resto, s) ^ zona, s)
    Q, _ = DB.marco(s)
    n, up, lado = Q[:, 2], Q[:, 1], Q[:, 0]
    oro, negro = DC.color_fijo(DC.ORO), DC.color_fijo(DC.NEGRO)
    vistas = [("Montada, de frente", [(pl, oro), (rb, negro)], n + 0.1 * up, DC.LUCES_ARRIBA),
              ("Montada, en ángulo", [(pl, oro), (rb, negro)], n + 0.55 * lado + 0.35 * up, DC.LUCES_ARRIBA),
              ("Montada, de frente y con la luz justo de frente (el caso más desfavorable):\n"
               "al fondo de algunas letras se ven los puentes ocultos (sin pintar)",
               [(pl, oro), (rb, negro)], n + 0.1 * up, (n + 0.1 * up + 0.05 * lado,), 0.0),
              ("La placa por detrás: puentes ocultos y un tetón", [(pl, oro)], -n + 0.3 * lado + 0.2 * up,
               ([0.4, 0.8, 0.9], [-0.8, 0.3, 0.4], [0.3, -0.9, 0.6]))]
    hoja = plt.figure(figsize=(18, 12.5))
    for i, (t, piezas, v, luces, *brillo) in enumerate(vistas):
        img = RS.render(piezas, v, 900, luces=luces, brillo=brillo[0] if brillo else 0.55)
        ax = hoja.add_subplot(2, 2, i + 1)
        ax.imshow(np.clip(img, 0, 1))
        ax.set_title(t, fontsize=13)
        ax.axis("off")
        print("detalle", i, flush=True)
    hoja.suptitle(f"Placa de «{titulo}»: primer plano del logo (con sombras)", fontsize=16, fontweight="bold")
    hoja.tight_layout(rect=(0, 0, 1, 0.95))
    ruta = os.path.join(DEST, "placa_detalle_letras.png")
    hoja.savefig(ruta, dpi=100, facecolor="white")
    plt.close(hoja)
    print("listo", ruta, flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--solo", default="")
    ap.add_argument("--detalle", default="")
    a = ap.parse_args()
    if a.detalle:
        detalle(a.detalle)
        return
    infp = json.load(open(os.path.join(DEST, "informe_placas.json"), encoding="utf-8"))
    solo = [x.strip() for x in a.solo.split(",") if x.strip()]
    for num, (carpeta, nombre, titulo, escala) in enumerate(A.PREMIOS, 1):
        if solo and carpeta not in solo:
            continue
        plano(num, carpeta, nombre, titulo, escala, infp[carpeta])


if __name__ == "__main__":
    main()
