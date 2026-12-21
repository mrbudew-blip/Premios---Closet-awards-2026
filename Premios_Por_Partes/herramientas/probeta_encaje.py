# -*- coding: utf-8 -*-
"""
Probeta de encaje: para comprobar la holgura en TU impresora antes de imprimir los premios.
  Prueba_Encaje_Base.stl        bloque de 36 x 20 x 8 mm con 6 agujeros iguales a los de las bases:
                                fila de atrás Ø3,0 y fila de delante Ø2,0, cada una con holgura
                                0,10 / 0,15 / 0,20 mm por lado (marcadas con 1, 2 y 3 puntos grabados).
  Prueba_Encaje_Teton_3mm.stl   placa de 9 x 9 mm con un tetón Ø3,0 x 5 mm hacia arriba.
  Prueba_Encaje_Teton_2mm.stl   placa de 9 x 9 mm con un tetón Ø2,0 x 4 mm hacia arriba.
Todo se imprime plano sobre la bandeja, sin soportes. Los tetones y agujeros tienen exactamente
el mismo perfil que los de los premios (misma función).
Uso: python probeta_encaje.py
"""
import os, sys
import numpy as np
import manifold3d as m3d

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import separar_premios as SP

DEST = os.path.join(os.path.dirname(AQUI), "prueba_encaje")
HOLGURAS = [0.10, 0.15, 0.20]


def caja_redondeada(w, d, h, r=1.0):
    cs = m3d.CrossSection.square((w - 2 * r, d - 2 * r), center=True).offset(r, m3d.JoinType.Round, 2, 48)
    return m3d.Manifold.extrude(cs, h)


def main():
    os.makedirs(DEST, exist_ok=True)
    W, D, H = 36.0, 20.0, 8.0
    bloque = caja_redondeada(W, D, H)
    filas = [(3.0, 5.0, 0.35, 4.5), (2.0, 4.0, 0.25, -4.5)]     # (d, L, chaflán, y)
    quitar = []
    for d, L, ch, y in filas:
        cfg = dict(d=d, L=L, ch=ch)
        for i, c in enumerate(HOLGURAS):
            x = (i - 1) * 11.0
            quitar.append(SP.agujero(cfg, c).translate((x, y, H)))
            # 1, 2 o 3 puntos grabados (Ø0,9 x 0,6 mm) a la derecha de cada agujero
            for k in range(i + 1):
                quitar.append(m3d.Manifold.cylinder(1.0, 0.45, 0.45, 32).translate((x + 3.6, y - 1.6 + 1.6 * k, H - 0.6)))
    base = bloque - SP.union(quitar)
    SP.guardar_stl(base, os.path.join(DEST, "Prueba_Encaje_Base.stl"), "Closet Awards - probeta de encaje - BASE")
    for d, L, ch, _ in filas:
        placa = caja_redondeada(9.0, 9.0, 2.5)
        # el tetón mira hacia arriba: se le da la vuelta al perfil del premio (allí mira hacia abajo)
        pin = SP.teton(dict(d=d, L=L, ch=ch)).mirror((0, 0, 1)).translate((0, 0, 2.5))
        pieza = placa + pin
        nombre = f"Prueba_Encaje_Teton_{int(d)}mm.stl"
        SP.guardar_stl(pieza, os.path.join(DEST, nombre), f"Closet Awards - probeta de encaje - TETON {d} mm")
        print(nombre, "piezas", len(pieza.decompose()), "bbox", np.round(pieza.bounding_box(), 2))
    print("Prueba_Encaje_Base.stl piezas", len(base.decompose()), "genus", base.genus(), "bbox", np.round(base.bounding_box(), 2))


if __name__ == "__main__":
    main()
