extends SceneTree
## Arbustos de los prados de la plaza: malla plaza_rosal (y su _lejos), la que ya usan los MultiMesh.
##   godot --headless --path . -s res://tools/build_arbustos.gd
## Solo cambia la malla: los sitios no se tocan. Mata de bugambilia: tallos que nacen juntos en el suelo, se
## abren y se vencen con su peso; cada uno tiene su largo, así la silueta nunca es una esfera. Hojas con las
## ramitas escaneadas de los árboles (ramitas.tres) y flores de tres brácteas en las puntas (flor.tres).

const OUT: String = "res://world/santa_monica/meshes/"
const STEMS: int = 34
const SEGMENTS: int = 6
const STEM_RADIUS: float = 0.013

var _rng: RandomNumberGenerator = RandomNumberGenerator.new()
var _stems: Array[PackedVector3Array] = []


func _init() -> void:
	_rng.seed = 83
	_grow()
	for far: bool in [false, true]:
		var mesh: ArrayMesh = ArrayMesh.new()
		if not far:
			_commit(mesh, _build_stems(), "corteza_cafe")
		_commit(mesh, _build_leaves(far), "ramitas")
		_commit(mesh, _build_flowers(far), "flor")
		mesh.resource_name = "PlazaRosal"
		var file: String = "plaza_rosal%s.res" % ("_lejos" if far else "")
		ResourceSaver.save(mesh, OUT + file, ResourceSaver.FLAG_COMPRESS)
		var triangles: int = 0
		for surface: int in mesh.get_surface_count():
			triangles += floori(mesh.surface_get_array_index_len(surface) / 3.0)
		print("%s: %d triángulos, caja %s" % [file, triangles, mesh.get_aabb()])
	quit()


func _commit(mesh: ArrayMesh, st: SurfaceTool, material: String) -> void:
	st.index()
	st.generate_tangents()
	st.commit(mesh)
	mesh.surface_set_material(mesh.get_surface_count() - 1, load("res://assets/materials/vegetation/%s.tres" % material) as Material)


func _scatter(amount: float) -> Vector3:
	return Vector3(_rng.randfn(), _rng.randfn(), _rng.randfn()) * amount


## Tallos: los de dentro suben, los de fuera se vencen. Un lado de la mata crece más que el otro.
func _grow() -> void:
	for stem: int in STEMS:
		var angle: float = TAU * (stem * 0.618 + _rng.randf_range(-0.08, 0.08))
		var spread: float = sqrt((stem + 0.5) / STEMS)
		var out: Vector3 = Vector3(cos(angle), 0.0, sin(angle))
		var reach: float = (1.0 + 0.2 * sin(angle + 0.6) + 0.14 * sin(angle * 3.0 + 1.1)) * _rng.randf_range(0.82, 1.1)
		var length: float = lerpf(0.86, 0.74, spread) * reach
		var dir: Vector3 = (Vector3.UP + out * spread * 1.15 + _scatter(0.1)).normalized()
		var at: Vector3 = out * 0.13 * spread + Vector3.DOWN * 0.12
		var points: PackedVector3Array = PackedVector3Array([at])
		for segment: int in SEGMENTS:
			at += dir * length / SEGMENTS
			points.append(at)
			dir = (dir + Vector3.DOWN * 0.13 * spread * segment * 0.5 + out * 0.05 + _scatter(0.09)).normalized()
		_stems.append(points)


## Luz que recibe un punto: dentro y abajo, menos.
func _light(p: Vector3) -> float:
	var outer: float = smoothstep(0.15, 0.85, Vector2(p.x, p.z).length() + maxf(p.y - 0.35, 0.0) * 0.7)
	return lerpf(0.42, 1.0, outer) * lerpf(0.65, 1.0, smoothstep(0.0, 0.7, p.y))


func _build_stems() -> SurfaceTool:
	var st: SurfaceTool = SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for points: PackedVector3Array in _stems:
		for k: int in points.size() - 1:
			for side: int in 3:
				for corner: Vector2i in [Vector2i(0, 0), Vector2i(1, 0), Vector2i(1, 1), Vector2i(0, 0), Vector2i(1, 1), Vector2i(0, 1)]:
					var angle: float = TAU * (side + corner.y) / 3.0
					var normal: Vector3 = Vector3(cos(angle), 0.0, sin(angle))
					var ring: int = k + corner.x
					st.set_color(Color.WHITE * _light(points[ring]))
					st.set_normal(normal)
					st.set_uv(Vector2((side + corner.y) / 3.0, ring * 0.2))
					st.add_vertex(points[ring] + normal * STEM_RADIUS * (1.0 - 0.6 * ring / SEGMENTS))
	return st


