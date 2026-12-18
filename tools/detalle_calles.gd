extends SceneTree
## Viste el asfalto y las esquinas: crea world/santa_monica/detalle_calles.tscn (instanciada en el nivel).
##    godot --headless --path . -s res://tools/detalle_calles.gd --quit-after 4000
##
## - Mallas rasantes (un material y un atlas, tools/detalle_calles/atlas.py) unidas por trozos de 60 m: una
##   llamada de dibujo por trozo. Cada pieza se apoya con rayos contra las mallas Asfalto_*; si alguna
##   esquina cae fuera o el suelo se quiebra, no se pone.
## - Botes y bolardos en las esquinas (MultiMesh por trozos de 120 m y una colisión por pieza), lejos de la
##   red de banquetas, del circuito de tráfico y de cualquier otra cosa.
## Repetible: siempre sale lo mismo (semilla fija). Sobrescribe la escena: no editarla a mano.

const OUT: String = "res://world/santa_monica/detalle_calles.tscn"
const MESH_DIR: String = "res://world/santa_monica/meshes/detalle/"
const ASPHALT_LAYER: int = 1 << 20
const CHUNK: float = 60.0
const PROP_CHUNK: float = 120.0
const LIFT: float = 0.012
enum Cell { COVER, GRATE, OIL_A, OIL_B, WEB, CRACK, TAR, PATCH, POTHOLE, SKID, ARROW, BOX, STOP, ARROW_RIGHT, DRIP, DUST }

var _space: PhysicsDirectSpaceState3D
var _rng: RandomNumberGenerator = RandomNumberGenerator.new()
var _chunks: Dictionary[Vector2i, SurfaceTool] = {}
var _paint: Dictionary[Vector2i, SurfaceTool] = {}
var _counts: Dictionary[int, int] = {}
var _curbs: int = 0
var _old_curbs: Dictionary[Vector2i, bool] = {}
var _taken: Array[Vector3] = []
var _points: PackedVector3Array
var _links: PackedInt32Array
var _walks: PackedVector3Array = PackedVector3Array()
var _route: PackedVector3Array = PackedVector3Array()
var _bins: Array[Transform3D] = []
var _bollards: Array[Transform3D] = []


func _init() -> void:
	_run.call_deferred()


func _run() -> void:
	_rng.seed = 2026
	var level: Node = (load("res://levels/santa_monica_alpha.tscn") as PackedScene).instantiate()
	for unused: String in ["PopulationManager", "MissionManager", "Player", "HUD", "TouchControls", "DetalleCalles", "SedanBase"]:
		if level.has_node(unused):
			level.get_node(unused).free()
	root.add_child(level)
	for node: Node in level.find_children("Asfalto_*", "MeshInstance3D", true, false):
		var source: MeshInstance3D = node as MeshInstance3D
		var body: StaticBody3D = StaticBody3D.new()
		body.collision_layer = ASPHALT_LAYER
		body.collision_mask = 0
		var shape: CollisionShape3D = CollisionShape3D.new()
		shape.shape = source.mesh.create_trimesh_shape()
		body.add_child(shape)
		root.add_child(body)
		body.global_transform = source.global_transform
	for _frame: int in 4:
		await physics_frame
	# Donde las calles ya traen su franja amarilla no se pone otra encima.
	for node: Node in level.find_children("Guarnicion", "MeshInstance3D", true, false):
		var strip: MeshInstance3D = node as MeshInstance3D
		for vertex: Vector3 in strip.mesh.get_faces():
			var at: Vector3 = strip.global_transform * vertex
			for x: int in range(-1, 2):
				for z: int in range(-1, 2):
					_old_curbs[Vector2i(roundi(at.x) + x, roundi(at.z) + z)] = true
	_space = root.get_world_3d().direct_space_state
	_points = level.get_node("RoadGraph").get("points") as PackedVector3Array
	_links = level.get_node("RoadGraph").get("links") as PackedInt32Array
	var walk_points: PackedVector3Array = level.get_node("SidewalkGraph").get("points") as PackedVector3Array
	var walk_links: PackedInt32Array = level.get_node("SidewalkGraph").get("links") as PackedInt32Array
	for index: int in walk_links:
		_walks.append(walk_points[index])
	var circuit: Path3D = level.get_node("TrafficCircuit") as Path3D
	for meter: int in int(circuit.curve.get_baked_length()):
		_route.append(circuit.to_global(circuit.curve.sample_baked(float(meter))))
	_place_route()
	_place_corners()
	_place_streets()
	_save()
	quit()


