extends SceneTree
## Construye el mapa de Santa Mónica (La Piedad) a partir de datos reales.
##
## 1. tools/la_piedad/preparar_mapa.py convierte calles (OpenStreetMap), huellas de
##    edificios y relieve en geometría: tools/la_piedad/datos/mapa.json y mapa.bin.
## 2. Este script monta con ella las zonas, los interiores y el nivel maestro:
##    godot --headless --path . -s res://tools/build_santa_monica.gd -- --force
##
## SOBRESCRIBE las escenas de world/santa_monica/ y levels/santa_monica_alpha.tscn: no lo
## ejecutes si ya sustituiste bloques por modelos .glb.

const CityMesh: GDScript = preload("res://tools/city_mesh.gd")

const OUT: String = "res://world/santa_monica/"
const LEVEL_PATH: String = "res://levels/santa_monica_alpha.tscn"
const MATERIALS: String = "res://assets/materials/world/"
const DATA: String = "res://tools/la_piedad/datos/"
const BLENDER_REFERENCE: String = "res://tools/la_piedad/referencia_blender/"
const ZONE_FILES: Array[String] = ["zone_01_centro", "zone_02_cuestas", "zone_03_ribera_puente"]
const ZONE_NAMES: Array[String] = ["Zone01Centro", "Zone02Cuestas", "Zone03RiberaPuente"]
## Floats por vértice en mapa.bin: posición y color.
const STRIDE: int = 6
const FLOOR: float = 3.4
const WALL_TOP: float = 40.0
const WALL_BOTTOM: float = -6.0

const FACADES: Array[Color] = [
	Color(0.87, 0.82, 0.73), Color(0.8, 0.68, 0.55), Color(0.84, 0.76, 0.62),
	Color(0.74, 0.71, 0.67), Color(0.78, 0.61, 0.51), Color(0.9, 0.87, 0.81),
]
const ROOFS: Array[Color] = [Color(0.55, 0.36, 0.28), Color(0.5, 0.48, 0.45), Color(0.6, 0.42, 0.33)]
const GLASS: Color = Color(0.17, 0.2, 0.24)
const WOOD: Color = Color(0.42, 0.29, 0.19)

var _asphalt: StandardMaterial3D
var _paving: StandardMaterial3D
var _earth: StandardMaterial3D
var _water: Material
var _facade: Material
var _map: Dictionary = {}
var _vertices: PackedFloat32Array = PackedFloat32Array()


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	if FileAccess.file_exists(OUT + "zone_01_centro.tscn") and not OS.get_cmdline_user_args().has("--force"):
		printerr("Las zonas ya existen. Añade `-- --force` para sobrescribirlas.")
		quit(1)
		return
	_map = JSON.parse_string(FileAccess.get_file_as_string(DATA + "mapa.json")) as Dictionary
	_vertices = FileAccess.get_file_as_bytes(DATA + "mapa.bin").to_float32_array()
	for folder: String in [OUT + "meshes", OUT + "interiors", MATERIALS, BLENDER_REFERENCE]:
		DirAccess.make_dir_recursive_absolute(folder)
	for old: String in DirAccess.get_files_at(OUT + "meshes"):
		DirAccess.remove_absolute(OUT + "meshes/" + old)
	_build_materials()
	_build_shop()
	_build_safe_house()
	_build_workshop()
	for zone: int in ZONE_FILES.size():
		_build_zone(zone)
	_build_level()
	print("Mapa construido: %d mallas, %d manzanas" % [(_map["mallas"] as Array).size(), (_map["manzanas"] as Array).size()])
	quit()


# ====================================================================================
# Lectura de mapa.bin
# ====================================================================================

func _vec(values: Array) -> Vector3:
	return Vector3(values[0], values[1], values[2])


func _load_mesh(entry: Dictionary, origin: Vector3, material: Material) -> ArrayMesh:
	var tool: SurfaceTool = SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	tool.set_smooth_group(-1)
	var from: int = int(entry["desde"]) * STRIDE
	for index: int in int(entry["vertices"]):
		var at: int = from + index * STRIDE
		tool.set_color(Color(_vertices[at + 3], _vertices[at + 4], _vertices[at + 5]))
		tool.add_vertex(Vector3(_vertices[at], _vertices[at + 1], _vertices[at + 2]) - origin)
	tool.generate_normals()
	tool.index()
	tool.set_material(material)
	return tool.commit()


func _load_shape(entry: Dictionary, origin: Vector3) -> ConcavePolygonShape3D:
	var faces: PackedVector3Array = PackedVector3Array()
	var from: int = int(entry["desde"]) * STRIDE
	for index: int in int(entry["vertices"]):
		var at: int = from + index * STRIDE
		faces.append(Vector3(_vertices[at], _vertices[at + 1], _vertices[at + 2]) - origin)
	var shape: ConcavePolygonShape3D = ConcavePolygonShape3D.new()
	shape.set_faces(faces)
	return shape


