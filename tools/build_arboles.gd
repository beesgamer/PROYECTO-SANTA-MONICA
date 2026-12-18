extends SceneTree
## Árboles de calles, plaza y ribera: mallas plaza_laurel, plaza_arbol_a y plaza_arbol_b (y sus _lejos),
## las que ya usan los MultiMesh. Solo cambia la malla: los sitios y las colisiones no se tocan.
##   godot --headless --path . -s res://tools/build_arboles.gd
## - Ramas: colonización del espacio (cada rama crece hacia la luz libre de la copa) con grosor por
##   la suma de sus hijas. La copa es un conjunto irregular de lóbulos, nunca una esfera.
## - Corteza: UV en metros, con un número entero de vueltas (no se estira ni deja costura).
## - Hojas: cartas cruzadas con ramitas_*.png en las puntas. COLOR.rgb = oclusión dentro de la copa;
##   COLOR.a >= 0.5 = esa carta proyecta sombra.

const OUT: String = "res://world/santa_monica/meshes/"
const LEAVES: String = "res://assets/materials/vegetation/ramitas.tres"
## Metros de corteza que cubre una repetición de la textura.
const BARK_TILE: float = 0.7
const STEP: float = 0.21

class Species:
	var file: String
	var seed_value: int
	var trunk_height: float
	var trunk_radius: float
	var bark: String
	## Lóbulos de la copa: centro y semiejes.
	var lobes: Array[AABB]
	var attractors: int
	var twig_size: Vector2
	## Celdas del atlas de ramitas (0 y 1 ficus, 2 y 3 almez).
	var cells: PackedInt32Array
	var twigs: int
	var tint: Color

var _rng: RandomNumberGenerator = RandomNumberGenerator.new()
var _points: PackedVector3Array
var _parents: PackedInt32Array
var _radii: PackedFloat32Array


func _init() -> void:
	for species: Species in _species():
		_rng.seed = species.seed_value
		_grow(species)
		for far: bool in [false, true]:
			var mesh: ArrayMesh = _build(species, far)
			var file: String = OUT + species.file + ("_lejos" if far else "") + ".res"
			mesh.resource_name = species.file.to_pascal_case()
			ResourceSaver.save(mesh, file, ResourceSaver.FLAG_COMPRESS)
			var tris: int = 0
			for s: int in mesh.get_surface_count():
				tris += mesh.surface_get_array_index_len(s) / 3 if mesh.surface_get_array_index_len(s) > 0 else mesh.surface_get_array_len(s) / 3
			print("%s: %d nudos, %d triángulos, caja %s" % [file.get_file(), _points.size(), tris, mesh.get_aabb()])
	quit()


static func _lobe(center: Vector3, radii: Vector3) -> AABB:
	return AABB(center, radii)


func _species() -> Array[Species]:
	var laurel: Species = Species.new()  # Laurel de la India de la plaza: copa baja, tupida y ancha.
	laurel.file = "plaza_laurel"; laurel.seed_value = 11; laurel.trunk_height = 1.75; laurel.trunk_radius = 0.15
	laurel.bark = "gris"; laurel.attractors = 1000; laurel.twigs = 440; laurel.twig_size = Vector2(0.62, 0.9)
	laurel.cells = [0, 0, 1]; laurel.tint = Color(0.62, 0.66, 0.6)
	laurel.lobes = [_lobe(Vector3(0.1, 3.15, 0), Vector3(1.25, 0.95, 1.25)), _lobe(Vector3(-0.85, 2.85, 0.5), Vector3(0.75, 0.6, 0.8)),
		_lobe(Vector3(0.8, 2.9, -0.65), Vector3(0.8, 0.65, 0.75)), _lobe(Vector3(0.35, 3.7, 0.45), Vector3(0.8, 0.6, 0.7)), _lobe(Vector3(-0.35, 3.55, -0.7), Vector3(0.7, 0.55, 0.65))]
	var broad: Species = Species.new()  # Ficus viejo del camellón: copa ancha y abierta, en pisos.
	broad.file = "plaza_arbol_a"; broad.seed_value = 29; broad.trunk_height = 1.7; broad.trunk_radius = 0.18
	broad.bark = "gris"; broad.attractors = 1200; broad.twigs = 470; broad.twig_size = Vector2(0.7, 1.0)
	broad.cells = [0, 1, 1]; broad.tint = Color(0.74, 0.72, 0.62)
	broad.lobes = [_lobe(Vector3(-1.1, 3.1, 0.35), Vector3(1.0, 0.6, 1.0)), _lobe(Vector3(1.05, 3.35, 0.6), Vector3(0.95, 0.65, 0.9)),
		_lobe(Vector3(0.3, 3.0, -1.2), Vector3(0.95, 0.55, 0.85)), _lobe(Vector3(0.05, 4.2, 0.1), Vector3(1.05, 0.7, 1.0)),
		_lobe(Vector3(-0.35, 3.6, 1.3), Vector3(0.75, 0.5, 0.65)), _lobe(Vector3(-0.95, 4.0, -0.9), Vector3(0.65, 0.5, 0.6))]
	var tall: Species = Species.new()  # Almez: más alto, asimétrico y de hoja clara.
	tall.file = "plaza_arbol_b"; tall.seed_value = 47; tall.trunk_height = 1.9; tall.trunk_radius = 0.16
	tall.bark = "cafe"; tall.attractors = 1150; tall.twigs = 450; tall.twig_size = Vector2(0.68, 0.98)
	tall.cells = [2, 3, 3]; tall.tint = Color(0.74, 0.7, 0.66)
	tall.lobes = [_lobe(Vector3(0.45, 3.0, 0.5), Vector3(0.95, 0.65, 0.9)), _lobe(Vector3(-0.8, 3.3, -0.3), Vector3(0.9, 0.7, 0.9)),
		_lobe(Vector3(0.65, 3.9, -0.75), Vector3(0.85, 0.65, 0.8)), _lobe(Vector3(-0.1, 4.55, 0.15), Vector3(0.85, 0.65, 0.8)),
		_lobe(Vector3(-0.75, 4.0, 0.9), Vector3(0.65, 0.5, 0.65)), _lobe(Vector3(1.3, 3.35, 0.0), Vector3(0.55, 0.45, 0.6))]
	return [laurel, broad, tall]


