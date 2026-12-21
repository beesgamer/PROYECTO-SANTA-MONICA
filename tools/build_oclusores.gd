extends SceneTree
## Oclusores de cámara (OccluderInstance3D) para las zonas vestidas 1-5, sacados de la colisión real del nivel.
##
##   godot --headless --path . -s res://tools/build_oclusores.gd               (genera y añade «Oclusores» al nivel)
##   godot --headless --path . -s res://tools/build_oclusores.gd -- --prueba   (solo el mapa de depuración)
##
## Una celda de CELL m es «maciza» si: el primer impacto desde arriba es un edificio de `Manzanas` (no plaza ni
## Teatro), está a más de 2.5 m sobre el suelo, no cae en un InteriorZone y, desde dentro (a 1.2 m y a media altura),
## los rayos horizontales en 8 direcciones chocan contra edificios: así quedan fuera portales, pasajes, locales
## abiertos y patios techados. A todo hueco se le quita un margen de MARGIN m y la tapa queda ROOF_GAP m bajo el
## techo más bajo de la vecindad: el oclusor siempre queda dentro de volumen opaco, nunca tapa nada que se vea.
## Repetible: rehace `world/santa_monica/oclusores/` y la escena `oclusores.tscn`. Ejecutar después de cambiar
## edificios o colisiones de las zonas (lotes de calle, `place_calle.gd`, `build_sector.gd`).

const LEVEL: String = "res://levels/santa_monica_alpha.tscn"
const OUT_DIR: String = "res://world/santa_monica/oclusores/"
const OUT_SCENE: String = "res://world/santa_monica/oclusores.tscn"
const BACKUP: String = "res://tools/la_piedad/respaldo_antes_oclusores/"
const ZONES: PackedStringArray = ["Zone01Centro", "Zone02Cuestas", "Zone03RiberaPuente", "Zone04Poniente", "Zone05SantaAna"]
const SKIP_BLOCKS: PackedStringArray = ["Block_Centro_PlazaPrincipal", "Block_Centro_Teatro"]
const AREA_MIN: Vector2 = Vector2(-600.0, -500.0)
const AREA_MAX: Vector2 = Vector2(400.0, 500.0)
const CELL: float = 1.5
const MARGIN: float = 3.0
const MIN_HEIGHT: float = 2.5
const ROOF_GAP: float = 0.5
const STEP: float = 1.0
const INTERIOR_MARGIN: float = 4.0
const PROBE_LENGTH: float = 60.0
const MAX_RUN: int = 40

var _columns: int = 0
var _rows: int = 0
var _roof: PackedFloat32Array = PackedFloat32Array()
var _ground: PackedFloat32Array = PackedFloat32Array()
var _zone: PackedInt32Array = PackedInt32Array()
var _state: PackedByteArray = PackedByteArray()
var _info: Dictionary[int, int] = {}
var _level: Node
var _space: PhysicsDirectSpaceState3D
var _ray: PhysicsRayQueryParameters3D
var _tops: PackedFloat32Array = PackedFloat32Array()
var _scene_uid: String = ""

enum Cell { EMPTY, BUILDING, EXCLUDED, EXPOSED, SOLID }


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	var test_only: bool = OS.get_cmdline_user_args().has("--prueba")
	_level = (load(LEVEL) as PackedScene).instantiate()
	for unwanted: String in ["PopulationManager", "MissionManager", "Police", "Oclusores"]:
		if _level.has_node(unwanted):
			_level.get_node(unwanted).free()
	root.add_child(_level)
	for index: int in 5:
		await physics_frame
	_space = root.world_3d.direct_space_state
	_ray = PhysicsRayQueryParameters3D.new()
	_ray.collision_mask = 1
	_ray.hit_back_faces = true
	_ray.hit_from_inside = true
	_columns = ceili((AREA_MAX.x - AREA_MIN.x) / CELL)
	_rows = ceili((AREA_MAX.y - AREA_MIN.y) / CELL)
	var started: int = Time.get_ticks_msec()
	_scan()
	_exclude_interiors()
	_fill_ground()
	var candidates: PackedByteArray = _erode(Cell.BUILDING)
	_probe_enclosure(candidates)
	var solid: PackedByteArray = _erode(Cell.BUILDING)
	for index: int in solid.size():
		if solid[index] == 1 and candidates[index] == 1:
			_state[index] = Cell.SOLID
	print("Celdas: edificio %d, expuestas %d, macizas %d (%.1f s)" % [_count(Cell.BUILDING) + _count(Cell.SOLID), _count(Cell.EXPOSED), _count(Cell.SOLID), (Time.get_ticks_msec() - started) / 1000.0])
	_save_debug_image()
	if not test_only:
		_build_occluders()
	quit()


