# -*- coding: utf-8 -*-
"""
Fotos del premio en oro metálico con Blender (Cycles). Se lanza desde render_oro.ps1:
  blender -b --factory-startup -P render_oro.py -- --dir CARPETA --salida DIR --nombre N
CARPETA contiene todo.stl (premio completo), negro.stl, placa.stl y texto.stl (piezas de la base).
La figura se saca de todo.stl (todo lo que queda por encima de la base) y se pinta de oro pulido.
"""
import argparse
import math
import os
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--dir", required=True)
ap.add_argument("--salida", required=True)
ap.add_argument("--nombre", required=True)
ap.add_argument("--vistas", default="frontal,lateral,tres_cuartos,superior")
ap.add_argument("--muestras", type=int, default=96)
ap.add_argument("--px", type=int, default=1200)
ap.add_argument("--facetas", action="store_true",
                help="figura de caras planas y aristas vivas (muebles, objetos hechos en OpenSCAD)")
ap.add_argument("--gris", action="store_true",
                help="figura y placa en arcilla gris mate (para juzgar la forma sin el brillo del oro)")
a = ap.parse_args(argv)

bpy.ops.wm.read_factory_settings(use_empty=True)
escena = bpy.context.scene


# ---------------------------------------------------------------- materiales
def material(nombre, color, metal, rugosidad, coat=0.0, brillo=None):
    m = bpy.data.materials.new(nombre)
    try:
        m.use_nodes = True
    except Exception:
        pass
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (*color, 1.0)
    b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rugosidad
    if brillo is not None:
        b.inputs["Specular IOR Level"].default_value = brillo
    if coat:
        b.inputs["Coat Weight"].default_value = coat
        b.inputs["Coat Roughness"].default_value = 0.05
    return m


ORO_PULIDO = material("oro_pulido", (1.0, 0.70, 0.30), 1.0, 0.17)
ORO_PLACA = material("oro_placa", (1.0, 0.68, 0.26), 1.0, 0.40)
NEGRO = material("negro_lacado", (0.005, 0.005, 0.006), 0.0, 0.25, brillo=0.12)
LETRAS = material("letras", (0.01, 0.01, 0.01), 0.0, 0.7)
FONDO = material("fondo", (0.007, 0.007, 0.008), 0.0, 1.0, brillo=0.0)   # escenario oscuro y mate
if a.gris:   # arcilla gris mate: se ve la forma, no los reflejos
    ORO_PULIDO = material("arcilla", (0.05, 0.05, 0.05), 0.0, 0.5, brillo=0.35)
    ORO_PLACA = material("arcilla_placa", (0.04, 0.04, 0.04), 0.0, 0.6, brillo=0.3)


# ---------------------------------------------------------------- importar piezas (mm -> m)
def importar(nombre, mat):
    ruta = os.path.join(a.dir, nombre + ".stl")
    if not os.path.exists(ruta) or os.path.getsize(ruta) < 200:
        return None
    bpy.ops.wm.stl_import(filepath=ruta, global_scale=0.001)
    ob = bpy.context.selected_objects[0]
    ob.name = nombre
    ob.data.transform(ob.matrix_world)          # escala aplicada: todo en coordenadas del mundo
    ob.matrix_world = Matrix.Identity(4)
    ob.data.materials.append(mat)
    return ob


negro = importar("negro", NEGRO)
placa = importar("placa", ORO_PLACA)
texto = importar("texto", LETRAS)
figura = importar("todo", ORO_PULIDO)
tope = max((negro.matrix_world @ v.co).z for v in negro.data.vertices)

bm = bmesh.new()
bm.from_mesh(figura.data)
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-8)
bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().z <= tope + 1e-5], context="FACES")
bm.to_mesh(figura.data)
bm.free()
if not figura.data.vertices:          # premio sin figura (p. ej. Desaparecido): solo la base
    bpy.data.objects.remove(figura)
    figura = None
for poly in (figura.data.polygons if figura else []):
    poly.use_smooth = True
if figura and a.facetas:
    # Figuras de caras planas (OpenSCAD): sus caras grandes están hechas de triángulos largos que
    # llegan hasta los cantos redondeados; con el sombreado suave normal salen rayas en diagonal.
    # Se parten las aristas de más de 30° y las normales se ponderan por el área de las caras,
    # así las caras planas se ven planas y los cantos redondeados siguen suaves.
    figura.data.set_sharp_from_angle(angle=math.radians(30))
    mod = figura.modifiers.new("normales", "WEIGHTED_NORMAL")
    mod.mode = "FACE_AREA"
    mod.weight = 100
    mod.keep_sharp = True
for ob in (negro, placa, texto, figura):
    if ob:
        zs = [(ob.matrix_world @ v.co).z for v in ob.data.vertices]
        print(f"Info {ob.name}: {len(ob.data.polygons)} caras, mat={[m.name for m in ob.data.materials]}, "
              f"z=[{min(zs):.4f},{max(zs):.4f}]")

