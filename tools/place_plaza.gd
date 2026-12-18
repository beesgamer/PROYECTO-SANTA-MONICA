extends "res://tools/build_santa_monica.gd"
## Viste la Plaza Principal con el kit de build_plaza_santuario_kit.py, sin tocar el resto:
## Santuario, quiosco-fuente, fuentes, jardín, mobiliario, arbolado del Centro y la tienda de
## abarrotes dentro de los portales. Los sitios salen de tools/la_piedad/datos/plaza.json.
##    godot --headless --path . -s res://tools/place_plaza.gd
## Se puede repetir. Orden tras regenerar el mapa: build_santa_monica, place_portales, place_plaza.
## No crea luces exteriores: deja un Marker3D en cada farol (ArtRoot/PuntosDeLuz).

const KIT: String = "res://assets/models/architecture/"
const ZONE_PATH: String = OUT + "zone_01_centro.tscn"
const SHOP_PATH: String = OUT + "interiors/tienda_abarrotes.tscn"
const PLAZA_BLOCK: String = "Manzanas/Block_Centro_PlazaPrincipal"
const CHURCH_BLOCK: String = "Manzanas/Block_Centro_Santuario"
## Lado de la celda en que se agrupan las piezas repetidas (un MultiMesh por celda y tipo).
const CELL: float = 36.0
const LAMP_HEIGHT: float = 3.72
## Pieza del kit: distancia a la que pasa a su versión «Lejos» y distancia a la que desaparece.
const RANGES: Dictionary = {
	"Banca": Vector2(35.0, 95.0), "Farola": Vector2(40.0, 170.0), "Jardinera": Vector2(40.0, 130.0),
	"Laurel": Vector2(48.0, 230.0), "ArbolA": Vector2(45.0, 230.0), "ArbolB": Vector2(45.0, 230.0),
	"Palmera": Vector2(55.0, 230.0), "Rosal": Vector2(35.0, 80.0),
}
const PIECE_OF: Dictionary = {
	"banca": "Banca", "farola": "Farola", "jardinera": "Jardinera", "laurel": "Laurel", "palmera": "Palmera", "rosal": "Rosal", "arbol": "ArbolA",
}

var _plaza: Dictionary = {}
var _kit: Node3D


func _run() -> void:
	_map = JSON.parse_string(FileAccess.get_file_as_string(DATA + "mapa.json")) as Dictionary
	_plaza = JSON.parse_string(FileAccess.get_file_as_string(DATA + "plaza.json")) as Dictionary
	_kit = (load(KIT + "plaza_mobiliario_kit.glb") as PackedScene).instantiate() as Node3D
	_save_kit_meshes()
	_make_shop()
	var zone: Node3D = (load(ZONE_PATH) as PackedScene).instantiate(PackedScene.GEN_EDIT_STATE_MAIN) as Node3D
	_place_church(zone)
	_place_square(zone)
	_place_street_trees(zone)
	_place_shop(zone)
	_save_scene(zone, ZONE_PATH)
	_kit.free()
	print("Plaza Principal colocada")
	quit()


## Las mallas del kit pasan a .res propios: un MultiMesh no puede apuntar dentro de un .glb.
func _save_kit_meshes() -> void:
	for piece: String in RANGES:
		for suffix: String in ["", "Lejos"]:
			var source: MeshInstance3D = _kit.find_child(piece + suffix, true, false) as MeshInstance3D
			ResourceSaver.save(source.mesh.duplicate(), _mesh_path(piece + suffix), ResourceSaver.FLAG_COMPRESS)
		var body: Node = _kit.find_child(piece + "Colision", true, false)
		if body != null:
			var shape: CollisionShape3D = body.find_children("*", "CollisionShape3D", true, false)[0] as CollisionShape3D
			ResourceSaver.save(shape.shape.duplicate(), _mesh_path(piece + "_col"), ResourceSaver.FLAG_COMPRESS)


func _mesh_path(piece: String) -> String:
	return OUT + "meshes/plaza_" + piece.to_snake_case() + ".res"


func _clear(parent: Node) -> void:
	for child: Node in parent.get_children():
		parent.remove_child(child)
		child.free()