## Primer impacto desde arriba y suelo debajo de cada celda.
func _scan() -> void:
	var total: int = _columns * _rows
	_roof.resize(total)
	_ground.resize(total)
	_zone.resize(total)
	_state.resize(total)
	_ground.fill(NAN)
	_zone.fill(-1)
	for row: int in _rows:
		for column: int in _columns:
			var index: int = row * _columns + column
			var center: Vector2 = _center(column, row)
			var hit: Dictionary = _cast(Vector3(center.x, 160.0, center.y), Vector3(center.x, -60.0, center.y), [])
			if hit.is_empty():
				continue
			var kind: int = _classify(hit["collider"] as Object)
			if kind < 0:
				_ground[index] = (hit["position"] as Vector3).y
				continue
			_roof[index] = (hit["position"] as Vector3).y
			_zone[index] = kind & 0xFF
			_state[index] = Cell.EXCLUDED if kind >= 0x100 else Cell.BUILDING
			var exclude: Array[RID] = [(hit["collider"] as CollisionObject3D).get_rid()]
			for attempt: int in 8:
				var below: Dictionary = _cast(Vector3(center.x, (hit["position"] as Vector3).y - 0.01, center.y), Vector3(center.x, -60.0, center.y), exclude)
				if below.is_empty():
					break
				if _classify(below["collider"] as Object) < 0:
					_ground[index] = (below["position"] as Vector3).y
					break
				exclude.append((below["collider"] as CollisionObject3D).get_rid())


## -1 = no es edificio; si no, índice de zona (+0x100 si la manzana está excluida).
func _classify(collider: Object) -> int:
	var id: int = collider.get_instance_id()
	if _info.has(id):
		return _info[id]
	var result: int = -1
	var parts: PackedStringArray = String(_level.get_path_to(collider as Node)).split("/")
	if parts.size() > 2 and parts[1] == "Manzanas" and ZONES.has(parts[0]):
		result = ZONES.find(parts[0])
		if SKIP_BLOCKS.has(parts[2]):
			result |= 0x100
	_info[id] = result
	return result


func _exclude_interiors() -> void:
	var boxes: Array[AABB] = []
	for area: Node in _level.find_children("InteriorZone*", "Area3D", true, false):
		for shape_node: Node in (area as Node3D).find_children("*", "CollisionShape3D", true, false):
			var shape: CollisionShape3D = shape_node as CollisionShape3D
			if shape.shape is BoxShape3D:
				var size: Vector3 = (shape.shape as BoxShape3D).size
				boxes.append((shape.global_transform * AABB(-size * 0.5, size)).grow(INTERIOR_MARGIN))
	print("Interiores excluidos: %d" % boxes.size())
	for row: int in _rows:
		for column: int in _columns:
			var index: int = row * _columns + column
			if _state[index] != Cell.BUILDING:
				continue
			var center: Vector2 = _center(column, row)
			for box: AABB in boxes:
				if center.x >= box.position.x and center.x <= box.end.x and center.y >= box.position.z and center.y <= box.end.z:
					_state[index] = Cell.EXCLUDED
					break


## Bajo los edificios no siempre hay suelo: se toma el de la celda más cercana que lo tenga.
func _fill_ground() -> void:
	var queue: PackedInt32Array = PackedInt32Array()
	for index: int in _ground.size():
		if not is_nan(_ground[index]):
			queue.append(index)
	var head: int = 0
	while head < queue.size():
		var index: int = queue[head]
		head += 1
		var column: int = index % _columns
		var row: int = index / _columns
		for offset: Vector2i in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
			var c: int = column + offset.x
			var r: int = row + offset.y
			if c < 0 or r < 0 or c >= _columns or r >= _rows:
				continue
			var other: int = r * _columns + c
			if is_nan(_ground[other]):
				_ground[other] = _ground[index]
				queue.append(other)


