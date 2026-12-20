# -*- coding: utf-8 -*-
"""
Busca qué pieza crea un agujero pasante (genus) inesperado en una figura esculpida.

Quita las piezas de una en una (cada nombre es una función del archivo de la figura,
p. ej. "zetas" o "movil"), genera la figura a baja resolución y cuenta los agujeros.
Si al quitar una pieza el genus baja, el túnel está en el contacto de esa pieza.

Uso (desde la carpeta del proyecto):
    python herramientas\\buscar_tunel.py figuras\\dormilon\\figura_v1.py zetas movil persona
"""
import contextlib
import importlib.util
import io
import os
import subprocess
import sys
import tempfile

AQUI = os.path.dirname(os.path.abspath(__file__))


def main():
    figura, piezas = sys.argv[1], sys.argv[2:]
    spec = importlib.util.spec_from_file_location("figura", figura)
    fig = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(fig)
    esc = fig.esc
    salida = os.path.join(tempfile.gettempdir(), "buscar_tunel.stl")
    for nombre in [None] + piezas:
        original = getattr(fig, nombre) if nombre else None
        if nombre:
            setattr(fig, nombre, lambda *a, **k: 1.0e3)        # la pieza "desaparece"
        with contextlib.redirect_stdout(io.StringIO()):
            esc.generar(fig.campo, fig.LIMITES, 0.25, salida, 4, "prueba")
        r = subprocess.run([sys.executable, os.path.join(AQUI, "revisar_stl.py"), salida],
                           capture_output=True, text=True).stdout.strip().splitlines()
        print(f"{'(todo)' if not nombre else 'sin ' + nombre:<20} {r[-1].strip()}")
        if nombre:
            setattr(fig, nombre, original)


if __name__ == "__main__":
    main()