objs = [o for o in (negro, placa, texto, figura) if o]
pts = [v.co.copy() for o in objs for v in o.data.vertices]
lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
centro = (lo + hi) / 2
alto = hi.z - lo.z


# ---------------------------------------------------------------- fondo curvo (ciclorama)
def ciclorama():
    # suelo amplio y fondo lejano: la luz cae junto al premio y el fondo queda oscuro
    r, ancho, fondo_y, alto_c, n = 1.0, 12.0, 3.0, 6.0, 24
    perfil = [(-6.0, 0.0)]
    for i in range(n + 1):
        t = math.pi / 2 * i / n
        perfil.append((fondo_y + r * math.sin(t), r * (1 - math.cos(t))))
    perfil.append((fondo_y + r, alto_c))
    me = bpy.data.meshes.new("ciclorama")
    verts = [(x, y, z) for (y, z) in perfil for x in (-ancho / 2, ancho / 2)]
    caras = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(perfil) - 1)]
    me.from_pydata(verts, [], caras)
    ob = bpy.data.objects.new("ciclorama", me)
    escena.collection.objects.link(ob)
    me.materials.append(FONDO)
    for p in me.polygons:
        p.use_smooth = True
    return ob


fondo = ciclorama()

# ---------------------------------------------------------------- mundo: estudio para los reflejos
mundo = bpy.data.worlds.new("estudio")
escena.world = mundo
try:
    mundo.use_nodes = True
except Exception:
    pass
nt = mundo.node_tree
nt.nodes.clear()
env = nt.nodes.new("ShaderNodeTexEnvironment")
hdri = os.path.join(bpy.utils.resource_path("LOCAL"), "datafiles", "studiolights", "world", "studio.exr")
env.image = bpy.data.images.load(hdri)
bg_env = nt.nodes.new("ShaderNodeBackground")
bg_env.inputs["Strength"].default_value = 0.35
bg_liso = nt.nodes.new("ShaderNodeBackground")
bg_liso.inputs["Color"].default_value = (0.03, 0.03, 0.033, 1.0)
camino = nt.nodes.new("ShaderNodeLightPath")
mezcla = nt.nodes.new("ShaderNodeMixShader")
salida = nt.nodes.new("ShaderNodeOutputWorld")
nt.links.new(env.outputs["Color"], bg_env.inputs["Color"])
nt.links.new(camino.outputs["Is Camera Ray"], mezcla.inputs[0])
nt.links.new(bg_env.outputs["Background"], mezcla.inputs[1])
nt.links.new(bg_liso.outputs["Background"], mezcla.inputs[2])
nt.links.new(mezcla.outputs["Shader"], salida.inputs["Surface"])


# ---------------------------------------------------------------- luces de estudio
def luz(nombre, potencia, tamano, color=(1, 1, 1)):
    d = bpy.data.lights.new(nombre, "AREA")
    d.energy = potencia
    d.size = tamano
    d.color = color
    ob = bpy.data.objects.new(nombre, d)
    escena.collection.objects.link(ob)
    return ob


def apuntar(ob, destino):
    ob.rotation_euler = (destino - ob.location).to_track_quat("-Z", "Y").to_euler()


def en_esfera(az, el, dist):
    """az: grados desde el frente (-Y) hacia +X; el: grados de elevación."""
    az, el = math.radians(az), math.radians(el)
    return Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el))) * dist


k = alto / 0.15                     # las potencias están ajustadas para un premio de 15 cm
LUCES = [  # nombre, potencia (W), tamaño (m), azimut, elevación, distancia (m), color
    ("principal", 55 * k * k, 0.35 * k, -45, 35, 0.55 * k, (1.0, 0.97, 0.92)),
    ("relleno", 18 * k * k, 0.50 * k, 60, 15, 0.65 * k, (0.92, 0.95, 1.0)),
    ("contra", 60 * k * k, 0.25 * k, 160, 45, 0.55 * k, (1.0, 1.0, 1.0)),
    ("cenital", 10 * k * k, 0.40 * k, 0, 85, 0.60 * k, (1.0, 1.0, 1.0)),
]
luces = [(luz(n, w, t, c), az, el, d) for (n, w, t, az, el, d, c) in LUCES]

# ---------------------------------------------------------------- cámara y render
cam_d = bpy.data.cameras.new("camara")
cam_d.lens = 70
cam_d.clip_start = 0.001    # 1 mm: en los primeros planos la cámara está a menos de 10 cm (el valor por defecto)
cam_d.clip_end = 100.0
cam = bpy.data.objects.new("camara", cam_d)
escena.collection.objects.link(cam)
escena.camera = cam

escena.render.engine = "CYCLES"
escena.cycles.device = "CPU"
escena.cycles.samples = a.muestras
escena.cycles.use_denoising = True
escena.cycles.max_bounces = 10
escena.cycles.glossy_bounces = 6
escena.render.resolution_x = escena.render.resolution_y = a.px
escena.render.image_settings.file_format = "PNG"
escena.view_settings.view_transform = "AgX"
for look in ("AgX - Punchy", "Punchy", "AgX - Medium High Contrast"):
    try:
        escena.view_settings.look = look
        break
    except Exception:
        pass

