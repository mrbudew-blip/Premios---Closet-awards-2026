"""Mide un grabado 2D exportado por OpenSCAD en SVG (texto y líneas de la placa).

Uso:
    python herramientas/medir_grabado.py grabado.svg [--placa placa.svg] [--png vista.png] [--paso 0.01]

- Rellena los contornos del SVG (regla par-impar, como OpenSCAD) en una imagen de `paso` mm por píxel.
- Ancho de los trazos grabados: el doble de la distancia al borde sobre el esqueleto de cada trazo.
  Las puntas de las letras (V, A, estrellas) siempre acaban en 0: se ignoran los extremos del esqueleto.
- Ancho del oro que queda entre dos grabados (el "puente" entre letras, dentro de la o, la e...):
  lo mismo con el negativo, dentro de la placa (si se da --placa) o cerca de los grabados.
- Con --png guarda una imagen en blanco y negro para revisar el dibujo a ojo.
"""
import argparse
import re

import numpy as np
from scipy import ndimage
from skimage.draw import polygon as dibujar_poligono
from skimage.morphology import skeletonize


def leer_svg(ruta):
    """Devuelve la lista de contornos (arrays Nx2 en mm, y hacia arriba) del SVG de OpenSCAD."""
    txt = open(ruta, encoding="utf-8").read()
    contornos = []
    for d in re.findall(r'd="([^"]+)"', txt):
        for trozo in re.split(r"[Mm]", d):
            nums = re.findall(r"-?\d+(?:\.\d+)?(?:e-?\d+)?", trozo)
            if len(nums) >= 6:
                p = np.array(nums, float).reshape(-1, 2)
                p[:, 1] *= -1                     # el SVG tiene la y hacia abajo
                contornos.append(p)
    return contornos


def rasterizar(contornos, lo, paso, forma):
    m = np.zeros(forma, bool)
    for p in contornos:
        filas = (p[:, 1] - lo[1]) / paso
        cols = (p[:, 0] - lo[0]) / paso
        rr, cc = dibujar_poligono(filas, cols, forma)
        t = np.zeros(forma, bool)
        t[rr, cc] = True
        m ^= t                                     # par-impar: los agujeros se restan
    return m


def anchos(mascara, paso, puntas=3, donde=False):
    """Anchos (mm) a lo largo del esqueleto, sin las puntas de cada trazo."""
    if not mascara.any():
        return (np.array([]), np.zeros((0, 2), int)) if donde else np.array([])
    dist = ndimage.distance_transform_edt(mascara) * paso
    esq = skeletonize(mascara)
    # quitar `puntas` píxeles desde cada extremo del esqueleto (allí el ancho tiende a 0)
    vec = ndimage.convolve(esq.astype(int), np.ones((3, 3), int), mode="constant") - 1
    extremos = esq & (vec <= 1)
    cerca = ndimage.binary_dilation(extremos, iterations=int(max(puntas, 1) / 1))
    validos = esq & ~cerca
    if donde:
        return 2 * dist[validos], np.argwhere(validos)
    return 2 * dist[validos]


def sitios(w, pos, minimo, lo, paso, nombre):
    """Agrupa los puntos más finos que `minimo` y dice dónde están (mm, x e y de la placa)."""
    malo = w < minimo
    if not malo.any():
        return
    m = np.zeros(pos.max(0) + 2, bool)
    m[tuple(pos[malo].T)] = True
    lab, n = ndimage.label(ndimage.binary_dilation(m, iterations=int(0.3 / paso)))
    trozos = []
    for k in range(1, n + 1):
        sel = lab[tuple(pos[malo].T)] == k
        if not sel.any():
            continue
        c = pos[malo][sel].mean(0)
        trozos.append((w[malo][sel].min(), sel.sum() * paso, lo[0] + c[1] * paso, lo[1] + c[0] * paso))
    trozos.sort()
    for wmin, largo, x, y in trozos[:12]:
        print(f"   {nombre}: {wmin:.2f} mm a lo largo de {largo:.2f} mm en x={x:6.2f} y={y:6.2f}")


