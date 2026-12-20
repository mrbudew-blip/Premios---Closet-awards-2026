# -*- coding: utf-8 -*-
"""
Revisa un STL (binario o de texto) antes de imprimir:
  medidas, piezas sueltas (debe ser 1), aristas defectuosas (debe ser 0) y agujeros pasantes (genus).
Uso:  python herramientas/revisar_stl.py archivo.stl
"""
import sys

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components


def leer_stl(ruta):
    with open(ruta, "rb") as fh:
        datos = fh.read()
    n = int(np.frombuffer(datos[80:84], np.uint32)[0]) if len(datos) >= 84 else 0
    if len(datos) == 84 + 50 * n and n > 0:                       # binario
        reg = np.frombuffer(datos[84:], dtype=[("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")])
        return reg["v"].reshape(-1, 3).astype(np.float64)
    vals = [ln.split()[1:4] for ln in datos.decode("ascii", "ignore").splitlines()
            if ln.lstrip().startswith("vertex")]                    # texto
    return np.array(vals, dtype=np.float64)


def main(ruta):
    v = leer_stl(ruta)
    mn, mx = v.min(axis=0), v.max(axis=0)
    print(f"Medidas: {mx[0] - mn[0]:.1f} x {mx[1] - mn[1]:.1f} x {mx[2] - mn[2]:.1f} mm (ancho x fondo x alto) "
          f"| x[{mn[0]:.1f},{mx[0]:.1f}] y[{mn[1]:.1f},{mx[1]:.1f}] z[{mn[2]:.1f},{mx[2]:.1f}]")
    u, inv = np.unique(np.round(v, 5), axis=0, return_inverse=True)
    f = inv.reshape(-1, 3)
    e = np.sort(np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), axis=1)
    ue, cnt = np.unique(e, axis=0, return_counts=True)
    g = coo_matrix((np.ones(len(ue)), (ue[:, 0], ue[:, 1])), shape=(len(u), len(u)))
    piezas = connected_components(g, directed=False)[0]
    chi = len(u) - len(ue) + len(f)
    print(f"Piezas sueltas: {piezas}  (debe ser 1)")
    print(f"Aristas defectuosas: {int((cnt != 2).sum())}  (debe ser 0)")
    print(f"Triángulos: {len(f):,}   Agujeros pasantes (genus): {(2 * piezas - chi) // 2}")


if __name__ == "__main__":
    main(sys.argv[1])