func _build_leaves(far: bool) -> SurfaceTool:
	var st: SurfaceTool = SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var index: int = 0
	for points: PackedVector3Array in _stems:
		for k: int in range(1, points.size()):
			for twig: int in 2:
				index += 1
				if far and index % 4 != 0:
					continue
				var along: Vector3 = (points[k] - points[k - 1]).normalized()
				var at: Vector3 = points[k - 1].lerp(points[k], _rng.randf())
				var out: Vector3 = (at * Vector3(1.0, 0.8, 1.0) + Vector3.UP * 0.12).normalized()
				# En la punta la ramita sigue al tallo; más abajo sale de lado.
				var tip: float = float(k) / SEGMENTS
				var dir: Vector3 = (along * lerpf(0.25, 0.9, tip) + out * 0.6 + _scatter(0.4)).normalized()
				dir = Vector3(dir.x, maxf(dir.y, -0.35), dir.z).normalized()
				var size: float = _rng.randf_range(0.28, 0.42) * (1.45 if far else 1.0)
				at -= dir * size * 0.15
				# Las de abajo no se hunden en el pasto.
				at.y = maxf(at.y, 0.03)
				var tone: float = _light(at + dir * size * 0.5) * _rng.randf_range(0.82, 1.08)
				var young: float = smoothstep(0.75, 1.0, tip) * 0.15
				var color: Color = Color((0.56 + young) * tone, (0.7 + young) * tone, 0.62 * tone, 1.0 if index % 2 == 0 or far else 0.0)
				var base_side: Vector3 = dir.cross(Vector3.UP if absf(dir.y) < 0.9 else Vector3.RIGHT).normalized()
				var spin: float = _rng.randf() * PI
				for plane: int in 2:
					_add_twig(st, at, dir, base_side.rotated(dir, spin + plane * PI * 0.46), size, 2 + _rng.randi() % 2, color, out)
	return st


func _add_twig(st: SurfaceTool, at: Vector3, up: Vector3, side: Vector3, size: float, cell: int, color: Color, out: Vector3) -> void:
	var origin: Vector2 = Vector2(cell % 2, floori(cell / 2.0)) * 0.5
	for corner: Vector2 in [Vector2(0, 1), Vector2(0, 0), Vector2(1, 0), Vector2(0, 1), Vector2(1, 0), Vector2(1, 1)]:
		st.set_color(color)
		st.set_normal((out + side * (corner.x - 0.5) * 0.9 + up * 0.25).normalized())
		st.set_uv(origin + corner * 0.496 + Vector2(0.002, 0.002))
		st.add_vertex(at + side * (corner.x - 0.5) * size + up * (1.0 - corner.y) * size)


## Racimos en las puntas y, algunos, a lo largo del último tramo.
func _build_flowers(far: bool) -> SurfaceTool:
	var st: SurfaceTool = SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for points: PackedVector3Array in _stems:
		for cluster: int in 2:
			var tip: float = SEGMENTS - cluster * _rng.randf_range(0.7, 1.3)
			var center: Vector3 = points[floori(tip)].lerp(points[ceili(tip)], fposmod(tip, 1.0))
			var out: Vector3 = (center + Vector3.UP * 0.15).normalized()
			center += out * 0.1
			for flower: int in (2 if far else 8):
				var at: Vector3 = center + _scatter(0.045 if far else 0.05) + out * 0.05
				var facing: Vector3 = (out + Vector3.UP * 0.3 + _scatter(0.45)).normalized()
				_add_flower(st, at, facing, _rng.randf_range(0.02, 0.031) * (3.0 if far else 1.0), _light(at))
	return st


## Tres brácteas abiertas alrededor del centro; de lejos, una sola pieza.
func _add_flower(st: SurfaceTool, at: Vector3, facing: Vector3, size: float, light: float) -> void:
	var base_side: Vector3 = facing.cross(Vector3.RIGHT if absf(facing.x) < 0.9 else Vector3.UP).normalized()
	var spin: float = _rng.randf() * TAU
	var tone: float = _rng.randf()
	for petal: int in 3:
		var side: Vector3 = base_side.rotated(facing, spin + petal * TAU / 3.0)
		var across: Vector3 = facing.cross(side) * 0.8
		var end: Vector3 = at + (side * 1.05 + facing * 0.35) * size * 1.15
		var middle: Vector3 = at + (side * 0.6 + facing * 0.3) * size
		for p: Vector3 in [at, middle + across * size, end, at, end, middle - across * size]:
			st.set_color(Color(light, clampf(tone + (0.25 if p == end else 0.0), 0.0, 1.0), 0.0))
			st.set_normal((facing + (p - at) / size * 0.4).normalized())
			st.set_uv(Vector2.ZERO)
			st.add_vertex(p)
