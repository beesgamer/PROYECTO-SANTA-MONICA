extends SceneTree
## Monta las zonas vestidas nuevas del sector 05_04 a partir de tools/la_piedad/datos/sector_05_04.json/.bin
## (tools/la_piedad/preparar_sector.py), con la misma estructura que las zonas 1 a 3 (build_santa_monica.gd):
##   Suelo/ArtRoot (Asfalto_*, Banquetas_*, Tierra_*, PinturaVial) + Suelo/Colision*,
##   Manzanas/Block_<Zona>_NN/ArtRoot (Blockout, Detalles) + Collision, Arbolado, RioLerma.
##
##   godot --headless --path . -s res://tools/build_sector.gd [-- --force]
##
## Escribe world/santa_monica/zone_04_poniente.tscn y zone_05_santa_ana.tscn, las instancia en el nivel (como texto:
## conserva los uid) y une su red de banquetas a SidewalkGraph. SOBRESCRIBE las dos zonas: si ya tienen lotes de
## calle colocados, pedir permiso antes de usar --force.
## Después: preparar_ciudad.py y build_ciudad.gd (recortan la ciudad alrededor y unen RoadGraph).

const DATA: String = "res://tools/la_piedad/datos/sector_05_04"
const OUT: String = "res://world/santa_monica/"
const MESHES: String = "res://world/santa_monica/meshes/sector_05_04/"
const LEVEL: String = "res://levels/santa_monica_alpha.tscn"
const BACKUP: String = "res://tools/la_piedad/respaldo_antes_sector_05_04/"
const BLENDER_REFERENCE: String = "res://tools/la_piedad/referencia_blender/"
const MATERIALS: String = "res://assets/materials/world/"
const ZONE_FILES: Array[String] = ["zone_04_poniente", "zone_05_santa_ana"]
const ZONE_NAMES: Array[String] = ["Zone04Poniente", "Zone05SantaAna"]
const PREFIXES: Array[String] = ["poniente", "santaana"]
## Floats por vértice en el .bin: posición y color.
const STRIDE: int = 6
const DETAIL_VIEW_END: float = 110.0
const TREE_VIEW_END: float = 220.0
const PAINT_VIEW_END: float = 120.0

var _map: Dictionary = {}
var _vertices: PackedFloat32Array = PackedFloat32Array()
var _materials: Dictionary = {}
## Tramos propios de la red de banquetas que chocan con el arte de las zonas originales (se quitan).
var _blocked_links: Dictionary[int, bool] = {}


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	if FileAccess.file_exists(OUT + ZONE_FILES[0] + ".tscn") and not OS.get_cmdline_user_args().has("--force"):
		printerr("Las zonas del sector ya existen. Añade `-- --force` para sobrescribirlas (se pierden los lotes colocados).")
		quit(1)
		return
	_map = JSON.parse_string(FileAccess.get_file_as_string(DATA + ".json")) as Dictionary
	_vertices = FileAccess.get_file_as_bytes(DATA + ".bin").to_float32_array()
	DirAccess.make_dir_recursive_absolute(MESHES)
	for old: String in DirAccess.get_files_at(MESHES):
		DirAccess.remove_absolute(MESHES + old)
	for key: String in ["asfalto", "cantera_banqueta", "tierra_ribera", "agua_lerma", "fachada_neutra", "fachada_generica"]:
		_materials[key] = load(MATERIALS + key + ".tres") as Material
	for zone: int in ZONE_FILES.size():
		_build_zone(zone)
	_update_level()
	var joins: PackedInt32Array = await _choose_sidewalk_joins()
	_write_level(_rewrite_sidewalks(FileAccess.get_file_as_string(LEVEL), joins, _blocked_links))
	print("Sector 05_04: %d mallas, %d manzanas" % [(_map["mallas"] as Array).size(), (_map["manzanas"] as Array).size()])
	quit()


# ====================================================================================
# Lectura del .bin
# ====================================================================================

func _vec(values: Array) -> Vector3:
	return Vector3(values[0], values[1], values[2])


func _entries(kind: String, zone: int) -> Array[Dictionary]:
	var found: Array[Dictionary] = []
	for entry: Dictionary in _map["mallas"]:
		if entry["tipo"] == kind and int(entry["zona"]) == zone:
			found.append(entry)
	return found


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
	var path: String = MESHES + file + ".res"
	ResourceSaver.save(_load_mesh(entry, origin, material), path, ResourceSaver.FLAG_COMPRESS)
	var node: MeshInstance3D = MeshInstance3D.new()
	node.mesh = load(path) as Mesh
	node.visibility_range_end = view_end
	if not casts_shadow:
		node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_add(parent, node, node_name)