func _place_mesh(parent: Node3D, entry: Dictionary, node_name: String, file: String, origin: Vector3, material: Material, view_end: float, casts_shadow: bool) -> void:
	var path: String = OUT + "meshes/" + file + ".res"
	ResourceSaver.save(_load_mesh(entry, origin, material), path, ResourceSaver.FLAG_COMPRESS)
	var node: MeshInstance3D = MeshInstance3D.new()
	node.mesh = load(path) as Mesh
	node.visibility_range_end = view_end
	if not casts_shadow:
		node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_add(parent, node, node_name)


func _place_shape(body: StaticBody3D, entry: Dictionary, node_name: String, file: String, origin: Vector3) -> void:
	var path: String = OUT + "meshes/" + file + "_col.res"
	ResourceSaver.save(_load_shape(entry, origin), path, ResourceSaver.FLAG_COMPRESS)
	var shape: CollisionShape3D = CollisionShape3D.new()
	shape.shape = load(path) as Shape3D
	_add(body, shape, node_name)


func _entries(kind: String, zone: int = -1) -> Array[Dictionary]:
	var found: Array[Dictionary] = []
	for entry: Dictionary in _map["mallas"]:
		if entry["tipo"] == kind and (zone < 0 or int(entry["zona"]) == zone):
			found.append(entry)
	return found


# ====================================================================================
# Zonas
# ====================================================================================

func _build_zone(index: int) -> void:
	var zone: Node3D = Node3D.new()
	zone.name = ZONE_NAMES[index]
	var prefix: String = ["centro", "cuestas", "ribera"][index]
	_build_ground(zone, index, prefix)
	_build_blocks(zone, index, prefix)
	_build_trees(zone, index, prefix)
	if index == 2:
		_build_river(zone)
		_build_bridges(zone)
	var interiors: Node3D = _add(zone, Node3D.new(), "Interiores") as Node3D
	for place: Dictionary in _map["locales"]:
		if int(place["zona"]) == index:
			var interior: Node3D = _instance(interiors, OUT + "interiors/%s.tscn" % place["escena"], place["nombre"])
			interior.position = _vec(place["p"])
			interior.rotation.y = place["yaw"]
	_save_scene(zone, OUT + ZONE_FILES[index] + ".tscn")


## Suelo/ArtRoot lleva las mallas por trozos de 120 m (para el descarte por cámara) y
## Suelo/Colision* la colisión, independiente del arte.
func _build_ground(zone: Node3D, index: int, prefix: String) -> void:
	var ground: Node3D = _add(zone, Node3D.new(), "Suelo") as Node3D
	var art: Node3D = _add(ground, Node3D.new(), "ArtRoot") as Node3D
	var materials: Dictionary = {"Asfalto": _asphalt, "Banquetas": _paving, "Tierra": _earth}
	var body_names: Dictionary = {"Asfalto": "ColisionCalles", "Banquetas": "ColisionBanquetas", "Tierra": "ColisionTierra"}
	var bodies: Dictionary = {}
	for entry: Dictionary in _entries("suelo", index):
		var layer: String = entry["capa"]
		var piece: String = "%s_%s" % [layer, entry["trozo"]]
		var file: String = "%s_%s" % [prefix, piece.to_lower()]
		_place_mesh(art, entry, piece, file, Vector3.ZERO, materials[layer], 0.0, false)
		if not bodies.has(layer):
			bodies[layer] = _add(ground, StaticBody3D.new(), body_names[layer])
		_place_shape(bodies[layer] as StaticBody3D, entry, piece, file, Vector3.ZERO)
	for entry: Dictionary in _entries("pintura", index):
		_place_mesh(art, entry, "PinturaVial", prefix + "_pintura", Vector3.ZERO, _facade, 120.0, false)


func _build_blocks(zone: Node3D, index: int, prefix: String) -> void:
	var blocks: Node3D = _add(zone, Node3D.new(), "Manzanas") as Node3D
	for entry: Dictionary in _entries("manzana", index):
		var block_name: String = entry["nombre"]
		var origin: Vector3 = _vec(entry["origen"])
		if not blocks.has_node(block_name):
			_container(blocks, block_name, origin)
		var container: Node3D = blocks.get_node(block_name) as Node3D
		var layer: String = entry["capa"]
		var file: String = block_name.to_lower() + ("" if layer == "Blockout" else "_detalles")
		# Los detalles de los monumentos (cúpula, setos, quiosco) se ven desde lejos.
		var view_end: float = 0.0 if layer == "Blockout" or entry.has("especial") else 110.0
		_place_mesh(_art(container), entry, layer, file, origin, _facade, view_end, layer == "Blockout" or entry.has("especial"))
		if layer == "Blockout":
			_place_shape(_body(container), entry, "Shape", file, origin)
	for entry: Dictionary in _entries("rampa", index):
		var stairs_name: String = entry["nombre"]
		_place_shape(_body(blocks.get_node(stairs_name) as Node3D), entry, "Rampas", stairs_name.to_lower() + "_rampas", _vec(entry["origen"]))
	for container: Node in blocks.get_children():
		_export_reference(container as Node3D)
	for entry: Dictionary in _entries("fondo", index):
		_place_mesh(blocks, entry, "FondoInaccesible", prefix + "_fondo", Vector3.ZERO, _facade, 0.0, false)


