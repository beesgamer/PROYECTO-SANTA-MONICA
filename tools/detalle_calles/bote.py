"""Bote de basura metálico ligero a partir de metal_trash_can (Poly Haven, CC0): el oxidado, con su tapa puesta.
    Blender -b --python tools/detalle_calles/bote.py -- <carpeta con metal_trash_can.gltf>  → assets/models/props/bote_basura.glb"""
import os, sys
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=sys.argv[-1] + "/metal_trash_can.gltf")
L = [o for o in bpy.context.scene.objects if o.type == "MESH"]
for o in L:
    if "rust" in o.name: bpy.data.objects.remove(o)
L = [o for o in bpy.context.scene.objects if o.type == "MESH"]
for o in L:
    bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.object.parent_clear(type="CLEAR_KEEP_TRANSFORM")
    print("PIEZA", o.name, [[round(min(v[i] for v in [o.matrix_world @ p.co for p in o.data.vertices]), 2), round(max(v[i] for v in [o.matrix_world @ p.co for p in o.data.vertices]), 2)] for i in range(3)], [round(a, 2) for a in o.rotation_euler])
    if o.name.endswith("lid"):
        o.rotation_mode = "XYZ"; o.rotation_euler = (0, 0, 0); o.location = (0.5, 0, 0)
        bpy.context.view_layer.update(); z = [(o.matrix_world @ p.co).z for p in o.data.vertices]; xs = [(o.matrix_world @ p.co).x for p in o.data.vertices]; ys = [(o.matrix_world @ p.co).y for p in o.data.vertices]
        o.location = (o.location.x + .5 - (min(xs) + max(xs)) / 2, -(min(ys) + max(ys)) / 2, .885 - min(z))
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True); bpy.ops.object.join()
o = bpy.context.view_layer.objects.active; o.name = "BoteBasura"
for v in o.data.vertices: v.co.x -= .5
m = o.modifiers.new("d", "DECIMATE"); m.ratio = .35
bpy.ops.object.modifier_apply(modifier="d"); print("BOTE", len(o.data.polygons), [round(x, 2) for x in o.dimensions])
os.makedirs("assets/models/props", exist_ok=True)
bpy.ops.export_scene.gltf(filepath=os.path.abspath("assets/models/props/bote_basura.glb"), export_format="GLB", use_selection=True, export_tangents=True, export_image_format="JPEG", export_jpeg_quality=88)
