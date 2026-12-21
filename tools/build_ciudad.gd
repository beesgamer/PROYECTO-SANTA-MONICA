extends SceneTree
## Blocking de toda La Piedad, la periferia y Santa Ana Pacueco, alrededor de las tres zonas vestidas (que no toca).
##
##    uv run --python 3.12 --with "shapely>=2.1" --with numpy --with scipy --with pillow python tools/la_piedad/preparar_ciudad.py
##    godot --headless --path . -s res://tools/build_ciudad.gd
##
## Lee tools/la_piedad/datos_ciudad/ciudad.json/.bin y escribe:
## - world/santa_monica/ciudad/sector_XX_YY.scn: un sector de 1 km (binario, con sus mallas y colisiones dentro):
##     Suelo/ArtRoot (Terreno, TerrenoLejos y capas planas por trozos de 250 m), Suelo/Colision (relieve como
##     HeightMapShape3D, banquetas y puentes), Edificios/ArtRoot (Blockout_<trozo>) y Edificios/Collision.
## - world/santa_monica/ciudad/ciudad.tscn: instancia los sectores y la colisión de los predios de fondo de las zonas
##   vestidas, que antes quedaban detrás del límite del mapa.
## - levels/santa_monica_alpha.tscn (como texto, para no perder los uid): nodo Ciudad, muros de LimitesDelMapa en el
##   borde de toda la ciudad (sin las barreras de las calles cortadas) y RoadGraph = red de mapa.json + red de la ciudad.
##
## Repetible. Ejecutar después de build_puentes.gd, que reescribe RoadGraph solo con la red de las zonas vestidas.
## La primera vez guarda una copia del nivel en tools/la_piedad/respaldo_antes_ciudad/.

const DATA: String = "res://tools/la_piedad/datos_ciudad/"
const OUT: String = "res://world/santa_monica/ciudad/"
const LEVEL: String = "res://levels/santa_monica_alpha.tscn"
const BACKUP: String = "res://tools/la_piedad/respaldo_antes_ciudad/"
const STRIDE: int = 11

## Distancias base (DetailRanges las aleja según la calidad). Las cámaras del juego ven hasta 400 m, así que en
## partida no cuestan nada; son largas para poder ver la ciudad entera desde el editor al planear.
const FLAT_VIEW_END: float = 1500.0
const BLOCK_VIEW_END: float = 3000.0
const TERRAIN_VIEW_END: float = 1300.0
## Muros del borde: de WALL_BOTTOM a WALL_TOP y a WALL_INSET m dentro de la extensión.
const WALL_BOTTOM: float = -60.0
const WALL_TOP: float = 260.0
const WALL_INSET: float = 25.0

const MATERIAL_FILES: Dictionary[String, String] = {
	"Terreno": "res://assets/materials/world/fachada_neutra.tres",
	"TerrenoLejos": "res://assets/materials/world/fachada_neutra.tres",
	"Asfalto": "res://assets/materials/world/asfalto.tres",
	"Adoquin": "res://assets/materials/world/cantera_banqueta.tres",
	"Banquetas": "res://assets/materials/world/cantera_banqueta.tres",
	"Terraceria": "res://assets/materials/world/tierra_ribera.tres",
	"Vias": "res://assets/materials/world/fachada_neutra.tres",
	"Arroyos": "res://assets/materials/world/agua_lerma.tres",
	"Agua": "res://assets/materials/world/agua_lerma.tres",
	"Puentes": "res://assets/materials/world/concreto_puente.tres",
	"Blockout": "res://assets/materials/world/fachada_generica.tres",
}
## Capas con colisión propia (el asfalto y las capas planas se apoyan en el relieve).
const SOLID_LAYERS: Array[String] = ["Banquetas", "Puentes"]