## Copia del bloque en .glb, con su mismo origen, para modelar encima en Blender.
func _export_reference(container: Node3D) -> void:
	var root_node: Node3D = Node3D.new()
	root_node.name = container.name + "_ref"
	for source: Node in _art(container).get_children():
		var copy: MeshInstance3D = MeshInstance3D.new()
		copy.mesh = (source as MeshInstance3D).mesh
		_add(root_node, copy, source.name)
	var document: GLTFDocument = GLTFDocument.new()
	var state: GLTFState = GLTFState.new()
	if document.append_from_scene(root_node, state) == OK:
		document.write_to_filesystem(state, ProjectSettings.globalize_path(BLENDER_REFERENCE + container.name + ".glb"))
	root_node.free()


func _build_trees(zone: Node3D, index: int, prefix: String) -> void:
	var trees: Node3D = _container(zone, "Arbolado", Vector3.ZERO)
	for entry: Dictionary in _entries("arboles", index):
		_place_mesh(_art(trees), entry, "Arboles_" + str(entry["trozo"]), "%s_arboles_%s" % [prefix, entry["trozo"]], Vector3.ZERO, _facade, 220.0, true)
	for entry: Dictionary in _entries("troncos", index):
		_place_shape(_body(trees), entry, "Troncos_" + str(entry["trozo"]), "%s_troncos_%s" % [prefix, entry["trozo"]], Vector3.ZERO)


func _build_river(zone: Node3D) -> void:
	var river: Node3D = _add(zone, Node3D.new(), "RioLerma") as Node3D
	var art: Node3D = _add(river, Node3D.new(), "ArtRoot") as Node3D
	for entry: Dictionary in _entries("rio"):
		_place_mesh(art, entry, "Agua", "rio_agua", Vector3.ZERO, _water, 0.0, false)


## <Puente>/ArtRoot (Calzada, Pretiles, Arcos), Collision (pilas, arcos y núcleo de los
## pretiles) y ColisionCalzada (calzada y banquetas, independiente del arte).
func _build_bridges(zone: Node3D) -> void:
	for info: Dictionary in _map["puentes"]:
		var bridge_name: String = info["nombre"]
		var container: Node3D = null
		var surface: StaticBody3D = StaticBody3D.new()
		for entry: Dictionary in _entries("puente"):
			if entry["nombre"] != bridge_name:
				continue
			var origin: Vector3 = _vec(entry["origen"])
			if container == null:
				container = _container(zone, bridge_name, origin)
				_add(container, surface, "ColisionCalzada")
			var layer: String = entry["capa"]
			var file: String = "%s_%s" % [bridge_name.to_lower(), layer.to_lower()]
			_place_mesh(_art(container), entry, layer, file, origin, _asphalt if layer == "Calzada" else _facade, 0.0, layer != "Calzada")
			var is_support: bool = layer == "Arcos" or layer == "Pilas"
			_place_shape(_body(container) if is_support else surface, entry, layer, file, origin)
		for rail: Array in info["pretiles"]:
			for step: int in rail.size() - 1:
				var from: Vector3 = _vec(rail[step])
				var to: Vector3 = _vec(rail[step + 1])
				var box: BoxShape3D = BoxShape3D.new()
				box.size = Vector3(0.28, 1.0, from.distance_to(to))
				var shape: CollisionShape3D = CollisionShape3D.new()
				shape.shape = box
				var middle: Vector3 = (from + to) * 0.5 + Vector3.UP * 0.48
				shape.transform = Transform3D(Basis.looking_at(to - from), middle - container.position)
				_add(_body(container), shape, "Pretil%02d" % (_body(container).get_child_count() + 1))
	_export_reference(zone.get_node("PuenteCabadas") as Node3D)
	_export_reference(zone.get_node("PuentePadreHidalgo") as Node3D)


## Muro invisible en el borde del área jugable y barreras donde corta una calle.
func _build_limits(level: Node3D) -> void:
	var limits: Node3D = _container(level, "LimitesDelMapa", Vector3.ZERO)
	for entry: Dictionary in _entries("barreras"):
		_place_mesh(_art(limits), entry, "Barreras", "limites_barreras", Vector3.ZERO, _facade, 160.0, true)
	for segment: Array in _map["limites"]:
		var from: Vector3 = Vector3(segment[0], 0.0, segment[1])
		var to: Vector3 = Vector3(segment[2], 0.0, segment[3])
		if from.distance_to(to) < 0.05:
			continue
		var box: BoxShape3D = BoxShape3D.new()
		box.size = Vector3(1.0, WALL_TOP - WALL_BOTTOM, from.distance_to(to) + 1.0)
		var shape: CollisionShape3D = CollisionShape3D.new()
		shape.shape = box
		shape.transform = Transform3D(Basis.looking_at(to - from), (from + to) * 0.5 + Vector3.UP * (WALL_TOP + WALL_BOTTOM) * 0.5)
		_add(_body(limits), shape, "Muro%02d" % (_body(limits).get_child_count() + 1))