## Esqueleto: primero el tronco y después las ramas hacia los puntos libres de los lóbulos.
func _grow(species: Species) -> void:
	_points = PackedVector3Array()
	_parents = PackedInt32Array()
	var at: Vector3 = Vector3(0.0, -0.3, 0.0)
	var lean: Vector3 = Vector3(_rng.randf_range(-0.16, 0.16), 1.0, _rng.randf_range(-0.16, 0.16))
	while at.y < species.trunk_height:
		_points.append(at)
		_parents.append(_points.size() - 2)
		lean += Vector3(_rng.randf_range(-0.11, 0.11), 0.0, _rng.randf_range(-0.11, 0.11)) - Vector3(at.x, 0.0, at.z) * 0.25
		at += lean.normalized() * STEP
	var targets: Array[Vector3] = []
	for i: int in species.attractors:
		var lobe: AABB = species.lobes[_rng.randi_range(0, species.lobes.size() - 1)]
		var dir: Vector3 = Vector3(_rng.randfn(), _rng.randfn(), _rng.randfn()).normalized()
		targets.append(lobe.position + dir * lobe.size * pow(_rng.randf(), 0.45))
	for round_index: int in 60:
		var pull: Dictionary = {}
		var rest: Array[Vector3] = []
		for target: Vector3 in targets:
			var best: int = -1
			var best_distance: float = 2.4 * 2.4
			for i: int in _points.size():
				var d: float = _points[i].distance_squared_to(target)
				if d < best_distance:
					best_distance = d
					best = i
			if best_distance < 0.3 * 0.3:
				continue
			rest.append(target)
			if best >= 0:
				pull[best] = (pull.get(best, Vector3.ZERO) as Vector3) + (target - _points[best]).normalized()
		targets = rest
		if pull.is_empty():
			break
		for i: int in pull:
			var dir: Vector3 = (pull[i] as Vector3).normalized()
			var back: Vector3 = (_points[i] - _points[_parents[i]]).normalized() if _parents[i] >= 0 else Vector3.UP
			dir = (dir + back * 0.45 + Vector3(_rng.randfn(), _rng.randfn(), _rng.randfn()) * 0.12).normalized()
			_points.append(_points[i] + dir * STEP)
			_parents.append(i)
	# Grosor: r^n = suma de los hijos^n, escalado para que el pie mida trunk_radius.
	var power: float = 2.3
	_radii = PackedFloat32Array()
	_radii.resize(_points.size())
	for i: int in range(_points.size() - 1, -1, -1):
		if _radii[i] == 0.0:
			_radii[i] = pow(0.011, power)
		if _parents[i] >= 0:
			_radii[_parents[i]] += _radii[i] + pow(0.004, power)
	var factor: float = species.trunk_radius / pow(_radii[1], 1.0 / power)
	for i: int in _radii.size():
		var r: float = pow(_radii[i], 1.0 / power)
		_radii[i] = maxf(r * lerpf(1.0, factor, clampf(r / 0.06, 0.0, 1.0)), 0.009)


