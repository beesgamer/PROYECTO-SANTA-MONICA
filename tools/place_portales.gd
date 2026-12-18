extends "res://tools/build_santa_monica.gd"
## Coloca el kit de portales en la Plaza Principal, sin tocar el resto del mapa:
## 1. Cambia el blockout, los detalles y la colisión de los dos bloques con portal por los
##    recortados que deja preparar_mapa.py en mapa.bin.
## 2. Instancia los módulos .glb en <bloque>/ArtRoot/Portales.
##    godot --headless --path . -s res://tools/place_portales.gd
## Se puede repetir. Hay que ejecutarlo también después de build_santa_monica.gd.

const KIT: String = "res://assets/models/architecture/"
const ZONE_PATH: String = OUT + "zone_01_centro.tscn"
const BLOCK_OF_RUN: Dictionary = {
	"Noreste": "Block_Centro_05", "Sur": "Block_Centro_10",
}


func _run() -> void:
	_map = JSON.parse_string(FileAccess.get_file_as_string(DATA + "mapa.json")) as Dictionary
	_vertices = FileAccess.get_file_as_bytes(DATA + "mapa.bin").to_float32_array()
	_facade = load(MATERIALS + "fachada_generica.tres") as Material  # volúmenes genéricos de manzana
	_update_meshes()
	var zone: Node3D = (load(ZONE_PATH) as PackedScene).instantiate(PackedScene.GEN_EDIT_STATE_MAIN) as Node3D
	var count: int = 0
	for block_name: String in ["Block_Centro_05", "Block_Centro_10"]:
		var art: Node = zone.get_node("Manzanas/%s/ArtRoot" % block_name)
		if art.has_node("Portales"):
			var old: Node = art.get_node("Portales")
			art.remove_child(old)
			old.free()
		_add(art, Node3D.new(), "Portales")
	for run: Dictionary in _map["portales"]:
		count += _place_run(zone, run)
	_save_scene(zone, ZONE_PATH)
	print("Portales colocados: %d módulos" % count)
	quit()


## Reescribe en su sitio los .res de los bloques con portal: las escenas ya apuntan a ellos.
func _update_meshes() -> void:
	for entry: Dictionary in _entries("manzana", 0):
		var block_name: String = entry["nombre"]
		if not BLOCK_OF_RUN.values().has(block_name):
			continue
		var origin: Vector3 = _vec(entry["origen"])
		var path: String = OUT + "meshes/" + block_name.to_lower()
		if entry["capa"] == "Blockout":
			ResourceSaver.save(_load_mesh(entry, origin, _facade), path + ".res", ResourceSaver.FLAG_COMPRESS)
			ResourceSaver.save(_load_shape(entry, origin), path + "_col.res", ResourceSaver.FLAG_COMPRESS)
		else:
			ResourceSaver.save(_load_mesh(entry, origin, _facade), path + "_detalles.res", ResourceSaver.FLAG_COMPRESS)


func _place_run(zone: Node3D, run: Dictionary) -> int:
	var block: Node3D = zone.get_node("Manzanas/" + str(BLOCK_OF_RUN[run["nombre"]])) as Node3D
	var parent: Node3D = _add(block.get_node("ArtRoot/Portales"), Node3D.new(), run["nombre"]) as Node3D
	# La fila sigue la pendiente de la calle: se inclina entera, sin escalones entre módulos.
	var right: Vector3 = _vec(run["x"]).normalized()
	var back: Vector3 = right.cross(Vector3.UP).normalized()
	var basis: Basis = Basis(right, back.cross(right), back)
	var pieces: Array = run["piezas"]
	parent.transform = Transform3D(basis, _vec(pieces[0]["p"]) - block.position)
	for index: int in pieces.size():
		var scene_name: String = pieces[index]["escena"]
		var label: String = "Esquina" if scene_name.contains("esquina") else "Tramo"
		var module: Node3D = _instance(parent, KIT + scene_name + ".glb", "%s%02d" % [label, index + 1])
		module.position = basis.inverse() * (_vec(pieces[index]["p"]) - _vec(pieces[0]["p"]))
	return pieces.size()