func _graph_points(graph: Dictionary) -> PackedVector3Array:
	var points: PackedVector3Array = PackedVector3Array()
	for point: Array in graph["puntos"]:
		points.append(_vec(point))
	return points


## Circuito de tráfico: una vuelta real que respeta el sentido de cada calle.
func _build_circuit() -> Curve3D:
	var curve: Curve3D = Curve3D.new()
	curve.bake_interval = 0.5
	for point: Array in _map["circuito"]:
		curve.add_point(_vec(point))
	curve.add_point(_vec(_map["circuito"][0]))
	return curve


func _spot(spot_name: String) -> Transform3D:
	var spot: Dictionary = _map["puntos"][spot_name]
	return Transform3D(Basis(Vector3.UP, float(spot["yaw"])), _vec(spot["p"]))


# ====================================================================================
# Utilidades
# ====================================================================================

func _v(x: float, y: float, z: float) -> Vector3:
	return Vector3(x, y, z)


func _add(parent: Node, child: Node, child_name: String) -> Node:
	child.name = child_name
	parent.add_child(child)
	return child


func _instance(parent: Node, path: String, child_name: String) -> Node3D:
	var node: Node3D = (load(path) as PackedScene).instantiate(PackedScene.GEN_EDIT_STATE_INSTANCE) as Node3D
	_add(parent, node, child_name)
	return node


func _save_scene(root_node: Node, path: String) -> void:
	_set_owner(root_node, root_node)
	var packed: PackedScene = PackedScene.new()
	var error: Error = packed.pack(root_node)
	if error == OK:
		# Conserva el UID si la escena ya existía (p. ej. como escena principal).
		var uid: int = ResourceLoader.get_resource_uid(path) if ResourceLoader.exists(path) else ResourceUID.INVALID_ID
		error = ResourceSaver.save(packed, path)
		if uid != ResourceUID.INVALID_ID:
			ResourceSaver.set_uid(path, uid)
	if error != OK:
		printerr("No se pudo guardar ", path, ": ", error_string(error))
	root_node.free()


## Los hijos de una escena instanciada pertenecen a esa escena: no se tocan.
func _set_owner(node: Node, owner_node: Node) -> void:
	for child: Node in node.get_children():
		child.owner = owner_node
		if child.scene_file_path.is_empty():
			_set_owner(child, owner_node)


func _mesh_node(parent: Node3D, mesh: CityMesh, node_name: String, file: String, origin: Vector3, material: Material, view_end: float, casts_shadow: bool) -> void:
	if mesh.is_empty():
		return
	var path: String = OUT + "meshes/" + file + ".res"
	ResourceSaver.save(mesh.commit(origin, material), path, ResourceSaver.FLAG_COMPRESS)
	var node: MeshInstance3D = MeshInstance3D.new()
	node.mesh = load(path) as Mesh
	node.visibility_range_end = view_end
	if not casts_shadow:
		node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_add(parent, node, node_name)


## Caja de colisión con esquinas globales, en un cuerpo cuyo origen global es `origin`.
func _solid(body: StaticBody3D, low: Vector3, high: Vector3, origin: Vector3) -> void:
	var box: BoxShape3D = BoxShape3D.new()
	box.size = high - low
	var shape: CollisionShape3D = CollisionShape3D.new()
	shape.shape = box
	shape.position = (low + high) * 0.5 - origin
	_add(body, shape, "Shape%02d" % (body.get_child_count() + 1))


## Caja visible y sólida a la vez.
func _block_box(mesh: CityMesh, body: StaticBody3D, low: Vector3, high: Vector3, origin: Vector3, color: Color, roof: Color = Color.TRANSPARENT, with_bottom: bool = false) -> void:
	mesh.box(low, high, color, roof, with_bottom)
	_solid(body, low, high, origin)


## Contenedor Model-Ready: <nombre>/ArtRoot (arte) + <nombre>/Collision (independiente).
func _container(parent: Node3D, container_name: String, origin: Vector3) -> Node3D:
	var node: Node3D = Node3D.new()
	node.position = origin
	_add(parent, node, container_name)
	_add(node, Node3D.new(), "ArtRoot")
	_add(node, StaticBody3D.new(), "Collision")
	return node


func _art(container: Node3D) -> Node3D:
	return container.get_node("ArtRoot") as Node3D


func _body(container: Node3D) -> StaticBody3D:
	return container.get_node("Collision") as StaticBody3D


func _material(file: String, color: Color, roughness: float) -> StandardMaterial3D:
	var material: StandardMaterial3D = StandardMaterial3D.new()
	material.albedo_color = color
	material.roughness = roughness
	# Igual en los 5: una sola variante de shader, y los bloques tiñen por vértice.
	material.vertex_color_use_as_albedo = true
	material.vertex_color_is_srgb = true
	ResourceSaver.save(material, MATERIALS + file + ".tres")
	return load(MATERIALS + file + ".tres") as StandardMaterial3D