var _data: Dictionary = {}
var _floats: PackedFloat32Array = PackedFloat32Array()
var _indices: PackedInt32Array = PackedInt32Array()
var _materials: Dictionary[String, Material] = {}


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	var started: int = Time.get_ticks_msec()
	_data = JSON.parse_string(FileAccess.get_file_as_string(DATA + "ciudad.json")) as Dictionary
	var bytes: PackedByteArray = FileAccess.get_file_as_bytes(DATA + "ciudad.bin")
	var vertex_bytes: int = int(_data["total_vertices"]) * STRIDE * 4
	_floats = bytes.slice(0, vertex_bytes).to_float32_array()
	_indices = bytes.slice(vertex_bytes).to_int32_array()
	bytes.clear()
	for layer: String in MATERIAL_FILES:
		_materials[layer] = load(MATERIAL_FILES[layer]) as Material
	DirAccess.make_dir_recursive_absolute(OUT)
	for old: String in DirAccess.get_files_at(OUT):
		if old.begins_with("sector_"):
			DirAccess.remove_absolute(OUT + old)
	var by_sector: Dictionary[String, Array] = {}
	for entry: Dictionary in _data["mallas"]:
		by_sector.get_or_add(entry["sector"], []).append(entry)
	var city: Node3D = Node3D.new()
	city.name = "Ciudad"
	for sector: Dictionary in _data["sectores"]:
		var sector_name: String = sector["nombre"]
		var path: String = OUT + sector_name.to_lower() + ".scn"
		_save(_build_sector(sector, by_sector.get(sector_name, [])), path)
		var instance: Node3D = (load(path) as PackedScene).instantiate(PackedScene.GEN_EDIT_STATE_INSTANCE) as Node3D
		instance.name = sector_name
		city.add_child(instance)
	_add_backdrop_collision(city)
	_save(city, OUT + "ciudad.tscn")
	_update_level()
	print("Ciudad: %d sectores en %.0f s" % [(_data["sectores"] as Array).size(), (Time.get_ticks_msec() - started) / 1000.0])
	quit()


# ====================================================================================
# Sectores
# ====================================================================================

func _build_sector(sector: Dictionary, entries: Array) -> Node3D:
	var center: Array = sector["centro"]
	var root: Node3D = Node3D.new()
	root.name = sector["nombre"]
	root.position = Vector3(center[0], center[1], center[2])
	var ground: Node3D = _add(root, Node3D.new(), "Suelo") as Node3D
	var ground_art: Node3D = _add(ground, Node3D.new(), "ArtRoot") as Node3D
	var ground_body: StaticBody3D = _add(ground, StaticBody3D.new(), "Colision") as StaticBody3D
	var buildings: Node3D = _add(root, Node3D.new(), "Edificios") as Node3D
	var buildings_art: Node3D = _add(buildings, Node3D.new(), "ArtRoot") as Node3D
	var buildings_body: StaticBody3D = _add(buildings, StaticBody3D.new(), "Collision") as StaticBody3D
	var terrain_mesh: ArrayMesh = null
	for entry: Dictionary in entries:
		var layer: String = entry["capa"]
		var node_name: String = layer if not entry.has("trozo") else "%s_%s" % [layer, entry["trozo"]]
		var mesh: ArrayMesh = _mesh(entry, _materials[layer])
		var node: MeshInstance3D = MeshInstance3D.new()
		node.mesh = mesh
		if layer == "Blockout":
			node.visibility_range_end = BLOCK_VIEW_END
			_add(buildings_art, node, node_name)
			_add_shape(buildings_body, mesh.create_trimesh_shape(), node_name)
			continue
		node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		match layer:
			"Terreno":
				node.visibility_range_end = TERRAIN_VIEW_END
				terrain_mesh = mesh
			"TerrenoLejos":
				node.visibility_range_begin = TERRAIN_VIEW_END
			"Agua", "Puentes":
				pass
			_:
				node.visibility_range_end = FLAT_VIEW_END
		if layer == "Puentes":
			node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
		_add(ground_art, node, node_name)
		if layer in SOLID_LAYERS:
			_add_shape(ground_body, mesh.create_trimesh_shape(), node_name)
	if sector["altura"] != null:
		_add_heightmap(ground_body, sector)
	elif terrain_mesh != null:
		# Sectores que tocan las zonas vestidas: el relieve tiene el hueco de su huella.
		_add_shape(ground_body, terrain_mesh.create_trimesh_shape(), "Terreno")
	return root