func _place_church(zone: Node3D) -> void:
	var block: Node3D = zone.get_node(CHURCH_BLOCK) as Node3D
	_clear(_art(block))
	# La colisión (muros, atrio y rampas de la escalinata) viene en el .glb como -colonly.
	if block.has_node("Collision"):
		var old: Node = block.get_node("Collision")
		block.remove_child(old)
		old.free()
	var data: Dictionary = _plaza["santuario"]
	var church: Node3D = _instance(_art(block), KIT + "santuario_la_piedad.glb", "Santuario")
	church.position = _vec(data["p"]) - block.position
	church.rotation.y = float(data["yaw"])


func _place_square(zone: Node3D) -> void:
	var block: Node3D = zone.get_node(PLAZA_BLOCK) as Node3D
	var art: Node3D = _art(block)
	_clear(art)
	_clear(_body(block))
	var garden: Node3D = _instance(art, KIT + "plaza_jardin.glb", "Jardin")
	garden.position = _vec(_plaza["origen"]) - block.position
	var kiosk: Node3D = _instance(art, KIT + "plaza_kiosco_fuente.glb", "KioscoFuente")
	kiosk.position = _vec(_plaza["quiosco"]) - block.position
	kiosk.rotation.y = float(_plaza["quiosco"][3])
	var fountains: Node3D = _add(art, Node3D.new(), "Fuentes") as Node3D
	for entry: Array in _plaza["fuentes"]:
		var file: String = "plaza_" + str(entry[0]).replace("fuente_", "fuentes_")
		var fountain: Node3D = _instance(fountains, KIT + file + ".glb", "Fuente%d" % (fountains.get_child_count() + 1))
		fountain.position = Vector3(entry[1], entry[2], entry[3]) - block.position
		fountain.scale = Vector3.ONE * float(entry[4])
	var placed: Dictionary = {}
	var lamps: Node3D = _add(art, Node3D.new(), "PuntosDeLuz") as Node3D
	for kind: String in PIECE_OF:
		var piece: String = PIECE_OF[kind]
		if not placed.has(piece):
			placed[piece] = [] as Array[Transform3D]
		for entry: Array in _plaza["muebles"][kind]:
			var size: float = float(entry[4]) if entry.size() > 4 else 1.0
			var at: Transform3D = Transform3D(Basis(Vector3.UP, float(entry[3])).scaled(Vector3.ONE * size), _vec(entry) - block.position)
			if kind == "arbol" and (placed[piece] as Array[Transform3D]).size() % 2 == 1:
				at = at.rotated_local(Vector3.UP, 2.0)  # dos vecinos no enseñan el mismo lado
			(placed[piece] as Array[Transform3D]).append(at)
			_place_piece_shape(_body(block), piece, at)
			if piece == "Farola":
				var lamp: Marker3D = Marker3D.new()
				lamp.gizmo_extents = 0.4
				lamp.transform = at.translated(Vector3.UP * LAMP_HEIGHT)
				_add(lamps, lamp, "Farola%02d" % (lamps.get_child_count() + 1))
	_scatter(_add(art, Node3D.new(), "Mobiliario") as Node3D, placed)


func _place_piece_shape(body: StaticBody3D, piece: String, at: Transform3D) -> void:
	if not ResourceLoader.exists(_mesh_path(piece + "_col")):
		return
	var shape: CollisionShape3D = CollisionShape3D.new()
	shape.shape = load(_mesh_path(piece + "_col")) as Shape3D
	shape.transform = at.orthonormalized()
	_add(body, shape, "%s%02d" % [piece, body.get_child_count() + 1])


## Un par de MultiMesh (cerca y lejos) por tipo y celda: un draw call cada uno.
func _scatter(parent: Node3D, placed: Dictionary) -> void:
	for piece: String in placed:
		var cells: Dictionary = {}
		for at: Transform3D in placed[piece]:
			var key: Vector2i = Vector2i(floori(at.origin.x / CELL), floori(at.origin.z / CELL))
			if not cells.has(key):
				cells[key] = [] as Array[Transform3D]
			(cells[key] as Array[Transform3D]).append(at)
		var limits: Vector2 = RANGES[piece]
		for key: Vector2i in cells:
			var group: Array[Transform3D] = cells[key]
			var center: Vector3 = Vector3.ZERO
			for at: Transform3D in group:
				center += at.origin / group.size()
			for suffix: String in ["", "Lejos"]:
				var multimesh: MultiMesh = MultiMesh.new()
				multimesh.transform_format = MultiMesh.TRANSFORM_3D
				multimesh.mesh = load(_mesh_path(piece + suffix)) as Mesh
				multimesh.instance_count = group.size()
				multimesh.buffer = _pack(group, center)
				var node: MultiMeshInstance3D = MultiMeshInstance3D.new()
				node.multimesh = multimesh
				node.position = center
				node.visibility_range_begin = 0.0 if suffix.is_empty() else limits.x
				node.visibility_range_end = limits.x if suffix.is_empty() else limits.y
				if not suffix.is_empty():
					node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF if piece in ["Banca", "Rosal"] else GeometryInstance3D.SHADOW_CASTING_SETTING_ON
				_add(parent, node, "%s%s_%d_%d" % [piece, suffix, key.x + 20, key.y + 20])


