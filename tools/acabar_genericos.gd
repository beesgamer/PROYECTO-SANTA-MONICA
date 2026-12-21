extends SceneTree
## Acabado de los volúmenes genéricos de las manzanas (los que aún no tienen fachada modelada):
## 1. UV2 en muros = ((altura sobre la banqueta + 2) / 18, distancia al remate / 18), para que
##    fachada_generica.gdshader ensucie el pie y el alero igual que en las calles modeladas.
## 2. Puertas, ventanas y cortinas (Detalles): eran un plano a 5 cm del muro. Se les añade marco con
##    grueso, repisa y, en las ventanas, travesaño: el vano queda hundido 8 cm respecto al marco.
##    godot --headless --path . -s res://tools/acabar_genericos.gd [-- --forzar]
## Ejecutarlo después de place_calle.gd -- manzana y de resolver_zfighting.gd. Se puede repetir: salta las
## mallas ya acabadas (metadato "acabado"). --forzar rehace solo los muros: en Detalles duplicaría los marcos.

const MESHES: String = "res://world/santa_monica/meshes/"
const ZONES: Dictionary[String, String] = {"centro": "zone_01_centro", "cuestas": "zone_02_cuestas", "ribera": "zone_03_ribera_puente",
	"poniente": "zone_04_poniente", "santaana": "zone_05_santa_ana"}
## Carpetas de mallas: las de las zonas 1 a 3 y las del sector 05_04 (tools/build_sector.gd).
const MESH_FOLDERS: PackedStringArray = ["res://world/santa_monica/meshes/", "res://world/santa_monica/meshes/sector_05_04/"]
const GENERIC: String = "res://assets/materials/world/fachada_generica.tres"
const GLASS: Vector3 = Vector3(0.17, 0.2, 0.24)
const DOOR: Vector3 = Vector3(0.33, 0.22, 0.15)
const SHUTTER: Vector3 = Vector3(0.45, 0.46, 0.47)
const FRAME_WIDTH: float = 0.1
const FRAME_DEPTH: float = 0.08
const METERS: float = 18.0

var _space: PhysicsDirectSpaceState3D
var _ground: Dictionary[Vector3i, float] = {}


func _init() -> void:
	_run.call_deferred()


func _run() -> void:
	var force: bool = OS.get_cmdline_user_args().has("--forzar")
	var zones: Dictionary[String, Node3D] = {}
	for key: String in ZONES:
		var zone: Node3D = (load("res://world/santa_monica/%s.tscn" % ZONES[key]) as PackedScene).instantiate() as Node3D
		zones[key] = zone
		# Solo el suelo: los rayos no deben dar en toldos, balcones ni techos.
		var blocks: Node = zone.get_node("Manzanas")
		var places: Dictionary[String, Vector3] = {}
		for block: Node in blocks.get_children():
			places[String(block.name).to_lower()] = (block as Node3D).position
		zone.set_meta(&"places", places)
		zone.remove_child(blocks)
		blocks.free()
		if zone.has_node("Interiores"):
			var interiors: Node = zone.get_node("Interiores")
			zone.remove_child(interiors)
			interiors.free()
		root.add_child(zone)
	await physics_frame
	await physics_frame
	_space = root.world_3d.direct_space_state
	var regex: RegEx = RegEx.create_from_string("^block_(centro|cuestas|ribera|poniente|santaana)_\\d+(_detalles)?$")
	var done: int = 0
	var frames: int = 0
	for folder: String in MESH_FOLDERS:
		for file: String in DirAccess.get_files_at(folder):
			var found: RegExMatch = regex.search(file.get_basename())
			if found == null or not zones.has(found.get_string(1)):
				continue
			var result: Array[int] = _finish(folder + file, found, zones, force)
			done += result[0]
			frames += result[1]
	print("acabados %d volúmenes, %d vanos con marco" % [done, frames])
	quit()