## Relieve de 10 m como HeightMapShape3D (escala uniforme 10: alturas / 10). Filas de la más al norte (-Z) a la más al sur.
func _add_heightmap(body: StaticBody3D, sector: Dictionary) -> void:
	var rows: Array = sector["altura"]
	var width: int = int(sector["ancho"])
	var depth: int = int(sector["alto"])
	var step: float = float(sector["paso"])
	var heights: PackedFloat32Array = PackedFloat32Array()
	heights.resize(width * depth)
	for row: int in depth:
		var source: Array = rows[depth - 1 - row]
		for column: int in width:
			heights[row * width + column] = float(source[column]) / step
	var shape: HeightMapShape3D = HeightMapShape3D.new()
	shape.map_width = width
	shape.map_depth = depth
	shape.map_data = heights
	var holder: CollisionShape3D = CollisionShape3D.new()
	holder.shape = shape
	holder.scale = Vector3.ONE * step
	_add(body, holder, "Terreno")


func _add_shape(body: StaticBody3D, shape: Shape3D, shape_name: String) -> void:
	var holder: CollisionShape3D = CollisionShape3D.new()
	holder.shape = shape
	_add(body, holder, shape_name)


## Predios de fondo de las zonas vestidas: solo tenían malla porque estaban detrás del límite.
func _add_backdrop_collision(city: Node3D) -> void:
	var values: Array = _data["fondo"]
	if values.is_empty():
		return
	var faces: PackedVector3Array = PackedVector3Array()
	for index: int in floori(values.size() / 3.0):
		faces.append(Vector3(values[index * 3], values[index * 3 + 1], values[index * 3 + 2]))
	var shape: ConcavePolygonShape3D = ConcavePolygonShape3D.new()
	shape.set_faces(faces)
	shape.backface_collision = true
	var body: StaticBody3D = _add(city, StaticBody3D.new(), "ColisionFondoZonas") as StaticBody3D
	_add_shape(body, shape, "Predios")


func _mesh(entry: Dictionary, material: Material) -> ArrayMesh:
	var first: int = int(entry["desde"])
	var count: int = int(entry["vertices"])
	var positions: PackedVector3Array = PackedVector3Array()
	var normals: PackedVector3Array = PackedVector3Array()
	var colors: PackedColorArray = PackedColorArray()
	var uv2: PackedVector2Array = PackedVector2Array()
	positions.resize(count)
	normals.resize(count)
	colors.resize(count)
	uv2.resize(count)
	for index: int in count:
		var at: int = (first + index) * STRIDE
		positions[index] = Vector3(_floats[at], _floats[at + 1], _floats[at + 2])
		normals[index] = Vector3(_floats[at + 3], _floats[at + 4], _floats[at + 5])
		colors[index] = Color(_floats[at + 6], _floats[at + 7], _floats[at + 8])
		uv2[index] = Vector2(_floats[at + 9], _floats[at + 10])
	var arrays: Array = []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = positions
	arrays[Mesh.ARRAY_NORMAL] = normals
	arrays[Mesh.ARRAY_COLOR] = colors
	arrays[Mesh.ARRAY_TEX_UV2] = uv2
	var first_index: int = int(entry["idx_desde"])
	arrays[Mesh.ARRAY_INDEX] = _indices.slice(first_index, first_index + int(entry["indices"]))
	var mesh: ArrayMesh = ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	mesh.surface_set_material(0, material)
	return mesh


# ====================================================================================
# Nivel (como texto: PackedScene.pack() desde un script -s pierde los uid)
# ====================================================================================