def oro_entre(g, zona, paso, minimo, lo):
    """El oro que queda entre dos letras (o trazos) distintas, y dentro de los huecos cerrados.

    - Puentes: en la frontera entre las zonas más cercanas a dos grabados distintos, el oro mide
      lo que suman las dos distancias (2 × la distancia al grabado). Si es < minimo, las letras
      casi se tocan y el oro de en medio no aguanta o se rellena de resina.
    - Huecos cerrados (dentro de la o, la a, la e...): el círculo más grande que cabe dentro.
    """
    lab, _ = ndimage.label(g, structure=np.ones((3, 3)))
    oro = zona & ~g
    dist, idx = ndimage.distance_transform_edt(~g, return_indices=True)
    cel = lab[idx[0], idx[1]]
    fr = np.zeros_like(g)
    fr[:-1, :] |= cel[:-1, :] != cel[1:, :]
    fr[:, :-1] |= cel[:, :-1] != cel[:, 1:]
    fr &= oro
    ancho = 2 * dist * paso
    puente = fr & (ancho < minimo)
    print(f"Oro entre letras distintas: {'ningún puente' if not puente.any() else 'puentes'} "
          f"por debajo de {minimo} mm" + (f" (el más fino {ancho[puente].min():.2f} mm)" if puente.any() else ""))
    if puente.any():
        pl, n = ndimage.label(ndimage.binary_dilation(puente, iterations=int(0.2 / paso)))
        filas = []
        for k in range(1, n + 1):
            m = (pl == k) & puente
            if m.any():
                c = np.argwhere(m).mean(0)
                filas.append((ancho[m].min(), m.sum() * paso, lo[0] + c[1] * paso, lo[1] + c[0] * paso))
        for wmin, largo, x, y in sorted(filas)[:12]:
            print(f"   puente: {wmin:.2f} mm a lo largo de {largo:.2f} mm en x={x:6.2f} y={y:6.2f}")
    il, n = ndimage.label(oro)
    tam = ndimage.sum(np.ones_like(oro), il, range(1, n + 1))
    campo = 1 + int(np.argmax(tam))
    malos = []
    for k in range(1, n + 1):
        if k == campo:
            continue
        m = il == k
        if m.sum() * paso ** 2 < 0.01:        # motas de 1-2 píxeles al rasterizar: no son huecos
            continue
        w = 2 * dist[m].max() * paso
        if w < minimo + 0.1:
            c = np.argwhere(m).mean(0)
            malos.append((w, lo[0] + c[1] * paso, lo[1] + c[0] * paso))
    print(f"Huecos cerrados (dentro de las letras): {n - 1}, "
          f"{len(malos)} con menos de {minimo + 0.1:.2f} mm de ancho")
    for w, x, y in sorted(malos)[:12]:
        print(f"   hueco: {w:.2f} mm en x={x:6.2f} y={y:6.2f}")


def informe(nombre, w, minimo):
    if w.size == 0:
        print(f"{nombre}: nada que medir")
        return
    bajo = (w < minimo).mean() * 100
    print(f"{nombre}: ancho mínimo {w.min():.2f} mm · 1 % más fino {np.percentile(w, 1):.2f} · "
          f"mediana {np.median(w):.2f} · {bajo:.1f} % del recorrido por debajo de {minimo} mm")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("svg")
    ap.add_argument("--placa", help="SVG con el contorno de la placa (para medir el oro entre letras)")
    ap.add_argument("--png")
    ap.add_argument("--paso", type=float, default=0.01)
    ap.add_argument("--minimo", type=float, default=0.4)
    a = ap.parse_args()

    grab = leer_svg(a.svg)
    placa = leer_svg(a.placa) if a.placa else []
    todo = np.vstack(grab + placa)
    lo = todo.min(0) - 0.5
    hi = todo.max(0) + 0.5
    forma = tuple(np.ceil((hi - lo)[::-1] / a.paso).astype(int) + 1)
    g = rasterizar(grab, lo, a.paso, forma)
    if placa:
        zona = rasterizar(placa, lo, a.paso, forma)
    else:
        zona = ndimage.binary_dilation(g, iterations=int(0.6 / a.paso))
    oro = zona & ~g
    print(f"Grabado: {g.sum() * a.paso ** 2:.1f} mm² · caja {hi[0] - lo[0] - 1:.1f} × {hi[1] - lo[1] - 1:.1f} mm")
    w, p = anchos(g, a.paso, int(0.15 / a.paso), donde=True)
    informe("Trazos grabados", w, a.minimo)
    sitios(w, p, a.minimo, lo, a.paso, "grabado fino")
    oro_entre(g, zona, a.paso, a.minimo, lo)
    if a.png:
        from PIL import Image
        img = np.full(forma, 255, np.uint8)
        img[zona] = 200
        img[g] = 0
        Image.fromarray(img[::-1]).save(a.png)
        print("Imagen:", a.png)


if __name__ == "__main__":
    main()
