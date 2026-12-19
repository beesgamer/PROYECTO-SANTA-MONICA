"""Escribe los .import de los .glb de una calle de fachadas y los materiales de las texturas nuevas.

    python3 tools/importar_calle.py hidalgo      (después: godot --headless --path . --import)
Conserva el uid si el .import ya existe. Material externo por nombre y visibility_range por nodo.
"""
import glob
import os
import re
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CALLES = os.path.join(RAIZ, "assets", "models", "streets")
CERCA, LEJOS = 45.0, 230.0


def main():
    plantilla = open(os.path.join(CALLES, "plaza_1", "negocio_fragola.glb.import")).read()
    parametros = plantilla[plantilla.index("[params]"):plantilla.index("_subresources=")]
    final = plantilla[plantilla.index("gltf/naming_version"):]
    for glb in sorted(glob.glob(os.path.join(CALLES, sys.argv[1], "*.glb"))):
        datos = open(glb, "rb").read()
        texto = datos[20:20 + int.from_bytes(datos[12:16], "little")].decode()
        mats = sorted({m for m in re.findall(r'"name":"(Calles\w+)"', texto)})
        nodos = [n for n in ("Fachada", "Silleria", "Puertas", "Interior", "Guarnicion", "Senales", "Postes", "Arbolado", "Mobiliario", "Foro", "Escuela", "MuroPiedra") if f'"name":"{n}"' in texto]
        m = ",\n".join(f'"{k}": {{\n"use_external/enabled": true,\n"use_external/fallback_path": "res://assets/materials/streets/calles_{k[6:].lower()}.tres",\n"use_external/path": "res://assets/materials/streets/calles_{k[6:].lower()}.tres"\n}}' for k in mats)
        filas = []
        for n in nodos:
            lejos = f'"name":"{n}Lejos"' in texto
            extra = '"mesh_instance/cast_shadow": 0,\n' if n in ("Interior", "Guarnicion", "Puertas") else ""  # las hojas van hundidas: su sombra no se ve
            filas.append(f'"PATH:{n}": {{\n{extra}"mesh_instance/visibility_range_end": {LEJOS if n in ("Guarnicion", "MuroPiedra") else CERCA}\n}}')
            if lejos:
                sombra = '"mesh_instance/cast_shadow": 0,\n' if n == "Mobiliario" else ""
                filas.append(f'"PATH:{n}Lejos": {{\n{sombra}"mesh_instance/visibility_range_begin": {CERCA},\n"mesh_instance/visibility_range_end": {LEJOS}\n}}')
        destino = glb + ".import"
        viejo = open(destino).read() if os.path.exists(destino) else ""
        uid = re.search(r'^uid=.*$', viejo, re.M)
        res = "res://" + os.path.relpath(glb, RAIZ)
        cabeza = '[remap]\n\nimporter="scene"\nimporter_version=1\ntype="PackedScene"\n' + (uid.group(0) + "\n" if uid else "") + f'\n[deps]\n\nsource_file="{res}"\n\n'
        # tools/post_import_calle.gd: material del Interior y, en árboles y fuentes, post_import_follaje.gd.
        guion = "res://tools/post_import_calle.gd" if ('"name":"Arbolado"' in texto or '"name":"Interior"' in texto or '"name":"Fachada"' in texto or '"name":"Guarnicion"' in texto or os.path.basename(glb) == "fuente.glb") else ""
        parametros_ = re.sub(r'^import_script/path=".*"$', f'import_script/path="{guion}"', parametros, flags=re.M)
        open(destino, "w").write(cabeza + parametros_ + '_subresources={\n"materials": {\n' + m + '\n},\n"nodes": {\n' + ",\n".join(filas) + "\n}\n}\n" + final)
        print(os.path.basename(glb), mats, nodos)


if __name__ == "__main__":
    main()