# --- Dónde va cada cosa -------------------------------------------------------------

func _place_streets() -> void:
	for index: int in range(0, _links.size(), 2):
		var from: Vector3 = _points[_links[index]]
		var to: Vector3 = _points[_links[index + 1]]
		var length: float = from.distance_to(to)
		if length < 1.0:
			continue
		var along: Vector3 = (to - from) / length
		var side: Vector3 = along.cross(Vector3.UP).normalized()
		var yaw: float = atan2(-along.x, -along.z)
		# Cada metro de calle tiene una probabilidad pequeña de llevar cada pieza.
		for step: int in int(length):
			var center: Vector3 = from + along * (float(step) + _rng.randf())
			var half: float = _half_width(center, side)
			if half < 1.6:
				continue
			var lane: float = _rng.randf_range(-half + 0.9, half - 0.9)
			var curb: float = (half - 0.75) * (1.0 if _rng.randf() < 0.5 else -1.0)
			var roll: float = _rng.randf()
			if roll < 0.030:
				_decal(Cell.COVER, center + side * _rng.randf_range(-0.5, 0.5) * half * 0.5, _rng.randf() * TAU, Vector2(0.72, 0.72), 1.0, 5.0)
			elif roll < 0.034:
				_decal(Cell.BOX, center + side * curb, yaw, Vector2(0.45, 0.45), 0.9, 2.0)
			elif roll < 0.115:
				_decal(Cell.OIL_A if _rng.randf() < 0.5 else Cell.OIL_B, center + side * lane, _rng.randf() * TAU, Vector2.ONE * _rng.randf_range(0.9, 2.4), _rng.randf_range(0.65, 1.0), 1.2)
			elif roll < 0.145:
				_decal(Cell.DRIP, center + side * half * 0.45 * signf(lane), yaw + _rng.randf_range(-0.05, 0.05), Vector2(1.6, _rng.randf_range(3.0, 6.0)), 0.6, 1.5)
			elif roll < 0.185:
				_decal(Cell.WEB, center + side * lane, _rng.randf() * TAU, Vector2.ONE * _rng.randf_range(1.6, 3.2), _rng.randf_range(0.7, 1.0), 1.6)
			elif roll < 0.235:
				_decal(Cell.CRACK, center + side * lane, yaw + (_rng.randf_range(-0.25, 0.25) if _rng.randf() < 0.6 else PI * 0.5), Vector2(1.7, _rng.randf_range(2.5, 4.5)), 0.95, 1.6)
			elif roll < 0.262:
				_decal(Cell.TAR, center + side * lane, yaw + (0.0 if _rng.randf() < 0.7 else PI * 0.5), Vector2(1.1, _rng.randf_range(2.6, 5.0)), 0.9, 1.6)
			elif roll < 0.283:
				_decal(Cell.PATCH, center + side * lane * 0.8, yaw, Vector2(_rng.randf_range(0.9, 2.0), _rng.randf_range(1.0, 3.4)), 0.85, 2.0)
			elif roll < 0.292:
				_decal(Cell.POTHOLE, center + side * lane * 0.8, _rng.randf() * TAU, Vector2.ONE * _rng.randf_range(0.6, 1.2), 1.0, 2.0)
			elif roll < 0.296:
				_decal(Cell.SKID, center + side * lane * 0.4, yaw + _rng.randf_range(-0.06, 0.06), Vector2(2.6, _rng.randf_range(4.0, 7.0)), 0.6, 2.5)
			elif roll < 0.36:
				_decal(Cell.DUST, center + side * curb * 1.02, yaw, Vector2(1.3, _rng.randf_range(2.0, 3.0)), 0.7, 1.0)