VISTAS = {  # azimut, elevación (grados)
    "frontal": (0, 6),
    "frontal_alta": (18, 18),        # frontal, pero algo elevada y girada hacia la derecha
    "lateral": (90, 6),
    "tres_cuartos": (35, 18),
    "superior": (0, 85),
    "detalle": (20, 10),
    "espalda": (180, 10),           # vistas extra para revisar
    "espalda_alta": (198, 18),      # espalda, algo elevada y girada (como frontal_alta, por detrás)
    "tres_cuartos_b": (-35, 18),
    "placa": (0, 8),                # primer plano de la placa (la cara está echada 8° hacia atrás)
    "cabeza": (20, 8),              # primeros planos de la cabeza (la parte más alta de la figura)
    "cabeza_der": (70, 8),
    "cabeza_izq": (-70, 8),
}


def encuadrar(direccion, objetivo, puntos, margen=0.90):
    cam.rotation_euler = (-direccion).to_track_quat("-Z", "Y").to_euler()
    rot_inv = cam.rotation_euler.to_matrix().inverted()
    lim = math.tan(math.atan(cam_d.sensor_width / 2 / cam_d.lens)) * margen
    lo_d, hi_d = 0.01, 20.0
    for _ in range(50):
        dist = (lo_d + hi_d) / 2
        loc = objetivo + direccion * dist
        cabe = True
        for p in puntos:
            q = rot_inv @ (p - loc)
            if q.z >= -1e-6 or abs(q.x / -q.z) > lim or abs(q.y / -q.z) > lim:
                cabe = False
                break
        if cabe:
            hi_d = dist
        else:
            lo_d = dist
    cam.location = objetivo + direccion * hi_d


os.makedirs(a.salida, exist_ok=True)
fig_pts = [v.co.copy() for v in figura.data.vertices] if figura else pts
# para encuadrar basta con la envolvente: 8 esquinas de la caja de todo el premio
pts = [Vector((x, y, z)) for x in (lo.x, hi.x) for y in (lo.y, hi.y) for z in (lo.z, hi.z)]
for vista in [v.strip() for v in a.vistas.split(",") if v.strip()]:
    az, el = VISTAS[vista]
    fondo.rotation_euler = (0, 0, math.radians(az))
    for ob, laz, lel, d in luces:
        ob.location = centro + en_esfera(az + laz, lel, d)
        apuntar(ob, centro)
    direccion = en_esfera(az, el, 1.0).normalized()
    if vista == "detalle":   # primer plano de la parte de arriba de la figura
        f_lo = Vector((min(p.x for p in fig_pts), min(p.y for p in fig_pts), min(p.z for p in fig_pts)))
        f_hi = Vector((max(p.x for p in fig_pts), max(p.y for p in fig_pts), max(p.z for p in fig_pts)))
        z_corte = f_hi.z - (f_hi.z - f_lo.z) * 0.42
        caja = [Vector((x, y, z)) for x in (f_lo.x, f_hi.x) for y in (f_lo.y, f_hi.y) for z in (z_corte, f_hi.z)]
        encuadrar(direccion, (caja[0] + caja[-1]) / 2, caja, 0.95)
    elif vista.startswith("cabeza"):   # cabeza: lo más alto de la figura, cerca del punto más alto
        tope = max(fig_pts, key=lambda p: p.z)
        alto = tope.z - min(p.z for p in fig_pts)
        sel = [p for p in fig_pts if p.z > tope.z - alto * 0.2
               and (p.x - tope.x) ** 2 + (p.y - tope.y) ** 2 < (alto * 0.12) ** 2]
        lo = Vector((min(p.x for p in sel), min(p.y for p in sel), min(p.z for p in sel)))
        hi = Vector((max(p.x for p in sel), max(p.y for p in sel), max(p.z for p in sel)))
        caja = [Vector((x, y, z)) for x in (lo.x, hi.x) for y in (lo.y, hi.y) for z in (lo.z, hi.z)]
        encuadrar(direccion, (lo + hi) / 2, caja, 0.9)
    elif vista == "placa" and placa:
        p_pts = [v.co for v in placa.data.vertices]
        p_lo = Vector((min(p.x for p in p_pts), min(p.y for p in p_pts), min(p.z for p in p_pts)))
        p_hi = Vector((max(p.x for p in p_pts), max(p.y for p in p_pts), max(p.z for p in p_pts)))
        caja = [Vector((x, y, z)) for x in (p_lo.x, p_hi.x) for y in (p_lo.y, p_hi.y) for z in (p_lo.z, p_hi.z)]
        encuadrar(direccion, (p_lo + p_hi) / 2, caja, 0.97)
    else:
        encuadrar(direccion, centro, pts)
    ruta = os.path.join(a.salida, f"{a.nombre}_{'gris' if a.gris else 'oro'}_{vista}.png")
    escena.render.filepath = ruta
    bpy.ops.render.render(write_still=True)
    print(f"Foto {vista} -> {ruta}")
