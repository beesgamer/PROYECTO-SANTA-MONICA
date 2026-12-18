extends RefCounted
## Follaje vivo para mallas ya hechas (sin volver a Blender):
## - separa los triángulos de hojas (por su región en el atlas de la plaza o de las calles) en una
##   superficie con el shader de follaje (viento, contraluz, variación de tono);
## - encoge y oscurece esa masa (queda como el interior en sombra) y la cubre con ramitas escaneadas
##   (ramitas.tres) que salen hacia fuera: setos, arbustos y copas pequeñas pierden la silueta de bola.
## La usan tools/mejorar_follaje.gd (mallas .res de la plaza) y tools/post_import_follaje.gd (.glb).

const PLAZA_LEAVES: Array[Rect2] = [Rect2(0.75, 0.625, 0.25, 0.25), Rect2(0.5, 0.5, 0.125, 0.125)]  # hojas, rosas
const PLAZA_PALM: Rect2 = Rect2(0.75, 0.5, 0.25, 0.125)
const STREET_LEAVES: Array[Rect2] = [Rect2(0.25, 0.75, 0.25, 0.25)]
## Agua de fuentes y estanques: pasa a agua_fuente.tres (ondas que corren, Fresnel).
const PLAZA_WATER: Rect2 = Rect2(0.375, 0.375, 0.125, 0.125)
const STREET_WATER: Rect2 = Rect2(0.125, 0.8125, 0.125, 0.125)
const WATER: String = "res://assets/materials/world/agua_fuente.tres"
const CARDS: String = "res://assets/materials/vegetation/ramitas.tres"
## Lo que se mete la masa hacia dentro (m) y su brillo frente al original.
const MASS_INSET: float = 0.14
const MASS_SHADE: float = 0.5
const MASS_PLAZA: String = "res://assets/materials/vegetation/copa_masa_plaza.tres"
const MASS_STREETS: String = "res://assets/materials/vegetation/copa_masa_calles.tres"


## Devuelve la malla mejorada, o null si no tiene follaje. density: racimos por m² de copa.
static func upgrade(mesh: ArrayMesh, with_cards: bool, density: float, seed_value: int) -> ArrayMesh:
	var result: ArrayMesh = ArrayMesh.new()
	var changed: bool = false
	var rng: RandomNumberGenerator = RandomNumberGenerator.new()
	rng.seed = seed_value
	var cards: SurfaceTool = SurfaceTool.new()
	cards.begin(Mesh.PRIMITIVE_TRIANGLES)
	var card_count: int = 0
	for surface: int in mesh.get_surface_count():
		var material: Material = mesh.surface_get_material(surface)
		var path: String = material.resource_path if material else ""
		var regions: Array[Rect2] = []
		var mass_path: String = ""
		var water: Rect2 = Rect2()
		if path.contains("plaza_atlas"):
			regions = PLAZA_LEAVES.duplicate()
			regions.append(PLAZA_PALM)
			mass_path = MASS_PLAZA
			water = PLAZA_WATER
		elif path.contains("calles_muros"):
			regions = STREET_LEAVES
			mass_path = MASS_STREETS
			water = STREET_WATER
		var arrays: Array = mesh.surface_get_arrays(surface)
		if regions.is_empty() or mesh.surface_get_primitive_type(surface) != Mesh.PRIMITIVE_TRIANGLES:
			result.add_surface_from_arrays(mesh.surface_get_primitive_type(surface), arrays)
			result.surface_set_material(result.get_surface_count() - 1, material)
			continue
		var verts: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
		var normals: PackedVector3Array = arrays[Mesh.ARRAY_NORMAL]
		var uvs: PackedVector2Array = arrays[Mesh.ARRAY_TEX_UV]
		var colors: PackedColorArray = arrays[Mesh.ARRAY_COLOR] if arrays[Mesh.ARRAY_COLOR] != null else PackedColorArray()
		var indices: PackedInt32Array = arrays[Mesh.ARRAY_INDEX] if arrays[Mesh.ARRAY_INDEX] != null else PackedInt32Array()
		if indices.is_empty():
			indices.resize(verts.size())
			for i: int in verts.size():
				indices[i] = i
		var keep: PackedInt32Array = PackedInt32Array()
		var leaves: PackedInt32Array = PackedInt32Array()
		var pool: PackedInt32Array = PackedInt32Array()
		for t: int in range(0, indices.size(), 3):
			var center: Vector2 = (uvs[indices[t]] + uvs[indices[t + 1]] + uvs[indices[t + 2]]) / 3.0
			var is_leaf: bool = false
			for region: Rect2 in regions:
				if region.has_point(center):
					is_leaf = true
			# Los arrays empacados se copian al asignarlos: se añade a cada uno por su nombre.
			if is_leaf:
				leaves.append_array([indices[t], indices[t + 1], indices[t + 2]])
			elif water.has_area() and water.has_point(center):
				pool.append_array([indices[t], indices[t + 1], indices[t + 2]])
			else:
				keep.append_array([indices[t], indices[t + 1], indices[t + 2]])
			if is_leaf and with_cards and not PLAZA_PALM.has_point(center):
				card_count += _add_cards(cards, rng, verts, normals, colors, indices, t, density)
		if leaves.is_empty() and pool.is_empty():
			result.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
			result.surface_set_material(result.get_surface_count() - 1, material)
			continue
		changed = true
		for part: Array in [[keep, material], [leaves, load(mass_path) as Material], [pool, load(WATER) as Material]]:
			var list: PackedInt32Array = part[0]
			if list.is_empty():
				continue
			var copy: Array = arrays.duplicate()
			copy[Mesh.ARRAY_INDEX] = list
			if with_cards and part[0] == leaves:
				_shrink_mass(copy, list, uvs)
			result.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, copy)
			result.surface_set_material(result.get_surface_count() - 1, part[1] as Material)
	if not changed:
		return null
	if card_count > 0:
		cards.generate_tangents()
		cards.commit(result)
		result.surface_set_material(result.get_surface_count() - 1, load(CARDS) as Material)
	return result