## Transformadas por filas. En modo headless solo se conservan escribiendo el buffer entero.
func _pack(group: Array[Transform3D], center: Vector3) -> PackedFloat32Array:
	var data: PackedFloat32Array = PackedFloat32Array()
	for at: Transform3D in group:
		var origin: Vector3 = at.origin - center
		for row: int in 3:
			data.append_array([at.basis.x[row], at.basis.y[row], at.basis.z[row], origin[row]])
	return data


## Los árboles de las calles del Centro: mismos sitios y la misma colisión de troncos.
func _place_street_trees(zone: Node3D) -> void:
	var art: Node3D = _art(zone.get_node("Arbolado") as Node3D)
	_clear(art)
	var placed: Dictionary = {"Laurel": [] as Array[Transform3D], "ArbolA": [] as Array[Transform3D], "ArbolB": [] as Array[Transform3D]}
	var index: int = 0
	for entry: Array in _plaza["arbolado"]:
		index += 1
		var is_pruned: bool = int(entry[5]) == 1
		var piece: String = "Laurel" if is_pruned else ("ArbolA" if index % 2 == 0 else "ArbolB")
		var size: float = float(entry[4]) * (0.95 if is_pruned else 0.85)
		(placed[piece] as Array[Transform3D]).append(Transform3D(Basis(Vector3.UP, float(entry[3])).scaled(Vector3.ONE * size), _vec(entry)))
	_scatter(art, placed)


## Interior Abierto 1: se entra andando por el local abierto del portal.
func _make_shop() -> void:
	var shop: Node3D = Node3D.new()
	shop.name = "TiendaAbarrotes"
	var art: Node3D = _add(shop, Node3D.new(), "ArtRoot") as Node3D
	_instance(art, KIT + "abarrotes_interior.glb", "Local")
	var zone: Node3D = _instance(shop, "res://world/interior_zone.tscn", "InteriorZone")
	zone.set(&"interior_name", "Tienda de Abarrotes")
	zone.set(&"zone_size", Vector3(8.6, 3.3, 5.0))
	zone.set(&"interior_view_distance", 80.0)
	# Una sola luz básica, centrada; LightB queda sin energía (InteriorZone la descarta).
	shop.set_editable_instance(zone, true)
	var main_light: OmniLight3D = zone.get_node("Lights/LightA") as OmniLight3D
	main_light.position = Vector3(0.0, 2.9, -0.4)
	(zone.get_node("Lights/LightB") as OmniLight3D).light_energy = 0.0
	var ammo: Node3D = _instance(shop, "res://world/shop_point.tscn", "CompraMunicion")
	ammo.position = Vector3(-1.75, 0.02, -0.35)
	var medkit: Node3D = _instance(shop, "res://world/shop_point.tscn", "CompraBotiquin")
	medkit.position = Vector3(1.75, 0.02, -0.35)
	medkit.set(&"item_type", "health")
	medkit.set(&"item_label", "BOTIQUÍN")
	medkit.set(&"amount", 50)
	_save_scene(shop, SHOP_PATH)


func _place_shop(zone: Node3D) -> void:
	var interiors: Node = zone.get_node("Interiores")
	if interiors.has_node("TiendaAbarrotes"):
		var old: Node = interiors.get_node("TiendaAbarrotes")
		interiors.remove_child(old)
		old.free()
	var place: Dictionary = _map["locales"][0]
	var shop: Node3D = _instance(interiors, SHOP_PATH, "TiendaAbarrotes")
	shop.position = _vec(place["p"])
	shop.rotation.y = float(place["yaw"])
