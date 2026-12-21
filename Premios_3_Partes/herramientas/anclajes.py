# -*- coding: utf-8 -*-
"""
Anclajes (tetones de la figura + agujeros de la base) de cada premio.   Unidades: mm, YA A ESCALA FINAL
(la holgura es una propiedad de la impresora, no se escala: el MVP se imprime a 1,4 y sus medidas de
aquí son las reales de la pieza impresa).

Cada premio se ha estudiado por separado (huella de la figura sobre la base, radio inscrito, centro
de masas). Modos de colocación:
  "polo"  -> un tetón por isla de la huella (cada pie), en el punto más alejado del borde.
  "par"   -> dos tetones en la isla mayor, lo más separados posible sin salirse del margen.
  "fijo"  -> posiciones dadas a mano (x, y), comprobadas igual que las demás.

Parámetros de cada tetón:
  d    diámetro del tetón                      L    largo (lo que entra en la base)
  ch   chaflán de la boca del agujero (la raíz del tetón lleva un redondeo de 0,8*ch)
  rim  margen mínimo entre la boca del agujero y el borde de la huella (que el agujero quede tapado)
"""

# Holgura radial por lado entre tetón y agujero (agujero = d + 2*HOLGURA).
# 0,15 mm por lado: encaje firme sin forzar en resina (los agujeros salen algo más cerrados y los
# tetones algo más gordos por el sangrado de luz). Se puede comprobar antes con la probeta de encaje.
HOLGURA = 0.15
FONDO_EXTRA = 0.6       # el agujero es 0,6 mm más hondo que el tetón: sitio para pegamento y restos de soportes
CHAFLAN_PUNTA = 0.3     # chaflán de la punta del tetón (entra guiado)
SOLAPE = 0.3            # el tetón se mete 0,3 mm dentro de la figura (>= 0,2: una sola pieza)

ANCLAJES = {
    # Figura de 146 mm, se apoya en dos pies estrechos (radio inscrito 2,4 mm a escala 1,4).
    # Un tetón por pie, centrado donde el pie es más ancho; separados 31 mm -> ni gira ni vuelca.
    "mvp": dict(modo="polo", d=2.4, L=5.0, ch=0.25, rim=0.6),

    # Tallo del trébol: huella casi redonda de Ø 8,4 mm. Un solo tetón dejaría girar el trébol, así
    # que van dos tetones pequeños juntos (4 mm entre centros, 1,2 mm de pared entre agujeros).
    "suertudo": dict(modo="par", d=2.0, L=4.0, ch=0.25, rim=0.8),

    # Disco de pie: borde inferior ensanchado de 27 x 12 mm. Dos tetones a lo largo del disco.
    "gracioso": dict(modo="par", d=3.5, L=5.0, ch=0.35, rim=1.5, retraer=1.0),

    # Cama: huella casi rectangular de 48 x 21 mm. Dos tetones en el eje largo, simétricos.
    "dormilon": dict(modo="fijo", d=3.5, L=5.0, ch=0.35, rim=1.5, pos=[(-16.0, 0.0), (16.0, 0.0)]),

    # Burbuja en VOLADIZO sobre su cola (el centro de masas cae 7 mm fuera de la huella):
    # dos tetones alineados hacia el voladizo y más largos (6 mm) para aguantar el momento.
    "deja_en_visto": dict(modo="par", d=3.0, L=6.0, ch=0.3, rim=0.8),

    # Despertador sobre dos patas de Ø ~6,6 mm: un tetón por pata, 26 mm entre ellos.
    "siempre_tarde": dict(modo="polo", d=3.0, L=5.0, ch=0.3, rim=0.8),

    # Burbuja en VOLADIZO sobre su pico (centro de masas 12,6 mm fuera de la huella de 9,5 x 8,4):
    # dos tetones lo más separados que deja el pico y largos (6 mm).
    "boca_suelta": dict(modo="par", d=2.5, L=6.0, ch=0.3, rim=0.8),

    # Búho sentado: huella de 14 x 15 mm. Dos tetones lado a lado bajo el cuerpo.
    "sabio": dict(modo="par", d=3.0, L=5.0, ch=0.35, rim=1.5),

    # Cachorro: la huella incluye la correa y el asa (cintas finas donde no cabe un tetón). Los dos
    # tetones van bajo el cuerpo, en diagonal (14 mm entre ellos).
    "correa": dict(modo="par", d=3.0, L=5.0, ch=0.35, rim=1.5),

    # Armario: zócalo macizo de 29,8 x 15,8 mm. Dos tetones en el eje largo, simétricos.
    "closet": dict(modo="fijo", d=3.5, L=5.0, ch=0.35, rim=1.5, pos=[(-10.0, 0.0), (10.0, 0.0)]),

    # Desaparecid@: el premio no tiene figura (a propósito). Su base va entera, sin agujeros.
    "desaparecido": None,

    # Dúo del año: DOS premios que encajan como un puzle (base_duo de lib/base_premio.scad). Cada figura
    # se apoya en sus dos zapatillas (huella de 54 mm², radio inscrito 2,4 mm): un tetón por pie, como el
    # MVP, a unos 16 mm uno de otro. En el izquierdo, el saliente del encaje llega a z = 27, 0,01 mm por
    # encima del corte: esa caja (base_extra, x0 y0 x1 y1) se queda entera en la base; si no, saldría con
    # la figura como una lámina suelta. Los agujeros quedan a > 3 mm de la ranura del premio derecho.
    "duo_izq": dict(modo="polo", d=2.4, L=5.0, ch=0.25, rim=0.6, base_extra=[(32.0, -6.5, 47.0, 6.5)]),
    "duo_der": dict(modo="polo", d=2.4, L=5.0, ch=0.25, rim=0.6),
}

# Orden y nombres de los archivos (Premio_NN_<Nombre>_Base.stl / _Figura.stl)
PREMIOS = [
    ("mvp", "MVP", "MVP del Año", 1.4),
    ("suertudo", "Suertudo", "Más suertud@", 1.0),
    ("gracioso", "Gracioso", "Más gracios@", 1.0),
    ("dormilon", "Dormilon", "Dormid@ en llamada", 1.0),
    ("deja_en_visto", "Deja_en_visto", "Deja en visto", 1.0),
    ("desaparecido", "Desaparecido", "Desaparecid@", 1.0),
    ("siempre_tarde", "Siempre_tarde", "Siempre tarde", 1.0),
    ("boca_suelta", "Boca_suelta", "Boca suelta", 1.0),
    ("sabio", "Sabio", "Más sabi@", 1.0),
    ("correa", "Correa", "Correa del año", 1.0),
    ("closet", "Closet", "2026 EDITION (Closet)", 1.0),
    ("duo_izq", "Duo_Izquierdo", "Dúo del año (izquierdo)", 1.0),
    ("duo_der", "Duo_Derecho", "Dúo del año (derecho)", 1.0),
]
