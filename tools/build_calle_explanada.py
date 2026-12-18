"""Suelo de la Plaza Principal: losa de cantera con franjas curvas de piedra gris (datos/calle_explanada.json).

    blender --background --python-exit-code 1 --python tools/build_calle_explanada.py
Sale en assets/models/streets/explanada/suelo.glb, en trozos de 42 m: Mobile admite 8 luces por malla.
Después: tools/place_calle.gd -- explanada. Sin luces.
"""
import json
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import calles_kit as C

D = json.load(open(os.path.join(C.K.RAIZ, "tools", "la_piedad", "datos", "calle_explanada.json")))


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    mats = C.texturas()
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    o, total = D["origen"], 0
    for clave, capas in sorted(D["trozos"].items()):
        ob = C.suelo("Suelo_" + clave, [(t, capas[t]) for t in ("explanada", "losa") if t in capas], o, mats)
        total += len(ob.data.polygons)
    me = bpy.data.meshes.new("SueloColision-colonly")
    v = [(p[0] - o[0], -(p[2] - o[2]), p[1] - o[1]) for t in D["colision"] for p in t]
    # Los triángulos vienen en el orden de Godot (horario); glTF usa el contrario.
    me.from_pydata(v, [], [(3 * i, 3 * i + 2, 3 * i + 1) for i in range(len(D["colision"]))])
    bpy.context.scene.collection.objects.link(bpy.data.objects.new("SueloColision-colonly", me))
    C.escribir("explanada", "suelo")
    print("CALLE explanada", len(D["trozos"]), "trozos", total, "triángulos, colisión", len(D["colision"]))


if __name__ == "__main__":
    main()