func _update_level() -> void:
	var text: String = FileAccess.get_file_as_string(LEVEL)
	if not DirAccess.dir_exists_absolute(BACKUP):
		DirAccess.make_dir_recursive_absolute(BACKUP)
		var copy: FileAccess = FileAccess.open(BACKUP + "santa_monica_alpha.tscn", FileAccess.WRITE)
		copy.store_string(text)
		copy.close()
	# Escena de la ciudad, junto a las zonas.
	if not text.contains("id=\"ciudad\"]"):
		var last_ext: int = text.rfind("[ext_resource")
		var line_end: int = text.find("\n", last_ext)
		text = text.insert(line_end + 1, "[ext_resource type=\"PackedScene\" path=\"%s\" id=\"ciudad\"]\n" % (OUT + "ciudad.tscn"))
	if not text.contains("[node name=\"Ciudad\" parent=\".\""):
		var after: int = text.find("\n\n", text.find("[node name=\"DetalleCalles\""))
		text = text.insert(after, "\n\n[node name=\"Ciudad\" parent=\".\" unique_id=%d instance=ExtResource(\"ciudad\")]" % (randi() & 0x7FFFFFFF))
	text = _rewrite_limits(text)
	text = _rewrite_roads(text)
	var file: FileAccess = FileAccess.open(LEVEL, FileAccess.WRITE)
	file.store_string(text)
	file.close()


## LimitesDelMapa: fuera las barreras y los muros del Centro; cuatro muros en el borde de la ciudad.
func _rewrite_limits(text: String) -> String:
	var start: int = text.find("[node name=\"LimitesDelMapa\"")
	var end: int = _next_top_node(text, start)
	var old_block: String = text.substr(start, end - start)
	var extent: Array = _data["extension"]
	var low: Vector2 = Vector2(float(extent[0]) + WALL_INSET, float(extent[1]) + WALL_INSET)
	var high: Vector2 = Vector2(float(extent[2]) - WALL_INSET, float(extent[3]) - WALL_INSET)
	# Local (x, y norte) → juego (x, -z).
	var west: float = low.x
	var east: float = high.x
	var north: float = -high.y
	var south: float = -low.y
	var middle_x: float = (west + east) * 0.5
	var middle_z: float = (north + south) * 0.5
	var middle_y: float = (WALL_TOP + WALL_BOTTOM) * 0.5
	var height: float = WALL_TOP - WALL_BOTTOM
	var walls: Array[Array] = [
		["MuroNorte", Vector3(middle_x, middle_y, north), "BoxShape3D_ciudad_ns"],
		["MuroSur", Vector3(middle_x, middle_y, south), "BoxShape3D_ciudad_ns"],
		["MuroOeste", Vector3(west, middle_y, middle_z), "BoxShape3D_ciudad_eo"],
		["MuroEste", Vector3(east, middle_y, middle_z), "BoxShape3D_ciudad_eo"],
	]
	var head: String = old_block.substr(0, old_block.find("\n\n"))
	var block: String = head + "\n\n[node name=\"ArtRoot\" type=\"Node3D\" parent=\"LimitesDelMapa\"]\n\n[node name=\"Collision\" type=\"StaticBody3D\" parent=\"LimitesDelMapa\"]\n"
	for wall: Array in walls:
		var at: Vector3 = wall[1]
		block += "\n[node name=\"%s\" type=\"CollisionShape3D\" parent=\"LimitesDelMapa/Collision\"]\ntransform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, %s, %s, %s)\nshape = SubResource(\"%s\")\n" % [wall[0], at.x, at.y, at.z, wall[2]]
	text = text.substr(0, start) + block + "\n" + text.substr(end)
	# Recursos que solo usaban los muros y las barreras de antes.
	var shapes: Array[String] = []
	var regex: RegEx = RegEx.create_from_string("SubResource\\(\"(BoxShape3D_[A-Za-z0-9_]+)\"\\)")
	for found: RegExMatch in regex.search_all(old_block):
		if not found.get_string(1).begins_with("BoxShape3D_ciudad") and not text.contains("SubResource(\"%s\")" % found.get_string(1)):
			shapes.append(found.get_string(1))
	for shape_id: String in shapes:
		var at: int = text.find("[sub_resource type=\"BoxShape3D\" id=\"%s\"]" % shape_id)
		if at >= 0:
			text = text.substr(0, at) + text.substr(text.find("\n\n", at) + 2)
	var barrier: RegExMatch = RegEx.create_from_string("mesh = ExtResource\\(\"([^\"]+)\"\\)").search(old_block)
	if barrier != null and not text.contains("ExtResource(\"%s\")" % barrier.get_string(1)):
		var line: int = text.find("id=\"%s\"]" % barrier.get_string(1))
		if line >= 0:
			var line_start: int = text.rfind("\n", line) + 1
			text = text.substr(0, line_start) + text.substr(text.find("\n", line) + 1)
	# Formas de los muros nuevos (antes del primer nodo).
	for pair: Array in [["BoxShape3D_ciudad_ns", Vector3(east - west + 2.0, height, 2.0)], ["BoxShape3D_ciudad_eo", Vector3(2.0, height, south - north + 2.0)]]:
		var definition: String = "[sub_resource type=\"BoxShape3D\" id=\"%s\"]\nsize = Vector3(%s, %s, %s)\n\n" % [pair[0], pair[1].x, pair[1].y, pair[1].z]
		var existing: int = text.find("[sub_resource type=\"BoxShape3D\" id=\"%s\"]" % pair[0])
		if existing >= 0:
			text = text.substr(0, existing) + definition + text.substr(text.find("\n\n", existing) + 2)
		else:
			var first_node: int = text.find("\n[node ")
			text = text.insert(first_node + 1, definition)
	return text