## Mete hacia dentro y oscurece los vértices de la masa (las palmas no llevan ramitas: se quedan igual).
static func _shrink_mass(arrays: Array, indices: PackedInt32Array, uvs: PackedVector2Array) -> void:
	var verts: PackedVector3Array = (arrays[Mesh.ARRAY_VERTEX] as PackedVector3Array).duplicate()
	var normals: PackedVector3Array = arrays[Mesh.ARRAY_NORMAL]
	var colors: PackedColorArray = PackedColorArray()
	if arrays[Mesh.ARRAY_COLOR] != null:
		colors = (arrays[Mesh.ARRAY_COLOR] as PackedColorArray).duplicate()
	var done: Dictionary = {}
	for i: int in indices:
		if done.has(i) or PLAZA_PALM.has_point(uvs[i]):
			continue
		done[i] = true
		verts[i] -= normals[i] * MASS_INSET
		if not colors.is_empty():
			colors[i] = Color(colors[i].r * MASS_SHADE, colors[i].g * MASS_SHADE, colors[i].b * MASS_SHADE, colors[i].a)
	arrays[Mesh.ARRAY_VERTEX] = verts
	if not colors.is_empty():
		arrays[Mesh.ARRAY_COLOR] = colors


## Ramitas sobre un triángulo de la copa: tantas como su área pida (con azar para el resto).
static func _add_cards(st: SurfaceTool, rng: RandomNumberGenerator, verts: PackedVector3Array, normals: PackedVector3Array,
		colors: PackedColorArray, indices: PackedInt32Array, t: int, density: float) -> int:
	var a: Vector3 = verts[indices[t]]
	var b: Vector3 = verts[indices[t + 1]]
	var c: Vector3 = verts[indices[t + 2]]
	var area: float = (b - a).cross(c - a).length() * 0.5
	var wanted: float = area * density
	var count: int = int(wanted) + (1 if rng.randf() < fmod(wanted, 1.0) else 0)
	var n: Vector3 = (normals[indices[t]] + normals[indices[t + 1]] + normals[indices[t + 2]]).normalized()
	if n.length_squared() < 0.5:
		n = (b - a).cross(c - a).normalized()
	var tone: Color = colors[indices[t]] if not colors.is_empty() else Color.WHITE
	# Del tinte original solo se conserva el tono relativo: el verde ya lo trae la hoja escaneada.
	var strength: float = clampf(maxf(tone.r, maxf(tone.g, tone.b)), 0.5, 1.0)
	for k: int in count:
		var r1: float = rng.randf()
		var r2: float = rng.randf()
		if r1 + r2 > 1.0:
			r1 = 1.0 - r1; r2 = 1.0 - r2
		var p: Vector3 = a + (b - a) * r1 + (c - a) * r2
		# Sale hacia fuera inclinada al azar; abajo cuelga y arriba se levanta.
		var up: Vector3 = (n * 0.8 + Vector3(rng.randfn(), rng.randfn(), rng.randfn()) * 0.6).normalized()
		var side: Vector3 = up.cross(Vector3(rng.randf_range(-1, 1), rng.randf_range(-1, 1), rng.randf_range(-1, 1))).normalized()
		if side.length_squared() < 0.5:
			side = up.cross(Vector3.RIGHT).normalized()
		var size: float = rng.randf_range(0.42, 0.68)
		p -= up * size * rng.randf_range(0.45, 0.75)
		# Brotes: zonas que sobresalen, para que el corte no sea un plano.
		p += n * maxf(0.0, sin(a.x * 1.7 + a.y * 2.9) * cos(a.z * 1.9 - a.y * 1.3)) * 0.3
		var cell: int = rng.randi_range(0, 1)
		var shade: float = strength * rng.randf_range(0.72, 1.0) * (0.85 + 0.2 * n.y)
		var color: Color = Color(shade, shade * 1.05, shade * 0.95, 1.0 if k % 3 == 0 else 0.0)
		for corner: Vector2 in [Vector2(0, 1), Vector2(0, 0), Vector2(1, 0), Vector2(0, 1), Vector2(1, 0), Vector2(1, 1)]:
			st.set_color(color)
			st.set_normal((n + side * (corner.x - 0.5) * 0.8).normalized())  # normal de la copa con algo de la carta
			st.set_uv(Vector2(cell * 0.5 + 0.002, 0.002) + corner * 0.496)
			st.add_vertex(p + side * (corner.x - 0.5) * size + up * (1.0 - corner.y) * size)
	return count