## Flechas y ALTO en el carril y el sentido que de verdad lleva el tráfico.
func _place_route() -> void:
	var next: int = 30
	var count: int = _route.size()
	while next < count - 12:
		var here: Vector3 = _route[next]
		var along: Vector3 = (_route[(next + 4) % count] - here).normalized()
		var later: Vector3 = (_route[(next + 34) % count] - _route[(next + 30) % count]).normalized()
		var yaw: float = atan2(-along.x, -along.z)
		var straight: float = along.dot((_route[next] - _route[next - 4]).normalized())
		if straight > 0.995:
			var turn: float = along.cross(later).y
			if along.dot(later) < 0.6 and turn < 0.0:
				_decal(Cell.ARROW_RIGHT, here, yaw, Vector2(1.5, 3.4), 0.9, 3.0)
			elif along.dot(later) < 0.6:
				_decal(Cell.STOP, here, yaw, Vector2(2.0, 2.6), 0.9, 3.0)
			else:
				_decal(Cell.ARROW, here, yaw, Vector2(1.7, 3.6), 0.85, 3.0)
			next += 58
		else:
			next += 6


func _place_corners() -> void:
	var degree: Dictionary[int, int] = {}
	for index: int in _links:
		degree[index] = degree.get(index, 0) + 1
	for index: int in range(0, _links.size(), 2):
		for flip: int in 2:
			var node: int = _links[index + flip]
			if degree[node] < 3:
				continue
			var origin: Vector3 = _points[node]
			_decal(Cell.COVER, origin + Vector3(_rng.randf_range(-0.8, 0.8), 0.0, _rng.randf_range(-0.8, 0.8)), _rng.randf() * TAU, Vector2(0.72, 0.72), 1.0, 5.0)
			var along: Vector3 = (_points[_links[index + 1 - flip]] - origin)
			along.y = 0.0
			along = along.normalized()
			var side: Vector3 = along.cross(Vector3.UP).normalized()
			for sign: float in [-1.0, 1.0]:
				# Coladera pegada a la guarnición, justo antes de la esquina.
				var grate_at: Vector3 = origin + along * 10.5
				var half: float = _half_width(grate_at, side * sign)
				if half > 1.6 and _rng.randf() < 0.55:
					_decal(Cell.GRATE, grate_at + side * sign * (half - 0.42), atan2(-along.x, -along.z) + PI * 0.5, Vector2(0.62, 0.62), 1.0, 6.0)
				if _rng.randf() < 0.75:
					_yellow_curb(origin, along, side * sign)
				# Bolardos: fila corta junto a la esquina.
				if _rng.randf() < 0.4:
					for step: int in 4:
						_prop(_bollards, origin + along * (6.2 + 1.35 * step), side * sign, 0.32, 0.12, 0.8, 1.2)
				if _rng.randf() < 0.45:
					_prop(_bins, origin + along * 12.5, side * sign, 0.55, 0.36, 1.1, 26.0)


# --- Geometría ------------------------------------------------------------------------

func _asphalt(point: Vector3) -> Dictionary:
	var query: PhysicsRayQueryParameters3D = PhysicsRayQueryParameters3D.create(point + Vector3.UP * 3.0, point + Vector3.DOWN * 3.0, ASPHALT_LAYER)
	query.hit_back_faces = true
	return _space.intersect_ray(query)


## Metros de asfalto desde `center` hacia `side` (0 si el centro no está sobre asfalto).
func _half_width(center: Vector3, side: Vector3) -> float:
	var reach: float = 0.0
	while reach < 9.0 and not _asphalt(center + side * reach).is_empty():
		reach += 0.2
	return reach - 0.2