## RoadGraph = red de las zonas vestidas (mapa.json y zonas nuevas, ya unidas por preparar_ciudad.py) + red de la
## ciudad, unidas donde una calle cruza el límite de lo vestido.
func _rewrite_roads(text: String) -> String:
	var base: Dictionary = _data["red_base"]
	var city: Dictionary = _data["red"]
	var base_count: int = (base["puntos"] as Array).size()
	var points: PackedStringArray = PackedStringArray()
	for point: Array in base["puntos"]:
		points.append("%s, %s, %s" % [point[0], point[1], point[2]])
	for point: Array in city["puntos"]:
		points.append("%s, %s, %s" % [point[0], point[1], point[2]])
	var links: PackedStringArray = PackedStringArray()
	for link: float in base["enlaces"]:
		links.append(str(int(link)))
	for pair: Array in city["enlaces"]:
		for value: float in pair:
			# Negativos: punto -1 - n de la red vestida.
			links.append(str(-1 - int(value) if value < 0 else base_count + int(value)))
	var at: int = text.find("[node name=\"RoadGraph\"")
	text = _set_line(text, at, "points = ", "PackedVector3Array(%s)" % ", ".join(points))
	text = _set_line(text, at, "links = ", "PackedInt32Array(%s)" % ", ".join(links))
	print("RoadGraph: %d puntos (%d de la ciudad), %d conexiones" % [points.size(), points.size() - base_count, links.size() / 2])
	return text


func _next_top_node(text: String, from: int) -> int:
	var at: int = from
	while true:
		at = text.find("\n[node ", at + 1)
		if at < 0:
			return text.length()
		var line: String = text.substr(at + 1, text.find("\n", at + 1) - at - 1)
		if line.contains("parent=\".\""):
			return at + 1
	return text.length()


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


func _save(root_node: Node, path: String) -> void:
	_set_owner(root_node, root_node)
	var packed: PackedScene = PackedScene.new()
	var error: Error = packed.pack(root_node)
	if error == OK:
		var uid: int = ResourceLoader.get_resource_uid(path) if ResourceLoader.exists(path) else ResourceUID.INVALID_ID
		error = ResourceSaver.save(packed, path, ResourceSaver.FLAG_COMPRESS)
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
