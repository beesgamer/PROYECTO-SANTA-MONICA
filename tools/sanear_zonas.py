"""Deja las escenas de zona sin recursos que den errores en el editor. Se puede repetir; va siempre al final.

    python3 tools/sanear_zonas.py [--prueba]

1. Mallas sin superficies y colisiones sin caras (manzanas que ya no tienen volumen genérico): el editor
   intentaba dibujarlas -> "array_len == 0" (mesh.cpp:1827). Se quita el nodo y el .res vacío.
2. MultiMesh incrustados -> world/santa_monica/multimesh/*.tres: al recargar una zona abierta, el editor
   reasignaba su formato con instancias puestas -> "Instance count must be 0 to change the transform format".
3. Nodos Lejanas_N de tools/fusionar_lejanas.gd.
Edita el .tscn como texto: reempaquetar la escena con `-s` pierde exports de scripts que usan Autoloads.
"""
import json
import os
import re
import subprocess
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GODOT = os.environ.get("GODOT", "/Applications/Godot.app/Contents/MacOS/Godot")
ZONAS = ("zone_01_centro", "zone_02_cuestas", "zone_03_ribera_puente", "zone_04_poniente", "zone_05_santa_ana")
MAPA = os.path.join(RAIZ, "world", "santa_monica")
PRUEBA = "--prueba" in sys.argv


def ruta(res):
    return os.path.join(RAIZ, res.removeprefix("res://"))


def atributo(bloque, nombre):
    m = re.search(rf'\b{nombre}="([^"]*)"', bloque.split("\n", 1)[0])
    return m[1] if m else ""


class Escena:
    """Un .tscn partido en bloques que empiezan por [ext_resource, [sub_resource, [node, [connection..."""

    def __init__(self, zona):
        self.zona, self.archivo = zona, os.path.join(MAPA, zona + ".tscn")
        self.original = open(self.archivo, encoding="utf-8").read()
        self.b = re.split(r"^(?=\[(?:gd_scene|ext_resource|sub_resource|node|connection|editable) ?)", self.original, flags=re.M)[1:]

    def nodo(self, bloque):
        padre, nombre = atributo(bloque, "parent"), atributo(bloque, "name")
        return nombre if padre in ("", ".") else f"{padre}/{nombre}"

    def externo(self, tipo, res, ident):
        """Añade un ext_resource, si no está, y devuelve su id."""
        for q in self.b:
            if q.startswith("[ext_resource") and atributo(q, "path") == res:
                return atributo(q, "id")
        i = max(k for k, q in enumerate(self.b) if q.startswith("[ext_resource"))
        salto = "\n" if self.b[i].endswith("\n\n") else ""
        self.b[i] = self.b[i].rstrip("\n") + "\n"
        self.b.insert(i + 1, f'[ext_resource type="{tipo}" path="{res}" id="{ident}"]\n{salto}')
        return ident

    def quitar_nodos(self, sobra):
        self.b = [q for q in self.b if not (q.startswith("[node") and any(self.nodo(q) == s or self.nodo(q).startswith(s + "/") for s in sobra))]

    def quitar_sin_uso(self):
        """ext_resource que ya nadie nombra."""
        texto = "".join(q for q in self.b if not q.startswith("[ext_resource"))
        self.b = [q for q in self.b if not q.startswith("[ext_resource") or f'ExtResource("{atributo(q, "id")}")' in texto]

    def guardar(self):
        texto = "".join(self.b)
        if texto != self.original and not PRUEBA:
            open(self.archivo, "w", encoding="utf-8", newline="\n").write(texto)
        return texto != self.original


def vacios(escena, lista):
    ids = {atributo(q, "id"): atributo(q, "path") for q in escena.b if q.startswith("[ext_resource") and atributo(q, "path") in lista}
    sobra = []
    for q in escena.b:
        if q.startswith("[node") and any(re.search(rf'^(mesh|shape) = ExtResource\("{re.escape(i)}"\)', q, re.M) for i in ids):
            n = escena.nodo(q)
            sobra.append(n)
            cuerpo = n.rsplit("/", 1)[0]
            if 'type="CollisionShape3D"' in q and sum(atributo(k, "parent") == cuerpo for k in escena.b if k.startswith("[node")) == 1:
                sobra.append(cuerpo)  # el StaticBody3D se quedaría sin forma
    escena.quitar_nodos(sobra)
    return sobra


