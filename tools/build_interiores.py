"""Atlas de cuartos para los vidrios (Interior Mapping, assets/materials/world/vidrio_interior.gdshaderinc).
  Blender -b --python tools/build_interiores.py -- <carpeta de modelos de Poly Haven> <salida> [cuarto ...]
  python3 tools/build_interiores.py --unir <salida>     -> assets/textures/world/interiores.png
Cada cuarto mide 4 x 3 x 4 m y se ve desde 4 m delante de su vidrio (la boca llena la imagen). RGB = cuarto
iluminado, A = profundidad / 4 m: con ella el shader mueve los muebles con paralaje de verdad.
Celdas: 0 abarrotes, 1 ropa, 2 farmacia, 3 consultorio, 4 mueblería, 5 sala, 6 recámara, 7 comedor.
Modelos: Poly Haven, CC0 (lista en docs/CREDITOS_ARTE.md). No hace falta guardarlos en el proyecto."""
import math, os, random, sys

AQUI = os.path.dirname(os.path.abspath(__file__))
PROY = os.path.dirname(AQUI)
W, H = 1024, 768


def unir(sal):
    import numpy as np
    from PIL import Image
    A = np.zeros((2 * H, 4 * W, 4), np.uint8)
    for i in range(8):
        c = np.array(Image.open(f"{sal}/cuarto_{i}.png").convert("RGB")); d = np.array(Image.open(f"{sal}/prof_{i}.png"))
        d = (d[..., 0] if d.ndim == 3 else d).astype(np.float32); d = d / (65535 if d.max() > 255 else 255)
        s = np.s_[i // 4 * H:(i // 4 + 1) * H, i % 4 * W:(i % 4 + 1) * W]
        A[s][..., :3] = c; A[s][..., 3] = np.clip(d * 255, 1, 255).astype(np.uint8)
    os.makedirs(PROY + "/assets/textures/world", exist_ok=True)
    Image.fromarray(A, "RGBA").save(PROY + "/assets/textures/world/interiores.png")


if "--unir" in sys.argv:
    unir(sys.argv[-1]); sys.exit()

import bpy
from mathutils import Vector

ARG = sys.argv[sys.argv.index("--") + 1:]
MOD, SAL = ARG[0], ARG[1]
CUALES = [int(x) for x in ARG[2:]] or list(range(8))
R = random.Random(5)


def mat(color, rug=0.7, emision=0.0):
    m = bpy.data.materials.new("m"); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1); b.inputs["Roughness"].default_value = rug
    if emision:
        b.inputs["Emission Color"].default_value = (*color, 1); b.inputs["Emission Strength"].default_value = emision
    return m


def caja(x0, x1, y0, y1, z0, z1, m):
    bpy.ops.mesh.primitive_cube_add(size=1, location=((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))
    o = bpy.context.object; o.scale = (x1 - x0, y1 - y0, z1 - z0); o.data.materials.append(m if hasattr(m, "name") else mat(m)); return o


def poner(nombre, x, y, z=0.0, giro=0.0, alto=None, ruta=None):
    """Modelo apoyado en z, centrado en x, y. alto: lo escala a esa altura (m)."""
    antes = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=ruta or f"{MOD}/{nombre}/{nombre}.gltf")
    nuevos = [o for o in bpy.data.objects if o not in antes]
    raiz = bpy.data.objects.new("r", None); bpy.context.collection.objects.link(raiz)
    for o in nuevos:
        if o.parent is None or o.parent not in nuevos: o.parent = raiz
    bpy.context.view_layer.update()
    p = [o.matrix_world @ Vector(c) for o in nuevos if o.type == "MESH" for c in o.bound_box]
    lo = Vector([min(q[i] for q in p) for i in range(3)]); hi = Vector([max(q[i] for q in p) for i in range(3)])
    k = alto / (hi.z - lo.z) if alto else 1.0
    raiz.rotation_euler = (0, 0, math.radians(giro)); raiz.scale = (k, k, k)
    c = Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z)) * k
    c.rotate(raiz.rotation_euler); raiz.location = Vector((x, y, z)) - c
    return nuevos


def productos(x0, x1, y, z, alto, tonos, hondo=0.22, eje="x"):
    """Fila de cajas y botes de colores sobre un entrepaño (eje y: estante en un muro lateral)."""
    a = x0
    while a < x1 - 0.05:
        w = R.uniform(0.05, 0.14); h = alto * R.uniform(0.55, 0.95); n = R.choice((1, 2, 3)); m = mat(R.choice(tonos), 0.45)
        for _ in range(n):
            if a + w > x1: break
            if eje == "x": caja(a, a + w * 0.94, y - hondo, y, z, z + h, m)
            else: caja(y - hondo / 2, y + hondo / 2, a, a + w * 0.94, z, z + h, m)
            a += w