func _build_materials() -> void:
	_asphalt = _material("asfalto", Color(0.2, 0.2, 0.215), 0.95)
	_paving = _material("cantera_banqueta", Color(0.66, 0.61, 0.56), 0.9)
	_earth = _material("tierra_ribera", Color(0.42, 0.37, 0.26), 1.0)
	# agua_lerma.tres es un ShaderMaterial hecho a mano (assets/materials/world/agua.gdshader): no se sobrescribe.
	_water = load(MATERIALS + "agua_lerma.tres") as Material
	_facade = _material("fachada_neutra", Color.WHITE, 0.9)


## Punto de la fachada a `ratio` de su ancho, separado `gap` de la pared.
func _front_point(lot: Rect2, front: Vector2, ratio: float, gap: float) -> Vector2:
	if front.x != 0.0:
		return Vector2(lot.end.x + gap if front.x > 0.0 else lot.position.x - gap, lerpf(lot.position.y, lot.end.y, ratio))
	return Vector2(lerpf(lot.position.x, lot.end.x, ratio), lot.end.y + gap if front.y > 0.0 else lot.position.y - gap)


func _opening(mesh: CityMesh, lot: Rect2, front: Vector2, ratio: float, width: float, y0: float, y1: float, color: Color) -> void:
	var total: float = lot.size.x if front.x == 0.0 else lot.size.y
	var a: Vector2 = _front_point(lot, front, ratio - width * 0.5 / total, 0.04)
	var b: Vector2 = _front_point(lot, front, ratio + width * 0.5 / total, 0.04)
	mesh.quad(_v(a.x, y0, a.y), _v(b.x, y0, b.y), _v(b.x, y1, b.y), _v(a.x, y1, a.y), _v(front.x, 0.0, front.y), color)


func _shell(interior: Node3D, mesh: CityMesh, size: Vector3, door: Vector2, upper: float, color: Color) -> void:
	var body: StaticBody3D = _body(interior)
	var half_x: float = size.x * 0.5
	var half_z: float = size.z * 0.5
	var wall: float = 0.25
	var top: float = size.y
	var low: float = -0.3
	var half_door: float = door.x * 0.5
	_block_box(mesh, body, _v(-half_x, low, -half_z), _v(-half_door, top, -half_z + wall), Vector3.ZERO, color)
	_block_box(mesh, body, _v(half_door, low, -half_z), _v(half_x, top, -half_z + wall), Vector3.ZERO, color)
	_block_box(mesh, body, _v(-half_door, door.y, -half_z), _v(half_door, top, -half_z + wall), Vector3.ZERO, color, Color.TRANSPARENT, true)
	_block_box(mesh, body, _v(-half_x, low, half_z - wall), _v(half_x, top, half_z), Vector3.ZERO, color)
	_block_box(mesh, body, _v(-half_x, low, -half_z + wall), _v(-half_x + wall, top, half_z - wall), Vector3.ZERO, color)
	_block_box(mesh, body, _v(half_x - wall, low, -half_z + wall), _v(half_x, top, half_z - wall), Vector3.ZERO, color)
	_block_box(mesh, body, _v(-half_x, top, -half_z), _v(half_x, top + 0.2 + upper, half_z), Vector3.ZERO, color, ROOFS[0], true)
	# Piso: 1 cm sobre la banqueta, solo visual (camina sobre la losa de la manzana).
	mesh.quad(_v(-half_x + wall, 0.012, -half_z), _v(half_x - wall, 0.012, -half_z), _v(half_x - wall, 0.012, half_z - wall), _v(-half_x + wall, 0.012, half_z - wall), Vector3.UP, Color(0.62, 0.58, 0.53))


func _interior(scene_name: String) -> Node3D:
	var interior: Node3D = Node3D.new()
	interior.name = scene_name
	_add(interior, Node3D.new(), "ArtRoot")
	_add(interior, StaticBody3D.new(), "Collision")
	return interior


func _finish_interior(interior: Node3D, mesh: CityMesh, props: CityMesh, file: String, size: Vector3, title: String, sign_text: String, view_distance: float) -> Node3D:
	_mesh_node(_art(interior), mesh, "Blockout", file, Vector3.ZERO, _facade, 0.0, true)
	_mesh_node(_art(interior), props, "Mobiliario", file + "_muebles", Vector3.ZERO, _facade, 60.0, false)
	var sign: Label3D = Label3D.new()
	sign.text = sign_text
	sign.font_size = 96
	sign.outline_size = 18
	sign.position = _v(0.0, size.y - 0.45, -size.z * 0.5 - 0.06)
	sign.rotation.y = PI
	sign.visibility_range_end = 70.0
	_add(_art(interior), sign, "Letrero")
	var zone: Node3D = _instance(interior, "res://world/interior_zone.tscn", "InteriorZone")
	zone.set(&"interior_name", title)
	zone.set(&"zone_size", _v(size.x - 0.6, size.y, size.z - 0.6))
	zone.set(&"interior_view_distance", view_distance)
	return zone