func _place_shape(body: StaticBody3D, entry: Dictionary, node_name: String, file: String, origin: Vector3) -> void:
	var path: String = MESHES + file + "_col.res"
	ResourceSaver.save(_load_shape(entry, origin), path, ResourceSaver.FLAG_COMPRESS)
	var shape: CollisionShape3D = CollisionShape3D.new()
	shape.shape = load(path) as Shape3D
	_add(body, shape, node_name)


# ====================================================================================
# Zonas
# ====================================================================================

func _build_zone(index: int) -> void:
	var zone: Node3D = Node3D.new()
	zone.name = ZONE_NAMES[index]
	var prefix: String = PREFIXES[index]
	_build_ground(zone, index, prefix)
	_build_blocks(zone, index)
	_build_trees(zone, index, prefix)
	_build_water(zone, index, prefix)
	_save_scene(zone, OUT + ZONE_FILES[index] + ".tscn")


func _build_ground(zone: Node3D, index: int, prefix: String) -> void:
	var ground: Node3D = _add(zone, Node3D.new(), "Suelo") as Node3D
	var art: Node3D = _add(ground, Node3D.new(), "ArtRoot") as Node3D
	var materials: Dictionary = {"Asfalto": _materials["asfalto"], "Banquetas": _materials["cantera_banqueta"], "Tierra": _materials["tierra_ribera"]}
	var body_names: Dictionary = {"Asfalto": "ColisionCalles", "Banquetas": "ColisionBanquetas", "Tierra": "ColisionTierra"}
	var bodies: Dictionary = {}
	for entry: Dictionary in _entries("suelo", index):
		var layer: String = entry["capa"]
		var piece: String = "%s_%s" % [layer, entry["trozo"]]
		var file: String = "%s_%s" % [prefix, piece.to_lower()]
		_place_mesh(art, entry, piece, file, Vector3.ZERO, materials[layer] as Material, 0.0, false)
		if not bodies.has(layer):
			bodies[layer] = _add(ground, StaticBody3D.new(), body_names[layer])
		_place_shape(bodies[layer] as StaticBody3D, entry, piece, file, Vector3.ZERO)
	for entry: Dictionary in _entries("pintura", index):
		_place_mesh(art, entry, "PinturaVial", prefix + "_pintura", Vector3.ZERO, _materials["fachada_neutra"] as Material, PAINT_VIEW_END, false)


func _build_blocks(zone: Node3D, index: int) -> void:
	var blocks: Node3D = _add(zone, Node3D.new(), "Manzanas") as Node3D
	for entry: Dictionary in _entries("manzana", index):
		var block_name: String = entry["nombre"]
		var origin: Vector3 = _vec(entry["origen"])
		if not blocks.has_node(block_name):
			_container(blocks, block_name, origin)
		var container: Node3D = blocks.get_node(block_name) as Node3D
		var layer: String = entry["capa"]
		var file: String = block_name.to_lower() + ("" if layer == "Blockout" else "_detalles")
		var is_blockout: bool = layer == "Blockout"
		# Volúmenes genéricos y sus vanos con el estuco del atlas, como aplicar_fachada_generica.gd en la zona 1.
		var material: Material = _materials["fachada_neutra" if entry.has("especial") else "fachada_generica"] as Material
		_place_mesh(_art(container), entry, layer, file, origin, material, 0.0 if is_blockout else DETAIL_VIEW_END, is_blockout)
		if is_blockout:
			_place_shape(_body(container), entry, "Shape", file, origin)
	for container: Node in blocks.get_children():
		_export_reference(container as Node3D)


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
		_place_mesh(_art(trees), entry, "Arboles_" + str(entry["trozo"]), "%s_arboles_%s" % [prefix, entry["trozo"]], Vector3.ZERO, _materials["fachada_neutra"] as Material, TREE_VIEW_END, true)
	for entry: Dictionary in _entries("troncos", index):
		_place_shape(_body(trees), entry, "Troncos_" + str(entry["trozo"]), "%s_troncos_%s" % [prefix, entry["trozo"]], Vector3.ZERO)


func _build_water(zone: Node3D, index: int, prefix: String) -> void:
	var entries: Array[Dictionary] = _entries("rio", index)
	if entries.is_empty():
		return
	var river: Node3D = _add(zone, Node3D.new(), "RioLerma") as Node3D
	var art: Node3D = _add(river, Node3D.new(), "ArtRoot") as Node3D
	for entry: Dictionary in entries:
		_place_mesh(art, entry, "Agua", prefix + "_rio_agua", Vector3.ZERO, _materials["agua_lerma"] as Material, 0.0, false)