def estante(x0, x1, y, zs, color, tonos, hondo=0.35, alto=0.34):
    m = mat(color, 0.5)
    caja(x0, x0 + 0.04, y - hondo, y, 0, zs[-1] + 0.4, m); caja(x1 - 0.04, x1, y - hondo, y, 0, zs[-1] + 0.4, m)
    for z in zs:
        caja(x0, x1, y - hondo, y, z - 0.03, z, m); productos(x0 + 0.05, x1 - 0.05, y - 0.05, z, alto, tonos)


def estante_lado(x, y0, y1, zs, color, tonos):
    m = mat(color, 0.5)
    for z in zs:
        caja(x - 0.17, x + 0.17, y0, y1, z - 0.03, z, m); productos(y0, y1, x, z, 0.32, tonos, 0.3, "y")


VIVOS = [(0.7, 0.06, 0.05), (0.85, 0.5, 0.04), (0.05, 0.2, 0.55), (0.08, 0.4, 0.12), (0.8, 0.75, 0.65), (0.85, 0.72, 0.1), (0.5, 0.08, 0.3), (0.9, 0.9, 0.88)]
PASTEL = [(0.85, 0.87, 0.9), (0.2, 0.5, 0.7), (0.8, 0.85, 0.88), (0.15, 0.55, 0.4), (0.85, 0.4, 0.35), (0.75, 0.8, 0.5), (0.9, 0.9, 0.9)]
TELAS = [(0.5, 0.08, 0.1), (0.06, 0.12, 0.3), (0.75, 0.7, 0.6), (0.1, 0.1, 0.11), (0.2, 0.35, 0.3), (0.7, 0.4, 0.15), (0.6, 0.55, 0.7), (0.8, 0.8, 0.78)]


def cascaron(muro, piso, techo=(0.75, 0.74, 0.7), zocalo=None, tiras=True, azulejo=None):
    for a in ((-2.05, -2, 0, 4, 0, 3), (2, 2.05, 0, 4, 0, 3), (-2.05, 2.05, 4, 4.05, 0, 3)): caja(*a, mat(muro, 0.85))
    caja(-2.05, 2.05, 0, 4.05, 3, 3.05, mat(techo, 0.9))
    m = mat(piso, 0.35); caja(-2.05, 2.05, 0, 4.05, -0.05, 0, m)
    n = m.node_tree; q = n.nodes.new("ShaderNodeTexBrick" if azulejo is None else "ShaderNodeTexChecker"); g = n.nodes.new("ShaderNodeNewGeometry"); n.links.new(g.outputs["Position"], q.inputs["Vector"])
    if azulejo is None:
        q.offset = 0; q.inputs["Scale"].default_value = 1; q.inputs["Brick Width"].default_value = 0.4; q.inputs["Row Height"].default_value = 0.4; q.inputs["Mortar Size"].default_value = 0.006
        q.inputs["Color1"].default_value = (*piso, 1); q.inputs["Color2"].default_value = (*[c * 0.9 for c in piso], 1); q.inputs["Mortar"].default_value = (*[c * 0.4 for c in piso], 1)
    else:
        q.inputs["Scale"].default_value = 2.5; q.inputs["Color1"].default_value = (*piso, 1); q.inputs["Color2"].default_value = (*azulejo, 1)
    n.links.new(q.outputs["Color"], n.nodes["Principled BSDF"].inputs["Base Color"])
    if zocalo:
        z = mat(zocalo, 0.5)
        for a in ((-2.0, -1.98, 0, 4, 0, 1.1), (1.98, 2, 0, 4, 0, 1.1), (-2, 2, 3.98, 4, 0, 1.1)): caja(*a, z)
    if tiras:
        for x in (-0.9, 0.9): caja(x - 0.08, x + 0.08, 0.7, 3.3, 2.95, 2.985, mat((1, 0.97, 0.9), 0.5, 9))


def foco(x, y, z, w, color=(1, 0.82, 0.6), t=0.5):
    bpy.ops.object.light_add(type="AREA", location=(x, y, z)); o = bpy.context.object; o.data.energy = w; o.data.color = color; o.data.size = t