func _decal(cell: Cell, center: Vector3, yaw: float, size: Vector2, strength: float, spacing: float) -> void:
	for other: Vector3 in _taken:
		if Vector2(other.x - center.x, other.z - center.z).length() < spacing:
			return
	var basis: Basis = Basis(Vector3.UP, yaw)
	var cuts: Vector2i = Vector2i(maxi(1, ceili(size.x / 1.1)), maxi(1, ceili(size.y / 1.1)))
	var grid: Array[Vector3] = []
	var normals: Array[Vector3] = []
	var ground: Dictionary = _asphalt(center)
	if ground.is_empty():
		return
	for row: int in cuts.y + 1:
		for column: int in cuts.x + 1:
			var local: Vector3 = Vector3((float(column) / cuts.x - 0.5) * size.x, 0.0, (float(row) / cuts.y - 0.5) * size.y)
			var hit: Dictionary = _asphalt(center + basis * local)
			if hit.is_empty():
				return
			grid.append((hit["position"] as Vector3) + Vector3.UP * LIFT)
			normals.append(hit["normal"] as Vector3)
			if (hit["normal"] as Vector3).dot(ground["normal"] as Vector3) < 0.99 or (hit["normal"] as Vector3).y < 0.9:
				return
	_taken.append(center)
	_counts[cell] = _counts.get(cell, 0) + 1
	var key: Vector2i = Vector2i(floori(center.x / CHUNK), floori(center.z / CHUNK))
	if not _chunks.has(key):
		_chunks[key] = SurfaceTool.new()
		_chunks[key].begin(Mesh.PRIMITIVE_TRIANGLES)
	var tool: SurfaceTool = _chunks[key]
	var corner: Vector2 = Vector2(cell % 4, cell / 4) * 0.25
	for row: int in cuts.y:
		for column: int in cuts.x:
			for step: Vector2i in [Vector2i(0, 0), Vector2i(1, 0), Vector2i(1, 1), Vector2i(0, 0), Vector2i(1, 1), Vector2i(0, 1)]:
				var at: Vector2i = Vector2i(column, row) + step
				var index: int = at.y * (cuts.x + 1) + at.x
				tool.set_color(Color(1.0, 1.0, 1.0, strength))
				tool.set_uv(corner + Vector2(float(at.x) / cuts.x, float(at.y) / cuts.y) * 0.25)
				tool.set_normal(normals[index])
				tool.set_tangent(Plane((basis.x - normals[index] * basis.x.dot(normals[index])).normalized(), 1.0))
				tool.add_vertex(grid[index])


## Guarnición amarilla (no estacionarse): tira pegada al canto real de la banqueta, de 4 a 12 m del cruce.
func _yellow_curb(origin: Vector3, along: Vector3, side: Vector3) -> void:
	var previous: Array[Vector3] = []
	var previous_half: float = 0.0
	for step: int in 17:
		var center: Vector3 = origin + along * (4.0 + 0.5 * step)
		var half: float = _half_width(center, side)
		var row: Array[Vector3] = []
		var mark: Vector3 = center + side * half
		if half > 1.6 and half < 8.5 and not _old_curbs.has(Vector2i(roundi(mark.x), roundi(mark.z))):
			# Afina el canto: _half_width avanza de 20 en 20 cm.
			for _try: int in 4:
				if not _asphalt(center + side * (half + 0.04)).is_empty():
					half += 0.04
			var edge: float = (_asphalt(center + side * half)["position"] as Vector3).y
			for out: float in [0.03, 0.16, 0.30, 0.44, 0.58]:
				var spot: Vector3 = center + side * (half + out)
				spot.y = edge
				var hit: Dictionary = _space.intersect_ray(PhysicsRayQueryParameters3D.create(spot + Vector3.UP * 0.8, spot + Vector3.DOWN * 0.5, 1))
				if hit.is_empty() or (hit["position"] as Vector3).y - edge > 0.3 or (hit["position"] as Vector3).y - edge < -0.05:
					break
				row.append((hit["position"] as Vector3) + (hit["normal"] as Vector3) * 0.012)
		if row.size() == 5 and previous.size() == 5 and absf(half - previous_half) < 0.3:
			_curbs += 1
			var key: Vector2i = Vector2i(floori(origin.x / CHUNK), floori(origin.z / CHUNK))
			if not _paint.has(key):
				_paint[key] = SurfaceTool.new()
				_paint[key].begin(Mesh.PRIMITIVE_TRIANGLES)
			for band: int in 4:
				var quad: Array[Vector3] = [previous[band], previous[band + 1], row[band + 1], row[band]]
				var normal: Vector3 = (quad[2] - quad[0]).cross(quad[1] - quad[0]).normalized()
				var order: Array[int] = [0, 1, 2, 0, 2, 3]
				if normal.y < 0.0:
					normal = -normal
					order = [0, 2, 1, 0, 3, 2]
				for index: int in order:
					_paint[key].set_color(Color(0.78, 0.46, 0.06))
					_paint[key].set_normal(normal)
					_paint[key].add_vertex(quad[index])
		previous = row
		previous_half = half