## 1 donde la celda es del tipo pedido y no hay otra de distinto tipo a menos de MARGIN.
func _erode(kind: int) -> PackedByteArray:
	var reach: int = ceili(MARGIN / CELL)
	var offsets: Array[Vector2i] = []
	for dz: int in range(-reach, reach + 1):
		for dx: int in range(-reach, reach + 1):
			if Vector2(dx, dz).length() * CELL <= MARGIN + 0.01:
				offsets.append(Vector2i(dx, dz))
	var result: PackedByteArray = PackedByteArray()
	result.resize(_state.size())
	for row: int in range(reach, _rows - reach):
		for column: int in range(reach, _columns - reach):
			var index: int = row * _columns + column
			if _state[index] != kind and _state[index] != Cell.SOLID:
				continue
			var keep: int = 1
			for offset: Vector2i in offsets:
				var other: int = _state[(row + offset.y) * _columns + column + offset.x]
				if other != kind and other != Cell.SOLID:
					keep = 0
					break
			result[index] = keep
	return result


## Rayos horizontales desde dentro: si alguno sale a la calle o choca con algo que no es edificio, la celda queda
## «expuesta» (portal, pasaje, local abierto) y deja de contar como edificio.
func _probe_enclosure(candidates: PackedByteArray) -> void:
	var directions: Array[Vector3] = []
	for step: int in 8:
		directions.append(Vector3.FORWARD.rotated(Vector3.UP, TAU * step / 8.0))
	var probed: int = 0
	for index: int in candidates.size():
		if candidates[index] == 0:
			continue
		probed += 1
		var center: Vector2 = _center(index % _columns, index / _columns)
		var ground: float = _ground[index]
		var exposed: bool = false
		for height: float in [ground + 1.2, ground + 0.5 * (_roof[index] - ground)]:
			var origin: Vector3 = Vector3(center.x, height, center.y)
			for direction: Vector3 in directions:
				var hit: Dictionary = _cast(origin, origin + direction * PROBE_LENGTH, [])
				if hit.is_empty() or _classify(hit["collider"] as Object) < 0:
					exposed = true
					break
			if exposed:
				break
		if exposed:
			_state[index] = Cell.EXPOSED
			candidates[index] = 0
	print("Celdas sondeadas por dentro: %d" % probed)


func _build_occluders() -> void:
	DirAccess.make_dir_recursive_absolute(OUT_DIR)
	_tops.resize(_state.size())
	for index: int in _state.size():
		if _state[index] == Cell.SOLID:
			_tops[index] = _top_of(index)
			if _tops[index] - _ground[index] < MIN_HEIGHT:
				_state[index] = Cell.BUILDING
	var scene_root: Node3D = Node3D.new()
	scene_root.name = "Oclusores"
	var used: PackedByteArray = PackedByteArray()
	used.resize(_state.size())
	for zone_index: int in ZONES.size():
		var vertices: PackedVector3Array = PackedVector3Array()
		var indices: PackedInt32Array = PackedInt32Array()
		var boxes: int = 0
		for row: int in _rows:
			for column: int in _columns:
				var index: int = row * _columns + column
				if used[index] == 1 or not _usable(index, zone_index):
					continue
				var level: float = _tops[index]
				var width: int = 1
				while width < MAX_RUN and column + width < _columns and _same(row * _columns + column + width, zone_index, level, used):
					width += 1
				var depth: int = 1
				while depth < MAX_RUN and row + depth < _rows:
					var full: bool = true
					for dx: int in width:
						if not _same((row + depth) * _columns + column + dx, zone_index, level, used):
							full = false
							break
					if not full:
						break
					depth += 1
				var bottom: float = INF
				for dz: int in depth:
					for dx: int in width:
						var cell: int = (row + dz) * _columns + column + dx
						used[cell] = 1
						bottom = minf(bottom, _ground[cell])
				var low: Vector2 = _center(column, row) - Vector2.ONE * CELL * 0.5
				_add_box(vertices, indices, low, low + Vector2(width, depth) * CELL, bottom - 1.0, level)
				boxes += 1
		var path: String = OUT_DIR + ZONES[zone_index].to_snake_case() + ".res"
		if boxes == 0:
			if FileAccess.file_exists(path):
				DirAccess.remove_absolute(path)
			continue
		var occluder: ArrayOccluder3D = ArrayOccluder3D.new()
		occluder.set_arrays(vertices, indices)
		ResourceSaver.save(occluder, path)
		var instance: OccluderInstance3D = OccluderInstance3D.new()
		instance.name = ZONES[zone_index]
		instance.occluder = load(path) as ArrayOccluder3D
		scene_root.add_child(instance)
		instance.owner = scene_root
		print("%s: %d cajas, %d triángulos" % [ZONES[zone_index], boxes, indices.size() / 3])
	var packed: PackedScene = PackedScene.new()
	packed.pack(scene_root)
	var uid: int = ResourceLoader.get_resource_uid(OUT_SCENE) if ResourceLoader.exists(OUT_SCENE) else ResourceUID.INVALID_ID
	ResourceSaver.save(packed, OUT_SCENE)
	if uid == ResourceUID.INVALID_ID:
		uid = ResourceUID.create_id()
	ResourceSaver.set_uid(OUT_SCENE, uid)
	_scene_uid = ResourceUID.id_to_text(uid)
	scene_root.free()
	_update_level()