def persona(x, y, giro, sexo, prendas):
    """Persona del juego, de frente al vidrio (giro en grados) y apoyada en el suelo."""
    antes = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=f"{PROY}/assets/models/people/persona_{sexo}.glb")
    nuevos = [o for o in bpy.data.objects if o not in antes]
    for o in nuevos:
        if o.parent is None: o.location = (x, y, 0); o.rotation_mode = "XYZ"; o.rotation_euler = (0, 0, math.radians(giro))
        if o.type != "MESH": continue
        o.hide_render = not any(o.name.startswith(k) for k in prendas)
        for k, c in prendas.items():
            if o.name.startswith(k): o.data.materials.clear(); o.data.materials.append(mat(c, 0.8))


def ropa_colgada(x0, x1, y, z=1.55, giro=False):
    caja(x0, x1, y - 0.015, y + 0.015, z, z + 0.03, mat((0.5, 0.5, 0.5), 0.3))
    for x in (x0, x1): caja(x - 0.015, x + 0.015, y - 0.015, y + 0.015, 0, z, mat((0.5, 0.5, 0.5), 0.3))
    a = x0 + 0.06
    while a < x1 - 0.06:
        L = R.uniform(0.6, 0.95); o = caja(a, a + 0.035, y - 0.22, y + 0.22, z - L, z - 0.06, mat(R.choice(TELAS), 0.95)); o.rotation_euler[2] = R.uniform(-0.12, 0.12); a += R.uniform(0.06, 0.1)


GENTE = dict(Playera=(0.5, 0.1, 0.1), Pantalon=(0.05, 0.07, 0.14), Piel=(0.42, 0.24, 0.15), Pelo=(0.02, 0.015, 0.01), Ojos=(0.02, 0.02, 0.02), Zapatos=(0.03, 0.03, 0.03))


