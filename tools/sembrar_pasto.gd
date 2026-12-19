extends SceneTree
## Siembra matas de pasto (MultiMesh) sobre las mallas Tierra_* de cada zona, en trozos de
## CHUNK metros con distancia de visión corta. Repetible: sustituye lo que sembró antes.
##    godot --headless --path . -s res://tools/sembrar_pasto.gd
## Después: python3 tools/sanear_zonas.py (no hace falta si solo se siembra: ya guarda aparte).

const ZONES: PackedStringArray = ["zone_01_centro", "zone_02_cuestas", "zone_03_ribera_puente"]
const CHUNK: float = 18.0
const PER_M2: float = 15.0
## Las riberas son enormes y se ven de lejos: menos matas, más grandes.
const BANK_AREA: float = 1200.0
const BANK_PER_M2: float = 3.0
const RANGE: float = 42.0
## Distancia mínima al borde de la tierra.
const EDGE: float = 0.17
const OUT: String = "res://world/santa_monica/multimesh/"
const HOLDER: String = "PastoSembrado"
const STREET_DATA: String = "res://tools/la_piedad/datos/"
## Franja sin pasto alrededor de cada edificio: crecía dentro de los locales y en sus puertas.
const LOT_MARGIN: float = 0.9

var _lots: Array[PackedVector2Array] = []
var _lot_bounds: Array[Rect2] = []


func _init() -> void:
	_run.call_deferred()


func _run() -> void:
	_read_lots()
	var tuft: ArrayMesh = _tuft()
	ResourceSaver.save(tuft, OUT + "mata_pasto.res", ResourceSaver.FLAG_COMPRESS)
	tuft = load(OUT + "mata_pasto.res") as ArrayMesh
	for zone_name: String in ZONES:
		var path: String = "res://world/santa_monica/%s.tscn" % zone_name
		var zone: Node3D = (load(path) as PackedScene).instantiate(PackedScene.GEN_EDIT_STATE_MAIN) as Node3D
		var ground: Node = zone.get_node("Suelo/ArtRoot")
		if ground.has_node(HOLDER):
			var old: Node = ground.get_node(HOLDER)
			ground.remove_child(old)
			old.free()
		var holder: Node3D = Node3D.new()
		holder.name = HOLDER
		ground.add_child(holder)
		holder.owner = zone
		var total: int = 0
		for child: Node in ground.get_children():
			var source: MeshInstance3D = child as MeshInstance3D
			if source != null and source.name.begins_with("Tierra_"):
				total += _seed(source, holder, zone, tuft, zone_name)
		var packed: PackedScene = PackedScene.new()
		packed.pack(zone)
		var uid: int = ResourceLoader.get_resource_uid(path)
		var error: Error = ResourceSaver.save(packed, path)
		if uid != ResourceUID.INVALID_ID:
			ResourceSaver.set_uid(path, uid)  # el nivel la referencia por UID
		print("%s: %d matas en %d trozos, %s" % [zone_name, total, holder.get_child_count(), error_string(error)])
		zone.free()
	quit()


func _seed(source: MeshInstance3D, holder: Node3D, zone: Node, tuft: ArrayMesh, zone_name: String) -> int:
	var faces: PackedVector3Array = source.mesh.get_faces()
	var rng: RandomNumberGenerator = RandomNumberGenerator.new()
	rng.seed = hash(zone_name + String(source.name))
	var area: float = 0.0
	for i: int in range(0, faces.size(), 3):
		area += (faces[i + 1] - faces[i]).cross(faces[i + 2] - faces[i]).length() * 0.5
	var is_bank: bool = area > BANK_AREA
	var density: float = BANK_PER_M2 if is_bank else PER_M2
	var chunks: Dictionary[Vector2i, PackedFloat32Array] = {}
	var total: int = 0
	for i: int in range(0, faces.size(), 3):
		var a: Vector3 = faces[i]
		var b: Vector3 = faces[i + 1] - a
		var c: Vector3 = faces[i + 2] - a
		var cross: Vector3 = b.cross(c)
		if cross.length_squared() < 1e-8 or absf(cross.normalized().y) < 0.5:
			continue
		var wanted: float = cross.length() * 0.5 * density
		var count: int = floori(wanted) + (1 if rng.randf() < wanted - floorf(wanted) else 0)
		for k: int in count:
			var u: float = rng.randf()
			var v: float = rng.randf()
			if u + v > 1.0:
				u = 1.0 - u
				v = 1.0 - v
			var at: Vector3 = source.transform * (a + b * u + c * v)
			if at.y < 0.15:
				continue  # bajo el agua
			if not is_bank and not _is_inside(faces, (at - source.position), EDGE):
				continue  # la mata se saldría sobre la guarnición
			var size: float = rng.randf_range(0.7, 1.25) * (1.9 if is_bank else 1.0)
			var basis: Basis = Basis(Vector3.UP, rng.randf() * TAU).scaled(Vector3(size, size * rng.randf_range(0.6, 1.2), size))
			if _is_built(Vector2(at.x, at.z)):
				continue
			var key: Vector2i = Vector2i(floori(at.x / CHUNK), floori(at.z / CHUNK))
			if not chunks.has(key):
				chunks[key] = PackedFloat32Array()
			chunks[key].append_array(PackedFloat32Array([
				basis.x.x, basis.y.x, basis.z.x, at.x, basis.x.y, basis.y.y, basis.z.y, at.y - 0.01,
				basis.x.z, basis.y.z, basis.z.z, at.z]))
			total += 1
	for key: Vector2i in chunks:
		var data: PackedFloat32Array = chunks[key]
		# Centrado en su trozo para que la distancia de visión se mida desde ahí.
		var center: Vector3 = Vector3((key.x + 0.5) * CHUNK, data[7], (key.y + 0.5) * CHUNK)
		for i: int in range(0, data.size(), 12):
			data[i + 3] -= center.x
			data[i + 7] -= center.y
			data[i + 11] -= center.z
		var multimesh: MultiMesh = MultiMesh.new()
		multimesh.transform_format = MultiMesh.TRANSFORM_3D
		multimesh.mesh = tuft
		@warning_ignore("integer_division")
		multimesh.instance_count = data.size() / 12
		multimesh.buffer = data
		var file: String = "%spasto_%s_%s_%d_%d.res" % [OUT, zone_name, String(source.name).to_lower(), key.x, key.y]
		ResourceSaver.save(multimesh, file, ResourceSaver.FLAG_COMPRESS)
		var node: MultiMeshInstance3D = MultiMeshInstance3D.new()
		node.name = "%s_%d_%d" % [source.name, key.x, key.y]
		node.multimesh = load(file) as MultiMesh
		node.position = center
		node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		node.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
		node.visibility_range_end = RANGE
		node.visibility_range_end_margin = 4.0
		holder.add_child(node, true)
		node.owner = zone
	return total