# ====================================================================================
# Nivel: instancias y red de banquetas
# ====================================================================================

func _update_level() -> void:
	var text: String = FileAccess.get_file_as_string(LEVEL)
	if not DirAccess.dir_exists_absolute(BACKUP):
		DirAccess.make_dir_recursive_absolute(BACKUP)
		var copy: FileAccess = FileAccess.open(BACKUP + "santa_monica_alpha.tscn", FileAccess.WRITE)
		copy.store_string(text)
		copy.close()
	var previous: String = "Zone03RiberaPuente"
	for index: int in ZONE_FILES.size():
		var resource_id: String = ZONE_FILES[index]
		if not text.contains("id=\"%s\"]" % resource_id):
			var last_ext: int = text.rfind("[ext_resource")
			var line_end: int = text.find("\n", last_ext)
			var uid: int = ResourceLoader.get_resource_uid(OUT + ZONE_FILES[index] + ".tscn")
			var uid_text: String = " uid=\"%s\"" % ResourceUID.id_to_text(uid) if uid != ResourceUID.INVALID_ID else ""
			text = text.insert(line_end + 1, "[ext_resource type=\"PackedScene\"%s path=\"%s\" id=\"%s\"]\n" % [uid_text, OUT + ZONE_FILES[index] + ".tscn", resource_id])
		if not text.contains("[node name=\"%s\" parent=\".\"" % ZONE_NAMES[index]):
			var after: int = text.find("\n\n", text.find("[node name=\"%s\" parent=\".\"" % previous))
			text = text.insert(after, "\n\n[node name=\"%s\" parent=\".\" unique_id=%d instance=ExtResource(\"%s\")]" % [ZONE_NAMES[index], randi() & 0x7FFFFFFF, resource_id])
		previous = ZONE_NAMES[index]
	_write_level(text)


func _write_level(text: String) -> void:
	var file: FileAccess = FileAccess.open(LEVEL, FileAccess.WRITE)
	file.store_string(text)
	file.close()


## Uniones de la red de banquetas del sector con la original: de los candidatos de preparar_sector.py, el primero
## que una persona recorre sin chocar ni subir un escalón (la misma prueba que validar_peatones.gd), ya con las
## zonas nuevas en el nivel. Devuelve pares (punto original, punto del sector).
func _choose_sidewalk_joins() -> PackedInt32Array:
	var level: Node = (load(LEVEL) as PackedScene).instantiate()
	for unwanted: String in ["PopulationManager", "MissionManager", "Police"]:
		if level.has_node(unwanted):
			level.get_node(unwanted).free()
	root.add_child(level)
	for index: int in 5:
		await physics_frame
	var graph: Node = level.get_node("SidewalkGraph")
	var old_points: PackedVector3Array = graph.get(&"points") as PackedVector3Array
	var space: PhysicsDirectSpaceState3D = root.world_3d.direct_space_state
	var sector: Dictionary = _map["red_banquetas"]
	var own: Array = sector["puntos"]
	var joins: PackedInt32Array = PackedInt32Array()
	var tried: int = 0
	for option: Array in sector["candidatos"]:
		var mine: int = int(option[0])
		for candidate: float in option[1]:
			tried += 1
			if _walkable(space, old_points[int(candidate)], _vec(own[mine])):
				joins.append(int(candidate))
				joins.append(mine)
				break
	print("Uniones de banquetas: %d de %d puntos del borde (%d candidatos probados)" % [joins.size() / 2, (sector["candidatos"] as Array).size(), tried])
	var links: Array = sector["enlaces"]
	for pair: int in links.size() / 2:
		if not _walkable(space, _vec(own[int(links[pair * 2])]), _vec(own[int(links[pair * 2 + 1])])):
			_blocked_links[pair] = true
	print("Tramos propios quitados (chocan o tienen escalón): %d de %d" % [_blocked_links.size(), links.size() / 2])
	root.remove_child(level)
	level.free()
	return joins