def cuarto(i):
    if i == 0:
        cascaron((0.75, 0.68, 0.5), (0.45, 0.42, 0.38), zocalo=(0.1, 0.3, 0.45))
        estante(-1.95, 0.0, 3.95, (0.15, 0.6, 1.05, 1.5, 1.95), (0.6, 0.6, 0.62), VIVOS); estante(0.05, 1.95, 3.95, (0.15, 0.6, 1.05, 1.5, 1.95), (0.6, 0.6, 0.62), VIVOS)
        estante_lado(-1.8, 0.7, 3.2, (0.4, 0.85, 1.3, 1.75), (0.6, 0.6, 0.62), VIVOS)
        caja(0.7, 1.9, 1.5, 2.0, 0, 0.95, mat((0.35, 0.2, 0.1))); caja(0.65, 1.95, 1.45, 2.05, 0.95, 1.0, mat((0.7, 0.68, 0.6), 0.3))
        poner("CashRegister_01", 1.1, 1.75, 1.0, 20, 0.4); productos(1.4, 1.85, 1.9, 1.0, 0.25, VIVOS)
        poner("plastic_crate_02", -0.3, 1.0, 0, 8, 0.32); poner("plastic_crate_02", -0.3, 1.0, 0.32, -5, 0.32); poner("wooden_crate_02", -0.95, 0.9, 0, 4, 0.35); poner("cardboard_box_01", 0.2, 2.9, 0, 30, 0.35)
        persona(1.35, 2.5, 0, "male", GENTE)
    elif i == 1:
        cascaron((0.8, 0.78, 0.74), (0.5, 0.36, 0.22), tiras=False)
        for x in (-1.3, 0, 1.3): foco(x, 1.2, 2.9, 20, (1, 0.9, 0.75), 0.2); foco(x, 3.0, 2.9, 14, (1, 0.9, 0.75), 0.2)
        ropa_colgada(-1.9, -0.3, 3.5, 1.9); ropa_colgada(0.4, 1.9, 3.5, 1.9); ropa_colgada(-1.9, -0.9, 2.1); ropa_colgada(0.9, 1.9, 2.1)
        blanco = (0.8, 0.78, 0.75)
        persona(-1.1, 0.75, 12, "female", dict(GENTE, Piel=blanco, Pelo=blanco, Ojos=blanco, Playera=(0.6, 0.06, 0.12))); persona(0.95, 0.7, -14, "male", dict(GENTE, Piel=blanco, Pelo=blanco, Ojos=blanco, Playera=(0.08, 0.16, 0.35), Pantalon=(0.35, 0.3, 0.22)))
        caja(-0.5, 0.5, 1.9, 2.5, 0, 0.75, mat((0.3, 0.18, 0.1)))
        for x in (-0.35, 0, 0.35):
            for z in range(4): caja(x - 0.14, x + 0.14, 2.05, 2.35, 0.75 + z * 0.05, 0.795 + z * 0.05, mat(R.choice(TELAS), 0.95))
        poner("ornate_mirror_01", 0.05, 3.9, 0.9, 0, 1.2)
    elif i == 2:
        cascaron((0.82, 0.85, 0.86), (0.7, 0.71, 0.7), techo=(0.85, 0.85, 0.85), zocalo=(0.1, 0.42, 0.36))
        for a, b in ((-1.95, -0.7), (-0.65, 0.65), (0.7, 1.95)): estante(a, b, 3.95, (0.3, 0.68, 1.06, 1.44, 1.82, 2.2), (0.85, 0.86, 0.87), PASTEL, 0.3, 0.28)
        caja(-1.9, 1.2, 1.9, 2.35, 0, 0.98, mat((0.85, 0.87, 0.88), 0.2)); caja(-1.9, 1.2, 1.88, 1.9, 0.35, 0.6, mat((0.08, 0.45, 0.35), 0.3))
        productos(-1.8, -0.7, 2.25, 0.98, 0.22, PASTEL); poner("CashRegister_01", 0.7, 2.1, 0.98, 10, 0.36); persona(-0.1, 2.85, 0, "female", dict(GENTE, Playera=(0.8, 0.82, 0.84)))
        caja(-0.35, 0.35, 3.6, 3.62, 2.5, 2.64, mat((0.05, 0.7, 0.3), 0.5, 4)); caja(-0.07, 0.07, 3.6, 3.62, 2.36, 2.78, mat((0.05, 0.7, 0.3), 0.5, 4)); estante_lado(1.8, 0.6, 1.8, (0.4, 0.85, 1.3), (0.85, 0.86, 0.87), PASTEL)
    elif i == 3:
        cascaron((0.6, 0.7, 0.7), (0.55, 0.53, 0.5), techo=(0.8, 0.8, 0.78))
        poner("metal_office_desk", 0.5, 2.7, 0, 180); poner("classic_laptop", 0.4, 2.7, 0.76, 0); persona(0.5, 3.35, 0, "female", dict(GENTE, Playera=(0.15, 0.3, 0.45)))
        for x in (-1.6, -0.95): poner("plastic_monobloc_chair_01", x, 3.2, 0, 0)
        poner("potted_plant_04", 1.6, 3.4, 0, 0, 1.0); poner("drawer_cabinet", -0.2, 3.7, 0, 0, 1.1); poner("wall_clock", -0.6, 3.93, 2.0, 0, 0.35)
        for x in (-1.5, 0.9): poner("hanging_picture_frame_01", x, 3.95, 1.5, 0, 0.7)
        poner("GreenChair_01", 0.1, 1.4, 0, 160); poner("side_table_01", -1.5, 1.6, 0)
    elif i == 4:
        cascaron((0.55, 0.5, 0.44), (0.42, 0.28, 0.16), tiras=False)
        for x in (-1.2, 0.2, 1.4): foco(x, 1.3, 2.9, 24, (1, 0.8, 0.55), 0.25); foco(x, 3.1, 2.9, 18, (1, 0.8, 0.55), 0.25)
        poner("sofa_02", -0.7, 3.2, 0, 0); poner("modern_coffee_table_01", -0.6, 1.9, 0); poner("modern_arm_chair_01", 1.3, 2.2, 0, -35); poner("modern_wooden_cabinet", 1.2, 3.65, 0, 0)
        poner("ceramic_vase_03", 1.0, 3.6, 0.85, 0, 0.4); poner("ArmChair_01", -1.35, 0.95, 0, 30); poner("fancy_picture_frame_01", -0.7, 3.95, 1.5, 0, 0.9); poner("potted_plant_04", 0.45, 3.5, 0, 0, 0.9)
    elif i == 5:
        cascaron((0.78, 0.6, 0.36), (0.45, 0.2, 0.13), tiras=False); foco(0, 1.9, 2.8, 62, (1, 0.78, 0.5), 0.4)
        poner("Sofa_01", -0.6, 3.3, 0, 0); poner("throw_pillows_01", -0.8, 3.2, 0.42, 0, 0.3); poner("modern_coffee_table_01", -0.5, 2.1, 0); poner("painted_wooden_cabinet", 1.5, 3.6, 0, 0); poner("television_02", 1.55, 1.9, 0.6, -70, 0.5); caja(1.2, 1.9, 1.5, 2.3, 0, 0.6, mat((0.3, 0.17, 0.09)))
        poner("fancy_picture_frame_01", -0.6, 3.95, 1.45, 0, 0.85); poner("hanging_picture_frame_01", -1.7, 3.95, 1.6, 0, 0.5); poner("wall_clock", 0.6, 3.93, 2.0, 0, 0.32); poner("potted_plant_04", 0.75, 3.5, 0, 0, 0.9)
    elif i == 6:
        cascaron((0.45, 0.55, 0.62), (0.4, 0.28, 0.18), tiras=False); foco(0.2, 1.8, 2.8, 55, (1, 0.8, 0.55), 0.4)
        poner("GothicBed_01", -0.4, 2.8, 0, 0, 1.3); poner("ClassicNightstand_01", 1.0, 3.6, 0, 0); poner("ceramic_vase_01", 1.0, 3.6, 0.62, 0, 0.3); poner("painted_wooden_cabinet", 1.6, 2.4, 0, -90, 1.9); poner("hanging_picture_frame_01", -0.4, 3.95, 1.7, 0, 0.6)
    else:
        cascaron((0.7, 0.72, 0.6), (0.62, 0.58, 0.5), tiras=False, azulejo=(0.25, 0.12, 0.08)); foco(0, 2.0, 2.8, 62, (1, 0.85, 0.62), 0.4)
        poner("dining_table", -0.1, 2.1, 0, 90); poner("dining_chair_02", -0.95, 2.0, 0, 90); poner("dining_chair_02", 0.75, 2.2, 0, -90); poner("electric_stove", 1.5, 3.6, 0, 0); poner("painted_wooden_cabinet", -1.4, 3.65, 0, 0, 1.8); poner("vintage_microwave", 0.6, 3.7, 0.9, 0); caja(0.1, 1.1, 3.4, 3.98, 0, 0.9, mat((0.75, 0.72, 0.65)))
        poner("wicker_basket_02", -0.1, 2.1, 0.76, 0, 0.16); poner("wall_clock", 0.3, 3.93, 2.0, 0, 0.32); caja(0.1, 1.95, 3.7, 3.98, 1.6, 2.3, mat((0.5, 0.32, 0.18)))