## Acaba una malla: [1 si se guardó, vanos con marco].
func _finish(path: String, found: RegExMatch, zones: Dictionary[String, Node3D], force: bool) -> Array[int]:
	var mesh: ArrayMesh = load(path) as ArrayMesh
	if mesh == null or mesh.get_surface_count() == 0 or (mesh.has_meta(&"acabado") and not force):
		return [0, 0]
	var places: Dictionary[String, Vector3] = zones[found.get_string(1)].get_meta(&"places")
	var block_name: String = path.get_file().get_basename().trim_suffix("_detalles")
	if not places.has(block_name):
		return [0, 0]
	var origin: Vector3 = places[block_name]
	var is_details: bool = not found.get_string(2).is_empty()
	if is_details and mesh.has_meta(&"acabado"):
		return [0, 0]
	var frames: int = 0
	var finished: ArrayMesh = ArrayMesh.new()
	for surface: int in mesh.get_surface_count():
		if is_details:
			frames += _add_details(mesh, surface, origin, finished)
		else:
			_add_walls(mesh, surface, origin, finished)
	finished.set_meta(&"acabado", true)
	finished.resource_name = mesh.resource_name
	ResourceSaver.save(finished, path, ResourceSaver.FLAG_COMPRESS)
	return [1, frames]


func _ground_at(point: Vector3) -> float:
	var key: Vector3i = Vector3i((point * Vector3(2.0, 0.0, 2.0)).round())
	if not _ground.has(key):
		var query: PhysicsRayQueryParameters3D = PhysicsRayQueryParameters3D.create(Vector3(point.x, 60.0, point.z), Vector3(point.x, -10.0, point.z), PhysicsLayers.WORLD)
		var hit: Dictionary = _space.intersect_ray(query)
		_ground[key] = (hit["position"] as Vector3).y if not hit.is_empty() else -INF
	return _ground[key]


## Muros: cada vértice con su altura sobre el suelo de delante y lo que falta hasta el borde de su paño.
func _add_walls(mesh: ArrayMesh, surface: int, origin: Vector3, into: ArrayMesh) -> void:
	var arrays: Array = mesh.surface_get_arrays(surface)
	var vertices: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	var normals: PackedVector3Array = arrays[Mesh.ARRAY_NORMAL]
	var tops: Dictionary[Vector3i, float] = {}
	for vertex: Vector3 in vertices:
		var key: Vector3i = Vector3i((vertex * Vector3(50.0, 0.0, 50.0)).round())
		tops[key] = maxf(tops.get(key, -INF), vertex.y)
	var measures: PackedVector2Array = PackedVector2Array()
	for index: int in vertices.size():
		var vertex: Vector3 = vertices[index]
		if absf(normals[index].y) > 0.5:
			measures.append(Vector2.ZERO)
			continue
		var ground: float = _ground_at(origin + vertex + normals[index] * 0.5)
		# Sin suelo delante (patio interior o medianera): sin suciedad de pie.
		var height: float = origin.y + vertex.y - ground if ground > -INF else 12.0
		var top: float = tops[Vector3i((vertex * Vector3(50.0, 0.0, 50.0)).round())]
		measures.append(Vector2(clampf((height + 2.0) / METERS, 0.002, 1.0), clampf((top - vertex.y) / METERS, 0.0, 1.0)))
	arrays[Mesh.ARRAY_TEX_UV2] = measures
	into.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	into.surface_set_material(into.get_surface_count() - 1, load(GENERIC) as Material)


func _add_details(mesh: ArrayMesh, surface: int, _origin: Vector3, into: ArrayMesh) -> int:
	var arrays: Array = mesh.surface_get_arrays(surface)
	var vertices: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	var normals: PackedVector3Array = arrays[Mesh.ARRAY_NORMAL]
	var colors: PackedColorArray = arrays[Mesh.ARRAY_COLOR]
	var indices: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
	var tool: SurfaceTool = SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	# Los vanos con arco son un rectángulo y un abanico: se agrupan los triángulos que comparten plano y vértices.
	var count: int = indices.size() if not indices.is_empty() else vertices.size()
	var openings: Dictionary[String, Array] = {}
	for t: int in range(0, count, 3):
		var ids: Array[int] = []
		for k: int in 3:
			ids.append(indices[t + k] if not indices.is_empty() else t + k)
			tool.set_normal(normals[ids[k]])
			tool.set_color(colors[ids[k]])
			tool.set_uv2(Vector2.ZERO)
			tool.add_vertex(vertices[ids[k]])
		var normal: Vector3 = normals[ids[0]]
		var tint: Vector3 = Vector3(colors[ids[0]].r, colors[ids[0]].g, colors[ids[0]].b)
		if absf(normal.y) > 0.5 or minf(tint.distance_to(GLASS), minf(tint.distance_to(DOOR), tint.distance_to(SHUTTER))) > 0.03:
			continue
		var side: Vector3 = Vector3.UP.cross(normal).normalized()
		var points: Array = [vertices[ids[0]], vertices[ids[1]], vertices[ids[2]]]
		var merged: bool = false
		for key: String in openings:
			var opening: Array = openings[key]
			if (opening[0] as Vector3).dot(normal) > 0.999 and _touch(opening[1], points):
				(opening[1] as Array).append_array(points)
				merged = true
				break
		if not merged:
			openings[str(t)] = [normal, points, side, tint]
	for key: String in openings:
		_frame(tool, openings[key])
	tool.index()
	tool.set_material(load(GENERIC) as Material)
	tool.commit(into)
	return openings.size()