def multimallas(escena):
    carpeta = os.path.join(MAPA, "multimesh")
    externos = {atributo(q, "id"): q for q in escena.b if q.startswith("[ext_resource")}
    hechas = 0
    for q in [q for q in escena.b if q.startswith('[sub_resource type="MultiMesh"')]:
        ident = atributo(q, "id")
        usa = sorted(set(re.findall(r'ExtResource\("([^"]+)"\)', q)))
        if "SubResource(" in q:
            print("  MultiMesh con malla incrustada, se deja:", escena.zona, ident)
            continue
        dueno = next((k for k in escena.b if k.startswith("[node") and f'multimesh = SubResource("{ident}")' in k), None)
        if dueno is None:
            continue
        nombre = re.sub(r"[^a-z0-9]+", "_", (escena.zona.split("_")[2] + "_" + "_".join(escena.nodo(dueno).split("/")[-3:])).lower()).strip("_") + "_" + ident.split("_")[-1]
        res = f"res://world/santa_monica/multimesh/{nombre}.tres"
        if not PRUEBA:
            os.makedirs(carpeta, exist_ok=True)
            cuerpo = q.split("\n", 1)[1].strip("\n")
            open(ruta(res), "w", encoding="utf-8", newline="\n").write('[gd_resource type="MultiMesh" format=3]\n\n' + "".join(externos[u].rstrip("\n") + "\n" for u in usa) + "\n[resource]\n" + cuerpo + "\n")
        escena.externo("MultiMesh", res, f"mm_{ident.split('_')[-1]}")
        escena.b.remove(q)
        escena.b = [k.replace(f'SubResource("{ident}")', f'ExtResource("mm_{ident.split("_")[-1]}")') for k in escena.b]
        hechas += 1
    return hechas


def lejanas(escena, entradas):
    escena.b = [q for q in escena.b if not (q.startswith("[node") and re.match(r"Lejanas_\d+$", atributo(q, "name")))]
    if not entradas:
        return 0
    guion = escena.externo("Script", "res://world/lejana_fusionada.gd", "lejana_gd")
    for e in entradas:
        malla = escena.externo("ArrayMesh", e["malla"], "lej_" + os.path.basename(e["malla"])[:-4])
        nombres = ", ".join(json.dumps(n, ensure_ascii=False) for n in e["edificios"])
        nodo = (f'[node name="{e["nodo"]}" type="MeshInstance3D" parent="{e["padre"]}"]\nvisibility_range_begin = {e["desde"]}\nvisibility_range_end = {e["hasta"]}\n'
                f'mesh = ExtResource("{malla}")\nscript = ExtResource("{guion}")\nbuildings = PackedStringArray({nombres})\n\n')
        ultimo = max(i for i, q in enumerate(escena.b) if q.startswith("[node") and (escena.nodo(q) == e["padre"] or escena.nodo(q).startswith(e["padre"] + "/")))
        if not escena.b[ultimo].endswith("\n\n"):
            escena.b[ultimo] = escena.b[ultimo].rstrip("\n") + "\n\n"
        escena.b.insert(ultimo + 1, nodo)
    return len(entradas)


def main():
    sal = subprocess.run([GODOT, "--headless", "--path", RAIZ, "-s", "res://tools/listar_vacios.gd"], capture_output=True, text=True).stdout
    lista = {linea.split(" ", 1)[1] for linea in sal.splitlines() if linea.startswith("VACIO ")}
    datos = os.path.join(MAPA, "meshes", "lejanas", "lejanas.json")
    entradas = json.load(open(datos)) if os.path.exists(datos) else []
    for zona in ZONAS:
        e = Escena(zona)
        sobra, n = vacios(e, lista), multimallas(e)
        k = lejanas(e, [q for q in entradas if q["zona"] == zona])
        e.quitar_sin_uso()
        cambio = e.guardar()
        print(f"{zona}: {len(sobra)} nodos vacíos fuera, {n} MultiMesh externos, {k} mallas lejanas{'' if cambio else ' (sin cambios)'}")
    # Un .res vacío solo se borra si ya no lo nombra ninguna escena.
    textos = "".join(open(os.path.join(MAPA, z + ".tscn"), encoding="utf-8").read() for z in ZONAS)
    for res in sorted(lista):
        if res not in textos and not PRUEBA:
            os.remove(ruta(res))
            print("  borrado", os.path.basename(res))


if __name__ == "__main__":
    main()