func _build(species: Species, far: bool) -> ArrayMesh:
	var mesh: ArrayMesh = ArrayMesh.new()
	var bark: SurfaceTool = SurfaceTool.new()
	bark.begin(Mesh.PRIMITIVE_TRIANGLES)
	_add_branches(bark, far)
	bark.index()
	bark.generate_tangents()
	bark.commit(mesh)
	mesh.surface_set_material(0, load("res://assets/materials/vegetation/corteza_%s.tres" % species.bark) as Material)
	var leaves: SurfaceTool = SurfaceTool.new()
	leaves.begin(Mesh.PRIMITIVE_TRIANGLES)
	_add_twigs(leaves, species, far)
	leaves.index()
	leaves.generate_tangents()
	leaves.commit(mesh)
	mesh.surface_set_material(1, load(LEAVES) as Material)
	return mesh


## Cada cadena sigue a la hija más gruesa: las ramas salen continuas y solo hay empalmes en las horquillas.
func _add_branches(st: SurfaceTool, far: bool) -> void:
	var children: Array[PackedInt32Array] = []
	children.resize(_points.size())
	for i: int in _points.size():
		children[i] = PackedInt32Array()
	for i: int in range(1, _points.size()):
		children[_parents[i]].append(i)
	var starts: Array[Vector2i] = [Vector2i(-1, 0)]
	var thinnest: float = 0.05 if far else 0.0145
	while not starts.is_empty():
		var start: Vector2i = starts.pop_back()
		var chain: PackedInt32Array = PackedInt32Array()
		if start.x >= 0:
			chain.append(start.x)
		var i: int = start.y
		while true:
			chain.append(i)
			var next: int = -1
			for child: int in children[i]:
				if next < 0 or _radii[child] > _radii[next]:
					next = child
			for child: int in children[i]:
				if child != next and _radii[child] >= thinnest:
					starts.append(Vector2i(i, child))
			if next < 0 or _radii[next] < thinnest:
				break
			i = next
		if chain.size() >= 2:
			_add_tube(st, chain, start.x >= 0, far)


func _add_tube(st: SurfaceTool, chain: PackedInt32Array, is_branch: bool, far: bool) -> void:
	var first: float = _radii[chain[1]] if is_branch else _radii[chain[0]]
	var sides: int = (5 if first > 0.09 else 3) if far else (12 if first > 0.1 else 7 if first > 0.045 else 5 if first > 0.025 else 3)
	var turns: float = maxf(1.0, roundf(TAU * first / BARK_TILE))
	var side: Vector3 = Vector3.RIGHT
	var v: float = _rng.randf()
	var rings: Array[PackedVector3Array] = []
	var normals: Array[PackedVector3Array] = []
	var heights: PackedFloat32Array = PackedFloat32Array()
	for k: int in chain.size():
		var p: Vector3 = _points[chain[k]]
		var before: Vector3 = _points[chain[maxi(k - 1, 0)]]
		var after: Vector3 = _points[chain[mini(k + 1, chain.size() - 1)]]
		var axis: Vector3 = (after - before).normalized()
		side = (side - axis * side.dot(axis)).normalized()
		if side.length_squared() < 0.5:
			side = axis.cross(Vector3.FORWARD).normalized()
		var other: Vector3 = axis.cross(side)
		var r: float = first if is_branch and k == 0 else _radii[chain[k]]
		# Pie ensanchado con raíces.
		var foot: float = 0.0 if is_branch else exp(-maxf(p.y, 0.0) / 0.16)
		if k > 0:
			v += p.distance_to(before) * turns / (TAU * maxf(r, first * 0.5))
		var ring: PackedVector3Array = PackedVector3Array()
		var normal: PackedVector3Array = PackedVector3Array()
		for s: int in sides + 1:
			var a: float = TAU * float(s % sides) / sides
			var out: Vector3 = side * cos(a) + other * sin(a)
			var lump: float = 1.0 + foot * (0.45 + 0.35 * sin(a * 4.0 + 0.7)) + (0.07 * sin(a * 3.0 + p.y * 2.3) if first > 0.1 else 0.0)
			ring.append(p + out * r * lump)
			normal.append(out)
		rings.append(ring)
		normals.append(normal)
		heights.append(v)
	for k: int in rings.size() - 1:
		for s: int in sides:
			for corner: Vector2i in [Vector2i(0, 0), Vector2i(1, 0), Vector2i(1, 1), Vector2i(0, 0), Vector2i(1, 1), Vector2i(0, 1)]:
				var ring_index: int = k + corner.x
				var p: Vector3 = rings[ring_index][s + corner.y]
				# Las ramas de dentro de la copa reciben menos cielo.
				var shade: float = lerpf(1.0, 0.55, smoothstep(1.9, 3.0, p.y))
				st.set_color(Color(shade, shade, shade))
				st.set_normal(normals[ring_index][s + corner.y])
				st.set_uv(Vector2(turns * float(s + corner.y) / sides, -heights[ring_index]))
				st.add_vertex(p)