func _usable(index: int, zone_index: int) -> bool:
	return _state[index] == Cell.SOLID and _zone[index] == zone_index


func _same(index: int, zone_index: int, level: float, used: PackedByteArray) -> bool:
	return used[index] == 0 and _usable(index, zone_index) and _tops[index] == level


func _top_of(index: int) -> float:
	var lowest: float = INF
	var column: int = index % _columns
	var row: int = index / _columns
	for dz: int in range(-1, 2):
		for dx: int in range(-1, 2):
			lowest = minf(lowest, _roof[(row + dz) * _columns + column + dx])
	return floorf((lowest - ROOF_GAP) / STEP) * STEP


## Caja sin cara inferior (nunca se ve desde abajo).
func _add_box(vertices: PackedVector3Array, indices: PackedInt32Array, low: Vector2, high: Vector2, bottom: float, top: float) -> void:
	var base: int = vertices.size()
	for y: float in [bottom, top]:
		vertices.append(Vector3(low.x, y, low.y))
		vertices.append(Vector3(high.x, y, low.y))
		vertices.append(Vector3(high.x, y, high.y))
		vertices.append(Vector3(low.x, y, high.y))
	for quad: PackedInt32Array in [PackedInt32Array([4, 5, 6, 7]), PackedInt32Array([0, 1, 5, 4]), PackedInt32Array([1, 2, 6, 5]), PackedInt32Array([2, 3, 7, 6]), PackedInt32Array([3, 0, 4, 7])]:
		indices.append_array(PackedInt32Array([base + quad[0], base + quad[1], base + quad[2], base + quad[0], base + quad[2], base + quad[3]]))


func _update_level() -> void:
	var text: String = FileAccess.get_file_as_string(LEVEL)
	if not DirAccess.dir_exists_absolute(BACKUP):
		DirAccess.make_dir_recursive_absolute(BACKUP)
		var copy: FileAccess = FileAccess.open(BACKUP + "santa_monica_alpha.tscn", FileAccess.WRITE)
		copy.store_string(text)
		copy.close()
	if not text.contains("id=\"oclusores\"]"):
		var line_end: int = text.find("\n", text.rfind("[ext_resource"))
		text = text.insert(line_end + 1, "[ext_resource type=\"PackedScene\" uid=\"%s\" path=\"%s\" id=\"oclusores\"]\n" % [_scene_uid, OUT_SCENE])
	if not text.contains("[node name=\"Oclusores\" parent=\".\""):
		var after: int = text.find("\n\n", text.find("[node name=\"Zone05SantaAna\" parent=\".\""))
		text = text.insert(after, "\n\n[node name=\"Oclusores\" parent=\".\" unique_id=%d instance=ExtResource(\"oclusores\")]" % (randi() & 0x7FFFFFFF))
	var file: FileAccess = FileAccess.open(LEVEL, FileAccess.WRITE)
	file.store_string(text)
	file.close()


func _save_debug_image() -> void:
	var image: Image = Image.create(_columns, _rows, false, Image.FORMAT_RGB8)
	var colors: Array[Color] = [Color(0.1, 0.1, 0.1), Color(0.55, 0.55, 0.55), Color(0.2, 0.3, 0.9), Color(0.9, 0.2, 0.2), Color(0.2, 0.8, 0.3)]
	for index: int in _state.size():
		image.set_pixel(index % _columns, index / _columns, colors[_state[index]])
	var path: String = OS.get_environment("OCLUSORES_MAPA")
	if not path.is_empty():
		image.save_png(path)


func _cast(from: Vector3, to: Vector3, exclude: Array[RID]) -> Dictionary:
	_ray.from = from
	_ray.to = to
	_ray.exclude = exclude
	return _space.intersect_ray(_ray)


func _center(column: int, row: int) -> Vector2:
	return AREA_MIN + Vector2(column + 0.5, row + 0.5) * CELL


func _count(kind: int) -> int:
	return _state.count(kind)