func _build_shop() -> void:
	var interior: Node3D = _interior("TiendaAbarrotes")
	var mesh: CityMesh = CityMesh.new()
	var props: CityMesh = CityMesh.new()
	var body: StaticBody3D = _body(interior)
	var size: Vector3 = _v(12.0, 3.4, 10.0)
	_shell(interior, mesh, size, Vector2(2.4, 2.5), FLOOR, FACADES[2])
	var facade: Rect2 = Rect2(-6.0, -5.0, 12.0, 10.0)
	_opening(mesh, facade, Vector2(0.0, -1.0), 0.2, 2.6, 0.8, 2.4, GLASS)
	_opening(mesh, facade, Vector2(0.0, -1.0), 0.8, 2.6, 0.8, 2.4, GLASS)
	for ratio: float in [0.2, 0.5, 0.8]:
		_opening(mesh, facade, Vector2(0.0, -1.0), ratio, 1.1, 4.7, 6.2, GLASS)
	_block_box(props, body, _v(-4.5, 0.0, 2.6), _v(4.5, 1.05, 3.3), Vector3.ZERO, WOOD)
	_block_box(props, body, _v(-5.2, 0.0, 4.2), _v(5.2, 2.2, 4.7), Vector3.ZERO, WOOD.lightened(0.15))
	_block_box(props, body, _v(-5.7, 0.0, -3.6), _v(-5.1, 1.8, 1.6), Vector3.ZERO, FACADES[3])
	_block_box(props, body, _v(5.1, 0.0, -3.6), _v(5.7, 1.8, 1.6), Vector3.ZERO, FACADES[3])
	_finish_interior(interior, mesh, props, "interior_tienda", size, "Tienda de Abarrotes", "ABARROTES", 80.0)
	var ammo: Node3D = _instance(interior, "res://world/shop_point.tscn", "CompraMunicion")
	ammo.position = _v(-2.4, 0.02, 1.2)
	var kit: Node3D = _instance(interior, "res://world/shop_point.tscn", "CompraBotiquin")
	kit.position = _v(2.4, 0.02, 1.2)
	kit.set(&"item_type", "health")
	kit.set(&"item_label", "BOTIQUÍN")
	kit.set(&"amount", 50)
	_save_scene(interior, OUT + "interiors/tienda_abarrotes.tscn")


func _build_safe_house() -> void:
	var interior: Node3D = _interior("CasaSegura")
	var mesh: CityMesh = CityMesh.new()
	var props: CityMesh = CityMesh.new()
	var body: StaticBody3D = _body(interior)
	var size: Vector3 = _v(10.0, 3.2, 9.0)
	_shell(interior, mesh, size, Vector2(1.6, 2.4), FLOOR, FACADES[4])
	var facade: Rect2 = Rect2(-5.0, -4.5, 10.0, 9.0)
	for ratio: float in [0.2, 0.8]:
		_opening(mesh, facade, Vector2(0.0, -1.0), ratio, 1.3, 1.0, 2.3, GLASS)
		_opening(mesh, facade, Vector2(0.0, -1.0), ratio, 1.1, 4.4, 5.9, GLASS)
	_block_box(props, body, _v(2.6, 0.0, 1.6), _v(4.6, 0.55, 4.1), Vector3.ZERO, Color(0.35, 0.45, 0.6))
	_block_box(props, body, _v(-4.6, 0.0, -0.6), _v(-3.7, 0.75, 2.2), Vector3.ZERO, Color(0.5, 0.3, 0.25))
	_block_box(props, body, _v(-2.2, 0.0, 3.4), _v(1.4, 0.95, 4.1), Vector3.ZERO, WOOD)
	_finish_interior(interior, mesh, props, "interior_casa", size, "Casa Segura", "CASA SEGURA", 80.0)
	var save: Node3D = _instance(interior, "res://world/save_point.tscn", "PuntoDeGuardado")
	save.position = _v(1.2, 0.02, 0.6)
	_save_scene(interior, OUT + "interiors/casa_segura.tscn")


func _build_workshop() -> void:
	var interior: Node3D = _interior("TallerMecanico")
	var mesh: CityMesh = CityMesh.new()
	var props: CityMesh = CityMesh.new()
	var body: StaticBody3D = _body(interior)
	var size: Vector3 = _v(14.0, 5.0, 11.0)
	_shell(interior, mesh, size, Vector2(5.0, 4.0), 0.0, FACADES[3])
	_block_box(props, body, _v(-6.5, 0.0, 4.2), _v(-2.0, 0.95, 5.0), Vector3.ZERO, WOOD)
	_block_box(props, body, _v(5.6, 0.0, 0.0), _v(6.6, 2.0, 4.6), Vector3.ZERO, Color(0.6, 0.2, 0.15))
	for index: int in 3:
		props.prism(_v(-5.9, index * 0.26, -3.6), 0.42, 0.42, 0.24, 10, Color(0.1, 0.1, 0.1))
	_solid(body, _v(-6.3, 0.0, -4.0), _v(-5.5, 0.8, -3.2), Vector3.ZERO)
	var zone: Node3D = _finish_interior(interior, mesh, props, "interior_taller", size, "Taller Mecánico", "TALLER", 150.0)
	zone.set(&"include_vehicles", true)
	var repair: Node3D = _instance(interior, "res://world/repair_point.tscn", "PuntoDeReparacion")
	repair.position = _v(0.0, 0.02, 0.6)
	_save_scene(interior, OUT + "interiors/taller_mecanico.tscn")