func _walkable(space: PhysicsDirectSpaceState3D, from: Vector3, to: Vector3) -> bool:
	var capsule: CapsuleShape3D = CapsuleShape3D.new()
	capsule.radius = 0.28
	capsule.height = 1.2
	var count: int = maxi(1, ceili(from.distance_to(to) / 0.5))
	var last: float = INF
	for index: int in count + 1:
		var at: Vector3 = from.lerp(to, index / float(count))
		var hit: Dictionary = space.intersect_ray(PhysicsRayQueryParameters3D.create(at + Vector3.UP * 1.6, at + Vector3.DOWN * 4.0, 1))
		if hit.is_empty():
			return false
		var ground: Vector3 = hit["position"] as Vector3
		if last != INF and absf(ground.y - last) > 0.45:
			return false
		last = ground.y
		var query: PhysicsShapeQueryParameters3D = PhysicsShapeQueryParameters3D.new()
		query.shape = capsule
		query.collision_mask = 1
		query.transform = Transform3D(Basis.IDENTITY, ground + Vector3.UP * 1.0)
		if not space.intersect_shape(query, 1).is_empty():
			return false
	return true


## SidewalkGraph = la red que ya tenía el nivel (sus primeros puntos son los de mapa.json, a los que se refieren las
## uniones) + la del sector. `metadata/puntos_originales` guarda dónde acaba la original, para poder repetirlo.
func _rewrite_sidewalks(text: String, joins: PackedInt32Array, blocked: Dictionary[int, bool]) -> String:
	var at: int = text.find("[node name=\"SidewalkGraph\"")
	var block: String = text.substr(at, text.find("\n\n", at) - at)
	var points: PackedStringArray = _values(block, "points = PackedVector3Array(")
	var links: PackedStringArray = _values(block, "links = PackedInt32Array(")
	var meta: PackedStringArray = _values(block, "metadata/puntos_originales = PackedInt32Array(")
	if meta.size() == 2:
		points = points.slice(0, int(meta[0]) * 3)
		links = links.slice(0, int(meta[1]) * 2)
	var base_points: int = points.size() / 3
	var base_links: int = links.size() / 2
	var sector: Dictionary = _map["red_banquetas"]
	for point: Array in sector["puntos"]:
		for axis: int in 3:
			points.append(str(point[axis]))
	var own_links: Array = sector["enlaces"]
	for pair: int in own_links.size() / 2:
		if blocked.has(pair):
			continue
		links.append(str(base_points + int(own_links[pair * 2])))
		links.append(str(base_points + int(own_links[pair * 2 + 1])))
	for k: int in range(0, joins.size(), 2):
		links.append(str(int(joins[k])))
		links.append(str(base_points + int(joins[k + 1])))
	text = _set_line(text, at, "points = ", "PackedVector3Array(%s)" % ", ".join(points))
	text = _set_line(text, at, "links = ", "PackedInt32Array(%s)" % ", ".join(links))
	text = _set_line(text, at, "metadata/puntos_originales = ", "PackedInt32Array(%d, %d)" % [base_points, base_links])
	print("SidewalkGraph: %d puntos (%d del sector), %d conexiones" % [points.size() / 3, points.size() / 3 - base_points, links.size() / 2])
	return text


func _values(block: String, key: String) -> PackedStringArray:
	var from: int = block.find(key)
	if from < 0:
		return PackedStringArray()
	from += key.length()
	var raw: String = block.substr(from, block.find(")", from) - from)
	var values: PackedStringArray = PackedStringArray()
	for item: String in raw.split(",", false):
		values.append(item.strip_edges())
	return values


## Cambia el valor de una propiedad del bloque que empieza en `section` (o la añade al final del bloque).
func _set_line(text: String, section: int, key: String, value: String) -> String:
	var end: int = text.find("\n\n", section)
	var from: int = text.find("\n" + key, section)
	if from < 0 or from > end:
		return text.insert(end, "\n" + key + value)
	var line_end: int = text.find("\n", from + 1)
	return text.substr(0, from + 1) + key + value + text.substr(line_end)


# ====================================================================================
# Utilidades
# ====================================================================================

func _add(parent: Node, child: Node, child_name: String) -> Node:
	child.name = child_name
	parent.add_child(child)
	return child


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


func _save_scene(root_node: Node, path: String) -> void:
	_set_owner(root_node, root_node)
	var packed: PackedScene = PackedScene.new()
	var error: Error = packed.pack(root_node)
	if error == OK:
		var uid: int = ResourceLoader.get_resource_uid(path) if ResourceLoader.exists(path) else ResourceUID.INVALID_ID
		error = ResourceSaver.save(packed, path)
		if uid != ResourceUID.INVALID_ID:
			ResourceSaver.set_uid(path, uid)
	if error != OK:
		printerr("No se pudo guardar ", path, ": ", error_string(error))
	root_node.free()


func _set_owner(node: Node, owner_node: Node) -> void:
	for child: Node in node.get_children():
		child.owner = owner_node
		if child.scene_file_path.is_empty():
			_set_owner(child, owner_node)