## Pone un objeto en la banqueta, `inset` metros dentro de la guarnición, si no estorba a nadie.
func _prop(list: Array[Transform3D], from: Vector3, side: Vector3, inset: float, radius: float, height: float, spacing: float) -> void:
	var half: float = _half_width(from, side)
	if half < 1.6 or half > 8.5:
		return
	var curb: Vector3 = _asphalt(from + side * half)["position"] as Vector3
	var spot: Vector3 = curb + side * (inset + 0.2)
	var query: PhysicsRayQueryParameters3D = PhysicsRayQueryParameters3D.create(spot + Vector3.UP * 1.5, spot + Vector3.DOWN * 1.0, 1)
	var hit: Dictionary = _space.intersect_ray(query)
	if hit.is_empty() or (hit["normal"] as Vector3).y < 0.97:
		return
	var rise: float = (hit["position"] as Vector3).y - curb.y
	if rise < 0.06 or rise > 0.35:
		return
	spot = hit["position"] as Vector3
	for other: Transform3D in list:
		if other.origin.distance_to(spot) < spacing:
			return
	for other: Transform3D in _bins + _bollards:
		if other.origin.distance_to(spot) < 1.1:
			return
	for index: int in range(0, _walks.size(), 2):
		if Geometry3D.get_closest_point_to_segment(spot, _walks[index], _walks[index + 1]).distance_to(spot) < radius + 0.45:
			return
	for point: Vector3 in _route:
		if Vector2(point.x - spot.x, point.z - spot.z).length() < 1.75 + radius:
			return
	var shape: CylinderShape3D = CylinderShape3D.new()
	shape.radius = radius + 0.2
	shape.height = height + 1.2
	var overlap: PhysicsShapeQueryParameters3D = PhysicsShapeQueryParameters3D.new()
	overlap.shape = shape
	overlap.transform = Transform3D(Basis.IDENTITY, spot + Vector3.UP * (shape.height * 0.5 + 0.12))
	overlap.collision_mask = 1
	if not _space.intersect_shape(overlap, 1).is_empty():
		return
	list.append(Transform3D(Basis(Vector3.UP, _rng.randf() * TAU if radius > 0.2 else 0.0), spot))


# --- Guardado ---------------------------------------------------------------------------

func _save() -> void:
	DirAccess.make_dir_recursive_absolute(MESH_DIR)
	for old: String in DirAccess.get_files_at(MESH_DIR):
		DirAccess.remove_absolute(MESH_DIR + old)
	var scene: Node3D = Node3D.new()
	scene.name = "DetalleCalles"
	var art: Node3D = _child(scene, Node3D.new(), "ArtRoot") as Node3D
	var material: Material = load("res://assets/materials/streets/detalle_calle.tres") as Material
	_save_chunks(art, "Detalle", _chunks, material)
	_save_chunks(art, "Guarnicion", _paint, load("res://assets/materials/streets/guarnicion_amarilla.tres") as Material)
	var bin_mesh: Mesh = ((load("res://assets/models/props/bote_basura.glb") as PackedScene).instantiate().find_children("*", "MeshInstance3D", true, false)[0] as MeshInstance3D).mesh
	_save_props(art, "Botes", _bins, _store(bin_mesh.duplicate() as Mesh, "bote"), 70.0)
	_save_props(art, "Bolardos", _bollards, _store(_make_bollard(), "bolardo"), 80.0)
	var body: StaticBody3D = _child(scene, StaticBody3D.new(), "Collision") as StaticBody3D
	for entry: Array in [["Bote", _bins, 0.29, 0.95], ["Bolardo", _bollards, 0.09, 0.82]]:
		var cylinder: CylinderShape3D = CylinderShape3D.new()
		cylinder.radius = entry[2]
		cylinder.height = entry[3]
		var number: int = 0
		for place: Transform3D in entry[1]:
			var shape: CollisionShape3D = _child(body, CollisionShape3D.new(), "%s_%03d" % [entry[0], number]) as CollisionShape3D
			shape.shape = cylinder
			shape.position = place.origin + Vector3.UP * cylinder.height * 0.5
			number += 1
	var packed: PackedScene = PackedScene.new()
	packed.pack(scene)
	var error: Error = ResourceSaver.save(packed, OUT)
	var names: Array = Cell.keys()
	for cell: int in _counts:
		print("  %s: %d" % [names[cell], _counts[cell]])
	print("detalle: %d trozos, %d tramos amarillos, %d botes, %d bolardos, %s" % [_chunks.size(), _curbs, _bins.size(), _bollards.size(), error_string(error)])