func _scripted(parent: Node, node: Node, node_name: String, script_path: String) -> Node:
	node.set_script(load(script_path))
	return _add(parent, node, node_name)


func _instance_any(parent: Node, path: String, node_name: String) -> void:
	_add(parent, (load(path) as PackedScene).instantiate(PackedScene.GEN_EDIT_STATE_INSTANCE), node_name)


func _build_level() -> void:
	var level: Node3D = Node3D.new()
	level.name = "SantaMonicaAlpha"
	var sky_material: ProceduralSkyMaterial = ProceduralSkyMaterial.new()
	var sky: Sky = Sky.new()
	sky.sky_material = sky_material
	sky.radiance_size = Sky.RADIANCE_SIZE_256
	sky.process_mode = Sky.PROCESS_MODE_REALTIME
	var environment: Environment = Environment.new()
	environment.background_mode = Environment.BG_SKY
	environment.sky = sky
	environment.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	# Un poco de azul fijo en el ambiente: de día no se nota y de noche evita el negro total.
	environment.ambient_light_sky_contribution = 0.9
	environment.ambient_light_color = Color(0.3, 0.36, 0.52)
	environment.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
	environment.tonemap_mode = Environment.TONE_MAPPER_AGX
	environment.tonemap_exposure = 1.5
	environment.tonemap_agx_contrast = 1.2
	environment.ssr_enabled = true
	environment.ssr_max_steps = 48
	environment.ssr_fade_in = 0.3
	environment.ssr_fade_out = 4.0
	environment.ssr_depth_tolerance = 0.3
	environment.ssao_enabled = true
	environment.ssao_radius = 0.9
	environment.ssao_intensity = 1.6
	environment.ssao_power = 1.3
	environment.ssao_light_affect = 0.1
	environment.sdfgi_enabled = true
	environment.sdfgi_bounce_feedback = 0.8
	environment.sdfgi_y_scale = Environment.SDFGI_Y_SCALE_75_PERCENT
	environment.glow_enabled = true
	environment.glow_intensity = 0.25
	environment.glow_hdr_threshold = 1.4
	# Neblina por distancia: tapa el corte de la cámara a 300 m. Toma el color del cielo.
	environment.fog_enabled = true
	environment.fog_mode = Environment.FOG_MODE_DEPTH
	environment.fog_density = 1.0
	environment.fog_depth_begin = 130.0
	environment.fog_depth_end = 300.0
	environment.fog_depth_curve = 1.6
	environment.fog_aerial_perspective = 1.0
	environment.fog_sky_affect = 0.0
	var world: WorldEnvironment = WorldEnvironment.new()
	world.environment = environment
	_add(level, world, "WorldEnvironment")
	var sun: DirectionalLight3D = DirectionalLight3D.new()
	sun.rotation_degrees = _v(-42.0, 35.0, 0.0)
	sun.shadow_enabled = true
	sun.light_angular_distance = 0.5
	sun.shadow_blur = 1.2
	sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS
	sun.directional_shadow_split_1 = 0.08
	sun.directional_shadow_split_2 = 0.22
	sun.directional_shadow_split_3 = 0.5
	sun.directional_shadow_blend_splits = true
	sun.directional_shadow_fade_start = 0.9
	sun.directional_shadow_max_distance = 140.0
	_add(level, sun, "DirectionalLight3D")
	var cycle: Node = _scripted(level, Node.new(), "DayNightCycle", "res://core/day_night_cycle.gd")
	cycle.set(&"sun", sun)
	cycle.set(&"world_environment", world)
	# Entre fachadas casi todo queda a la sombra de la luna: más luz ambiental que en la arena.
	cycle.set(&"night_ambient_energy", 9.0)
	cycle.set(&"sun_energy", 2.0)
	cycle.set(&"moon_energy", 0.7)
	cycle.set(&"day_gi_energy", 1.5)
	cycle.set(&"night_gi_energy", 5.0)

	_instance(level, OUT + "zone_01_centro.tscn", "Zone01Centro")
	_instance(level, OUT + "zone_02_cuestas.tscn", "Zone02Cuestas")
	_instance(level, OUT + "zone_03_ribera_puente.tscn", "Zone03RiberaPuente")

	_build_limits(level)

	var safe: Marker3D = Marker3D.new()
	safe.transform = _spot("jugador")
	var player: Node3D = _instance(level, "res://entities/player/player.tscn", "Player")
	player.position = safe.position
	_add(level, safe, "SafePoint")
	player.set(&"safe_point", safe)
	var sedan: Node3D = _instance(level, "res://entities/vehicles/sedan_base.tscn", "SedanBase")
	# Estacionado en Pedro Chavolla, junto a la punta de la plaza.
	sedan.transform = _spot("sedan")

	var pickups: Node3D = _add(level, Node3D.new(), "Pickups") as Node3D
	var spots: Array[Dictionary] = [
		{"type": "health", "amount": 25, "at": "salud"},
		{"type": "ammo", "amount": 30, "at": "municion1"},
		{"type": "money", "amount": 50, "at": "dinero"},
		{"type": "ammo", "amount": 30, "at": "municion2"},
	]
	for index: int in spots.size():
		var pickup: Node3D = _instance(pickups, "res://entities/pickups/pickup_item.tscn", "Pickup%d" % (index + 1))
		pickup.transform = _spot(spots[index]["at"])
		pickup.set(&"pickup_type", spots[index]["type"])
		pickup.set(&"amount", spots[index]["amount"])

	var circuit: Path3D = Path3D.new()
	circuit.curve = _build_circuit()
	_add(level, circuit, "TrafficCircuit")
	var roads: Node = _scripted(level, Node3D.new(), "RoadGraph", "res://core/waypoint_graph.gd")
	roads.set(&"points", _graph_points(_map["red_calles"]))
	roads.set(&"links", PackedInt32Array(_map["red_calles"]["enlaces"]))
	roads.add_to_group(&"road_graph", true)
	var walks: Node = _scripted(level, Node3D.new(), "SidewalkGraph", "res://core/waypoint_graph.gd")
	walks.set(&"points", _graph_points(_map["red_banquetas"]))
	walks.set(&"links", PackedInt32Array(_map["red_banquetas"]["enlaces"]))

	var police: Node3D = _add(level, Node3D.new(), "Police") as Node3D
	var first: Node3D = _instance(police, "res://entities/vehicles/police_car.tscn", "PoliceCar1")
	first.transform = _spot("policia1")
	var second: Node3D = _instance(police, "res://entities/vehicles/police_car.tscn", "PoliceCar2")
	second.transform = _spot("policia2")
	second.set(&"start_state", 1)

	var mission: Node = _scripted(level, Node3D.new(), "MissionManager", "res://core/mission_manager.gd")
	var start: Node3D = _instance(mission, "res://entities/world/mission_marker.tscn", "StartMarker")
	start.transform = _spot("inicio")
	var pickup_marker: Node3D = _instance(mission, "res://entities/world/mission_marker.tscn", "PickupMarker")
	pickup_marker.transform = _spot("recogida")
	pickup_marker.set(&"label_text", "RECOGIDA")
	pickup_marker.set(&"marker_color", Color(0.6, 0.76, 0.86, 0.35))
	pickup_marker.set(&"prop", 1)
	pickup_marker.set(&"start_active", false)
	var dropoff: Node3D = _instance(mission, "res://entities/world/mission_marker.tscn", "DropoffMarker")
	dropoff.transform = _spot("entrega")
	dropoff.set(&"label_text", "ENTREGA")
	dropoff.set(&"marker_color", Color(0.58, 0.78, 0.62, 0.35))
	dropoff.set(&"prop", 2)
	dropoff.set(&"start_active", false)
	mission.set(&"start_marker", start)
	mission.set(&"pickup_marker", pickup_marker)
	mission.set(&"dropoff_marker", dropoff)
	mission.set(&"mission_title", "Encargo al otro lado del Lerma")
	mission.set(&"pickup_objective", "Recoge el paquete frente al Santuario")
	mission.set(&"dropoff_objective", "Baja al río y cruza el Puente Cabadas")
	mission.set(&"pickup_time_limit", 60.0)
	mission.set(&"dropoff_time_limit", 150.0)

	var population: Node = _scripted(level, Node3D.new(), "PopulationManager", "res://core/population_manager.gd")
	population.set(&"player", player)
	population.set(&"traffic_path", circuit)
	population.set(&"police_root", police)
	population.set(&"road_graph", roads)
	population.set(&"sidewalk_graph", walks)
	population.set(&"pedestrian_scene", load("res://entities/npcs/civilian_pedestrian.tscn"))
	population.set(&"traffic_car_scene", load("res://entities/vehicles/traffic_car.tscn"))
	population.set(&"drivable_car_scene", load("res://entities/vehicles/sedan_base.tscn"))
	population.set(&"money_pickup_scene", load("res://entities/pickups/pickup_item.tscn"))
	population.set(&"police_officer_scene", load("res://entities/npcs/police_officer.tscn"))
	population.set(&"police_sedan_scene", load("res://entities/vehicles/police_sedan.tscn"))
	population.set(&"pedestrian_pool_size", 14)
	population.set(&"traffic_pool_size", 9)
	population.set(&"traffic_recycle_distance", 150.0)
	_scripted(level, Node3D.new(), "ExplosionPool", "res://core/explosion_pool.gd")
	_instance_any(level, "res://ui/touch_controls.tscn", "TouchControls")
	_instance_any(level, "res://ui/hud.tscn", "HUD")
	var monitor: CanvasLayer = CanvasLayer.new()
	monitor.layer = 100
	_scripted(level, monitor, "DebugMonitor", "res://ui/debug_monitor.gd")
	_save_scene(level, LEVEL_PATH)