## Distancia relativa al centro del lóbulo más cercano: 0 en el corazón de la copa, 1 en el borde.
func _shell(species: Species, p: Vector3) -> float:
	var best: float = 9.0
	for lobe: AABB in species.lobes:
		best = minf(best, ((p - lobe.position) / lobe.size).length())
	return best


func _add_twigs(st: SurfaceTool, species: Species, far: bool) -> void:
	var tips: PackedInt32Array = PackedInt32Array()
	for i: int in range(1, _points.size()):
		if _radii[i] < 0.03 and _points[i].y > species.trunk_height:
			tips.append(i)
	var middle: Vector3 = Vector3.ZERO
	for lobe: AABB in species.lobes:
		middle += lobe.position / species.lobes.size()
	var count: int = roundi(species.twigs * (0.22 if far else 1.0))
	var order: float = float(tips.size()) / count
	for k: int in count:
		var i: int = tips[int(k * order) % tips.size()]
		var along: Vector3 = (_points[i] - _points[_parents[i]]).normalized()
		var p: Vector3 = _points[i] - along * _rng.randf_range(0.0, STEP)
		var out: Vector3 = (p - middle) * Vector3(1.0, 1.15, 1.0)
		out = out.normalized()
		# La ramita sigue a su rama, se abre hacia fuera y cuelga un poco en las puntas.
		var dir: Vector3 = (along * 0.55 + out * 0.55 + Vector3(_rng.randfn(), _rng.randfn() * 0.7, _rng.randfn()) * 0.42 + Vector3(0, 0.12, 0)).normalized()
		var size: float = _rng.randf_range(species.twig_size.x, species.twig_size.y) * (1.5 if far else 1.0)
		p -= dir * size * (0.3 if far else 0.12)
		var shell: float = _shell(species, p + dir * size * 0.5)
		var open: float = clampf(0.5 + 0.5 * (p.y - middle.y) / 1.2, 0.0, 1.0)
		var occlusion: float = lerpf(0.42, 1.0, smoothstep(0.35, 1.1, shell)) * lerpf(0.72, 1.05, open)
		var cell: int = species.cells[_rng.randi_range(0, species.cells.size() - 1)]
		var tone: float = occlusion * _rng.randf_range(0.88, 1.1)
		var casts: float = 1.0 if far or k % 2 == 0 else 0.0
		var color: Color = Color(species.tint.r * tone, species.tint.g * tone, species.tint.b * tone, casts)
		var spin: float = _rng.randf_range(0.0, PI)
		for plane: int in 2:
			var base_side: Vector3 = dir.cross(Vector3.UP if absf(dir.y) < 0.9 else Vector3.RIGHT).normalized()
			var side: Vector3 = base_side.rotated(dir, spin + plane * PI * 0.46)
			_add_card(st, p, dir, side, size, cell, color, out)


## Carta con el tallo en el centro de abajo. La normal mezcla la de la copa con la de la carta.
func _add_card(st: SurfaceTool, at: Vector3, up: Vector3, side: Vector3, size: float, cell: int, color: Color, out: Vector3) -> void:
	var origin: Vector2 = Vector2(float(cell % 2), float(cell / 2)) * 0.5
	var corners: Array[Vector2] = [Vector2(0, 1), Vector2(0, 0), Vector2(1, 0), Vector2(0, 1), Vector2(1, 0), Vector2(1, 1)]
	var flip: bool = _rng.randf() < 0.5
	for corner: Vector2 in corners:
		var p: Vector3 = at + side * (corner.x - 0.5) * size + up * (1.0 - corner.y) * size
		var normal: Vector3 = (out * 1.0 + side * (corner.x - 0.5) * 0.9 + up * 0.25).normalized()
		st.set_color(color)
		st.set_normal(normal)
		st.set_uv(origin + Vector2(1.0 - corner.x if flip else corner.x, corner.y) * Vector2(0.496, 0.496) + Vector2(0.002, 0.002))
		st.add_vertex(p)