func _save_chunks(art: Node3D, group: String, chunks: Dictionary[Vector2i, SurfaceTool], material: Material) -> void:
	for key: Vector2i in chunks:
		chunks[key].index()
		var mesh: ArrayMesh = chunks[key].commit()
		mesh.surface_set_material(0, material)
		var node: MeshInstance3D = _child(art, MeshInstance3D.new(), "%s_%d_%d" % [group, key.x, key.y]) as MeshInstance3D
		node.mesh = _store(mesh, node.name) as Mesh
		node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		node.visibility_range_end = 135.0


func _child(parent: Node, node: Node, node_name: String) -> Node:
	node.name = node_name
	parent.add_child(node)
	node.owner = parent if parent.owner == null else parent.owner
	return node


func _store(resource: Resource, resource_name: String) -> Resource:
	var path: String = MESH_DIR + resource_name.to_lower() + ".res"
	ResourceSaver.save(resource, path, ResourceSaver.FLAG_COMPRESS)
	return load(path)


func _save_props(art: Node3D, group: String, places: Array[Transform3D], mesh: Resource, distance: float) -> void:
	var groups: Dictionary[Vector2i, Array] = {}
	for place: Transform3D in places:
		var key: Vector2i = Vector2i(floori(place.origin.x / PROP_CHUNK), floori(place.origin.z / PROP_CHUNK))
		if not groups.has(key):
			groups[key] = []
		groups[key].append(place)
	for key: Vector2i in groups:
		var multi: MultiMesh = MultiMesh.new()
		multi.transform_format = MultiMesh.TRANSFORM_3D
		multi.mesh = mesh as Mesh
		multi.instance_count = groups[key].size()
		var buffer: PackedFloat32Array = PackedFloat32Array()
		for place: Transform3D in groups[key]:
			var b: Basis = place.basis
			buffer.append_array([b.x.x, b.y.x, b.z.x, place.origin.x, b.x.y, b.y.y, b.z.y, place.origin.y, b.x.z, b.y.z, b.z.z, place.origin.z])
		multi.buffer = buffer
		var node: MultiMeshInstance3D = _child(art, MultiMeshInstance3D.new(), "%s_%d_%d" % [group, key.x, key.y]) as MultiMeshInstance3D
		node.multimesh = _store(multi, node.name) as MultiMesh
		node.visibility_range_end = distance + PROP_CHUNK * 0.5


## Bolardo de fierro: cuerpo, collarín y remate redondeado (perfil de revolución).
func _make_bollard() -> ArrayMesh:
	var profile: PackedVector2Array = PackedVector2Array([Vector2(0.115, 0.0), Vector2(0.115, 0.05), Vector2(0.085, 0.085), Vector2(0.072, 0.12), Vector2(0.062, 0.60),
		Vector2(0.078, 0.625), Vector2(0.078, 0.655), Vector2(0.058, 0.675), Vector2(0.074, 0.71), Vector2(0.074, 0.75), Vector2(0.052, 0.795), Vector2(0.0, 0.82)])
	var tool: SurfaceTool = SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	var sides: int = 14
	for ring: int in profile.size() - 1:
		for side: int in sides:
			var corners: Array[Vector3] = []
			for step: Vector2i in [Vector2i(0, 0), Vector2i(0, 1), Vector2i(1, 1), Vector2i(1, 0)]:
				var angle: float = TAU * float(side + step.x) / sides
				var at: Vector2 = profile[ring + step.y]
				corners.append(Vector3(cos(angle) * at.x, at.y, sin(angle) * at.x))
			for index: int in [0, 1, 2, 0, 2, 3]:
				tool.add_vertex(corners[index])
	tool.index()
	tool.generate_normals()
	var mesh: ArrayMesh = tool.commit()
	var iron: StandardMaterial3D = StandardMaterial3D.new()
	iron.albedo_color = Color(0.045, 0.05, 0.048)
	iron.metallic = 0.3
	iron.roughness = 0.48
	mesh.surface_set_material(0, iron)
	return mesh