def escena(i):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene; s.world = bpy.data.worlds.new("w"); s.world.use_nodes = True
    s.world.node_tree.nodes["Background"].inputs[0].default_value = (0.75, 0.85, 1, 1); s.world.node_tree.nodes["Background"].inputs[1].default_value = 0.55
    cuarto(i)
    c = bpy.data.cameras.new("c"); o = bpy.data.objects.new("c", c); s.collection.objects.link(o); s.camera = o
    o.location = (0, -4, 1.5); o.rotation_euler = (math.pi / 2, 0, 0); c.sensor_width = 36; c.lens = 36; c.clip_start = 3.99
    s.render.engine = "CYCLES"; p = bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type = "METAL"; p.get_devices()
    for d in p.devices: d.use = True
    s.cycles.device = "GPU"; s.cycles.samples = 48; s.cycles.use_denoising = True
    s.render.resolution_x, s.render.resolution_y = W, H; s.view_settings.view_transform = "Standard"; s.view_settings.exposure = -0.2
    s.render.filepath = f"{SAL}/cuarto_{i}.png"; bpy.ops.render.render(write_still=True)
    # Profundidad: y / 4 como emisión, sin suavizar ni gestión de color.
    m = bpy.data.materials.new("prof"); m.use_nodes = True; n = m.node_tree; n.nodes.clear()
    g = n.nodes.new("ShaderNodeNewGeometry"); x = n.nodes.new("ShaderNodeSeparateXYZ"); k = n.nodes.new("ShaderNodeMath"); k.operation = "MULTIPLY"; k.inputs[1].default_value = 0.25
    e = n.nodes.new("ShaderNodeEmission"); r = n.nodes.new("ShaderNodeOutputMaterial")
    n.links.new(g.outputs["Position"], x.inputs[0]); n.links.new(x.outputs[1], k.inputs[0]); n.links.new(k.outputs[0], e.inputs[0]); n.links.new(e.outputs[0], r.inputs[0])
    s.view_layers[0].material_override = m; s.world.node_tree.nodes["Background"].inputs[1].default_value = 0
    s.cycles.samples = 1; s.cycles.use_denoising = False; s.cycles.max_bounces = 0; s.cycles.filter_width = 0.01; s.view_settings.view_transform = "Raw"; s.view_settings.exposure = 0
    s.render.image_settings.color_mode = "BW"; s.render.image_settings.color_depth = "16"
    s.render.filepath = f"{SAL}/prof_{i}.png"; bpy.ops.render.render(write_still=True)


for i in CUALES:
    escena(i); print("CUARTO", i)