func _touch(a: Array, b: Array) -> bool:
	var shared: int = 0
	for p: Vector3 in b:
		for q: Vector3 in a:
			if p.distance_squared_to(q) < 1e-5:
				shared += 1
				break
	return shared >= 1


func _frame(tool: SurfaceTool, opening: Array) -> void:
	var normal: Vector3 = opening[0]
	var side: Vector3 = opening[2]
	var tint: Vector3 = opening[3]
	var low: Vector2 = Vector2(INF, INF)
	var high: Vector2 = Vector2(-INF, -INF)
	var depth: float = 0.0
	for p: Vector3 in opening[1] as Array:
		var q: Vector2 = Vector2(p.dot(side), p.y)
		low = low.min(q)
		high = high.max(q)
		depth = p.dot(normal)
	var at: Callable = func(u: float, y: float, d: float) -> Vector3: return side * u + Vector3.UP * y + normal * (depth + d)
	var trim: Color = Color(0.5, 0.36, 0.27)
	var metal: Color = Color(0.3, 0.3, 0.3)
	var w: float = FRAME_WIDTH
	var is_window: bool = tint.distance_to(GLASS) < 0.03 and low.y > -INF
	_box(tool, at, Vector2(low.x - w, low.y), Vector2(low.x, high.y + w), -0.05, FRAME_DEPTH, trim, normal, side)
	_box(tool, at, Vector2(high.x, low.y), Vector2(high.x + w, high.y + w), -0.05, FRAME_DEPTH, trim, normal, side)
	_box(tool, at, Vector2(low.x, high.y), Vector2(high.x, high.y + w), -0.05, FRAME_DEPTH, trim, normal, side)
	if is_window:
		_box(tool, at, Vector2(low.x - w - 0.04, low.y - 0.1), Vector2(high.x + w + 0.04, low.y), -0.05, FRAME_DEPTH + 0.05, trim, normal, side)
		var c: float = (low.x + high.x) * 0.5
		_box(tool, at, Vector2(c - 0.025, low.y), Vector2(c + 0.025, high.y), 0.0, 0.03, metal, normal, side)
		var m: float = lerpf(low.y, high.y, 0.68)
		_box(tool, at, Vector2(low.x, m - 0.025), Vector2(high.x, m + 0.025), 0.0, 0.028, metal, normal, side)


func _box(tool: SurfaceTool, at: Callable, low: Vector2, high: Vector2, d0: float, d1: float, color: Color, normal: Vector3, side: Vector3) -> void:
	var q: Array[Vector3] = [at.call(low.x, low.y, d1), at.call(high.x, low.y, d1), at.call(high.x, high.y, d1), at.call(low.x, high.y, d1),
		at.call(low.x, low.y, d0), at.call(high.x, low.y, d0), at.call(high.x, high.y, d0), at.call(low.x, high.y, d0)]
	for face: Array in [[0, 1, 2, 3, normal], [0, 4, 7, 3, -side], [1, 5, 6, 2, side], [3, 2, 6, 7, Vector3.UP], [0, 1, 5, 4, Vector3.DOWN]]:
		var a: Vector3 = q[face[0]]
		var b: Vector3 = q[face[1]]
		var c: Vector3 = q[face[2]]
		var d: Vector3 = q[face[3]]
		var out: Vector3 = face[4]
		# Godot: cara visible en sentido horario.
		var order: Array[Vector3] = [a, b, c, a, c, d]
		if (b - a).cross(c - a).dot(out) > 0.0:
			order = [a, c, b, a, d, c]
		for p: Vector3 in order:
			tool.set_normal(out)
			tool.set_color(color)
			tool.set_uv2(Vector2.ZERO)
			tool.add_vertex(p)