## Plantas de los edificios de calle, en el plano del suelo y ensanchadas LOT_MARGIN.
func _read_lots() -> void:
	for file: String in DirAccess.get_files_at(STREET_DATA):
		if not file.begins_with("calle_") or not file.ends_with(".json"):
			continue
		var data: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(STREET_DATA + file)) as Dictionary
		for lot: Dictionary in data.get("negocios", []):
			var at: Array = lot["p"]
			var yaw: float = float(lot["yaw"])
			var outline: PackedVector2Array = PackedVector2Array()
			for corner: Array in lot["planta"]:
				var point: Vector3 = Vector3(-float(corner[0]), 0.0, float(corner[1])).rotated(Vector3.UP, yaw)
				outline.append(Vector2(point.x + float(at[0]), point.z + float(at[2])))
			if Geometry2D.is_polygon_clockwise(outline):
				outline.reverse()
			for wide: PackedVector2Array in Geometry2D.offset_polygon(outline, LOT_MARGIN):
				var bounds: Rect2 = Rect2(wide[0], Vector2.ZERO)
				for point: Vector2 in wide:
					bounds = bounds.expand(point)
				_lots.append(wide)
				_lot_bounds.append(bounds)


func _is_built(at: Vector2) -> bool:
	for index: int in _lots.size():
		if _lot_bounds[index].has_point(at) and Geometry2D.is_point_in_polygon(at, _lots[index]):
			return true
	return false


## Tres planos cruzados de 0.42 × 0.17 m: pasto podado de camellón.
func _tuft() -> ArrayMesh:
	var st: SurfaceTool = SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for k: int in 3:
		var side: Vector3 = Vector3.RIGHT.rotated(Vector3.UP, PI * k / 3.0) * 0.21
		var lean: Vector3 = Vector3.FORWARD.rotated(Vector3.UP, PI * k / 3.0) * 0.04
		var corners: Array[Vector3] = [-side, side, side + lean + Vector3.UP * 0.17, -side + lean + Vector3.UP * 0.17]
		var uvs: Array[Vector2] = [Vector2(0, 1), Vector2(1, 1), Vector2(1, 0), Vector2(0, 0)]
		for index: int in [0, 1, 2, 0, 2, 3]:
			st.set_uv(uvs[index])
			st.set_normal(Vector3.UP)  # se ilumina como el suelo, sin caras negras
			st.set_color(Color.WHITE)
			st.add_vertex(corners[index])
	st.generate_tangents()
	var mesh: ArrayMesh = st.commit()
	mesh.surface_set_material(0, load("res://assets/materials/vegetation/pasto.tres") as Material)
	return mesh


## true si los cuatro puntos a `margin` metros de `at` caen también sobre la tierra (en planta).
static func _is_inside(faces: PackedVector3Array, at: Vector3, margin: float) -> bool:
	for step: Vector2 in [Vector2(margin, 0), Vector2(-margin, 0), Vector2(0, margin), Vector2(0, -margin)]:
		var point: Vector2 = Vector2(at.x, at.z) + step
		var found: bool = false
		for i: int in range(0, faces.size(), 3):
			if Geometry2D.point_is_inside_triangle(point, Vector2(faces[i].x, faces[i].z), Vector2(faces[i + 1].x, faces[i + 1].z), Vector2(faces[i + 2].x, faces[i + 2].z)):
				found = true
				break
		if not found:
			return false
	return true
