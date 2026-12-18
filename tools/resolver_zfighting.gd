extends SceneTree
## Quita el z-fighting entre el blockout residual de las manzanas (Blockout y Detalles de
## block_centro_*.res) y el arte de las calles, portales y monumentos de zone_01.
##
## Un triángulo del blockout "pelea" con el arte si tiene su misma orientación, está en la banda
## de distancia _band respecto a su cara (de 4.5 cm por detrás a 40 cm por delante: coplanar o
## asomando a través de la fachada) y se solapan. Los que quedan más atrás no se ven. Para cada triángulo del blockout se toman
## puntos de muestra (vértices hacia dentro, centro y medios de lado):
##   - cubierto casi entero → se borra (queda detrás de la fachada de la calle);
##   - cubierto en parte → se retranquea INSET m hacia dentro de la manzana (deja de pelear y
##     no abre huecos: lo que asoma sigue en su sitio a la vista).
## Además lista los pares coplanares entre calles distintas (no los toca: son arte a mano).
##   godot --headless --path . -s res://tools/resolver_zfighting.gd [-- --prueba --zona=zone_02_cuestas]
## Guarda las mallas en sus mismos .res; ejecutar después de las calles y de place_calle.gd --
## manzana (que regenera el blockout).

## Zona que se revisa: `-- --zona=zone_02_cuestas`; por defecto, el Centro.
var ZONE: String = "res://world/santa_monica/zone_01_centro.tscn"
var PLANE_EPS: float = 0.4
const NORMAL_DOT: float = 0.996
const INSET: float = 0.06
const CELL: float = 4.0
const REMOVE_COVERAGE: float = 0.85

var _dry: bool = false
## Triángulos del arte en el mundo: 3 Vector3 por triángulo + normal + id de grupo.
var _art: PackedVector3Array = PackedVector3Array()
var _art_normals: PackedVector3Array = PackedVector3Array()
var _art_group: PackedInt32Array = PackedInt32Array()
var _grid: Dictionary = {}
## Banda de distancia con signo (respecto a la cara del arte) que se considera conflicto.
## Por defecto incluye los muros del blockout que asoman hasta 40 cm por delante de una fachada.
var _band: Vector2 = Vector2(-0.045, 0.4)
## Distancia con signo máxima del último triángulo medido (cuánto hay que retranquearlo).
var _last_offset: float = 0.0
var _debug: int = 0


func _init() -> void:
	for arg: String in OS.get_cmdline_user_args():
		if arg.begins_with("--zona="):
			ZONE = "res://world/santa_monica/%s.tscn" % arg.trim_prefix("--zona=")
	_dry = OS.get_cmdline_user_args().has("--prueba")
	if OS.has_environment("ZF_BAND"):
		var parts: PackedStringArray = OS.get_environment("ZF_BAND").split(",")
		_band = Vector2(float(parts[0]), float(parts[1]))
		PLANE_EPS = maxf(absf(_band.x), absf(_band.y))
	_run.call_deferred()


func _run() -> void:
	var zone: Node3D = (load(ZONE) as PackedScene).instantiate() as Node3D
	root.add_child(zone)
	var groups: Array[Node] = []
	for block: Node in zone.get_node("Manzanas").get_children():
		var art: Node = block.get_node_or_null("ArtRoot")
		if art == null:
			continue
		for child: Node in art.get_children():
			if child.name == &"Blockout" or child.name == &"Detalles":
				continue
			# Cada negocio o pieza de una calle es su propio grupo (sus esquinas también cuentan).
			if child.get_child_count() == 0:
				groups.append(child)
			for piece: Node in child.get_children():
				groups.append(piece)
	for g: int in groups.size():
		for node: Node in groups[g].find_children("*", "MeshInstance3D", true, false):
			var mi: MeshInstance3D = node
			if String(mi.name).ends_with("Lejos") or mi.visibility_range_begin > 0.0 or not mi.is_visible_in_tree():
				continue
			_add_art(mi, g)
	print("Triángulos de arte: ", _art_normals.size())
	_report_art_pairs(groups)
	var total_removed: int = 0
	var total_inset: int = 0
	for block: Node in zone.get_node("Manzanas").get_children():
		for part: String in ["ArtRoot/Blockout", "ArtRoot/Detalles"]:
			var mi: MeshInstance3D = block.get_node_or_null(part) as MeshInstance3D
			if mi == null or mi.mesh == null:
				continue
			var result: Vector2i = _fix_mesh(mi)
			if result != Vector2i.ZERO:
				print("%s/%s: %d borrados, %d retranqueados" % [block.name, part.get_file(), result.x, result.y])
			total_removed += result.x
			total_inset += result.y
	print("TOTAL: %d borrados, %d retranqueados%s" % [total_removed, total_inset, " (prueba, sin guardar)" if _dry else ""])
	quit()


func _add_art(mi: MeshInstance3D, group: int) -> void:
	var xf: Transform3D = mi.global_transform
	for s: int in mi.mesh.get_surface_count():
		var arrays: Array = mi.mesh.surface_get_arrays(s)
		var verts: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
		var indices: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
		var count: int = indices.size() if not indices.is_empty() else verts.size()
		for t: int in range(0, count, 3):
			var a: Vector3 = xf * verts[indices[t] if not indices.is_empty() else t]
			var b: Vector3 = xf * verts[indices[t + 1] if not indices.is_empty() else t + 1]
			var c: Vector3 = xf * verts[indices[t + 2] if not indices.is_empty() else t + 2]
			var n: Vector3 = -(b - a).cross(c - a)
			if n.length_squared() < 1e-8:
				continue
			var id: int = _art_normals.size()
			_art.append_array([a, b, c])
			_art_normals.append(n.normalized())
			_art_group.append(group)
			var box: AABB = AABB(a, Vector3.ZERO).expand(b).expand(c).grow(PLANE_EPS)
			for key: Vector3i in _cells(box):
				if not _grid.has(key):
					_grid[key] = PackedInt32Array()
				var list: PackedInt32Array = _grid[key]
				list.append(id)
				_grid[key] = list


func _cells(box: AABB) -> Array[Vector3i]:
	var lo: Vector3i = Vector3i((box.position / CELL).floor())
	var hi: Vector3i = Vector3i((box.end / CELL).floor())
	var out: Array[Vector3i] = []
	for x: int in range(lo.x, hi.x + 1):
		for y: int in range(lo.y, hi.y + 1):
			for z: int in range(lo.z, hi.z + 1):
				out.append(Vector3i(x, y, z))
	return out


## Fracción de las muestras del triángulo (a, b, c) que caen sobre arte coplanar.
func _coverage(a: Vector3, b: Vector3, c: Vector3, n: Vector3, ignore_group: int) -> float:
	var box: AABB = AABB(a, Vector3.ZERO).expand(b).expand(c).grow(PLANE_EPS)
	var candidates: Dictionary = {}
	for key: Vector3i in _cells(box):
		if _grid.has(key):
			for id: int in (_grid[key] as PackedInt32Array):
				candidates[id] = true
	var coplanar: Array[int] = []
	_last_offset = 0.0
	var g0: Vector3 = (a + b + c) / 3.0
	for id: int in candidates:
		if _art_group[id] == ignore_group or _art_normals[id].dot(n) < NORMAL_DOT:
			continue
		var p: Vector3 = _art[id * 3]
		var signed: float = (g0 - p).dot(_art_normals[id])
		if signed < _band.x or signed > _band.y:
			continue
		coplanar.append(id)
		_last_offset = maxf(_last_offset, signed)
	if coplanar.is_empty():
		return 0.0
	var g: Vector3 = (a + b + c) / 3.0
	var samples: Array[Vector3] = [g, a.lerp(g, 0.1), b.lerp(g, 0.1), c.lerp(g, 0.1),
		(a + b) * 0.5, (b + c) * 0.5, (c + a) * 0.5, a.lerp(g, 0.5), b.lerp(g, 0.5), c.lerp(g, 0.5),
		((a + b) * 0.5).lerp(g, 0.3), ((b + c) * 0.5).lerp(g, 0.3), ((c + a) * 0.5).lerp(g, 0.3)]
	var inside: int = 0
	for s: Vector3 in samples:
		for id: int in coplanar:
			if _point_in_triangle(s, _art[id * 3], _art[id * 3 + 1], _art[id * 3 + 2], _art_normals[id]):
				inside += 1
				break
	return float(inside) / samples.size()


func _point_in_triangle(p: Vector3, a: Vector3, b: Vector3, c: Vector3, n: Vector3) -> bool:
	var q: Vector3 = p - n * (p - a).dot(n)
	var c0: float = (b - a).cross(q - a).dot(n)
	var c1: float = (c - b).cross(q - b).dot(n)
	var c2: float = (a - c).cross(q - c).dot(n)
	var tolerance: float = -1e-4
	return (c0 >= tolerance and c1 >= tolerance and c2 >= tolerance) or (c0 <= -tolerance and c1 <= -tolerance and c2 <= -tolerance)


## Devuelve (borrados, retranqueados) y guarda la malla.
func _fix_mesh(mi: MeshInstance3D) -> Vector2i:
	var xf: Transform3D = mi.global_transform
	var inverse: Transform3D = xf.affine_inverse()
	var source: ArrayMesh = mi.mesh as ArrayMesh
	var fixed: ArrayMesh = ArrayMesh.new()
	var removed: int = 0
	var inset: int = 0
	for s: int in source.get_surface_count():
		var arrays: Array = source.surface_get_arrays(s)
		var verts: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
		var indices: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
		if indices.is_empty():
			for i: int in verts.size():
				indices.append(i)
		var keep: PackedInt32Array = PackedInt32Array()
		var new_verts: PackedVector3Array = verts.duplicate()
		var extra: Dictionary = {}
		for t: int in range(0, indices.size(), 3):
			var ia: int = indices[t]
			var ib: int = indices[t + 1]
			var ic: int = indices[t + 2]
			var a: Vector3 = xf * verts[ia]
			var b: Vector3 = xf * verts[ib]
			var c: Vector3 = xf * verts[ic]
			var n: Vector3 = -(b - a).cross(c - a)
			if n.length_squared() < 1e-8:
				keep.append_array([ia, ib, ic])
				continue
			n = n.normalized()
			var cover: float = _coverage(a, b, c, n, -1)
			if cover > 0.0 and _debug < 12 and OS.has_environment("ZF_DEBUG"):
				_debug += 1
				print("   ", mi.get_parent().get_parent().name, " ", (a + b + c) / 3.0, " n=", n, " cubierto=", cover)
			if cover >= REMOVE_COVERAGE:
				removed += 1
				continue
			if cover > 0.0:
				# Retranqueo: vértices propios de este triángulo (copias), movidos hacia dentro.
				inset += 1
				var tri: Array[int] = [ia, ib, ic]
				for k: int in 3:
					var key: Vector2i = Vector2i(tri[k], t)
					var moved: Vector3 = inverse * ((xf * verts[tri[k]]) - n * (maxf(_last_offset, 0.0) + INSET))
					extra[key] = new_verts.size()
					new_verts.append(moved)
					for attribute: int in [Mesh.ARRAY_NORMAL, Mesh.ARRAY_TANGENT, Mesh.ARRAY_COLOR, Mesh.ARRAY_TEX_UV, Mesh.ARRAY_TEX_UV2]:
						_copy_attribute(arrays, attribute, tri[k])
					tri[k] = extra[key]
				keep.append_array(tri)
				continue
			keep.append_array([ia, ib, ic])
		arrays[Mesh.ARRAY_VERTEX] = new_verts
		arrays[Mesh.ARRAY_INDEX] = keep
		if keep.is_empty():
			continue
		fixed.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
		fixed.surface_set_material(fixed.get_surface_count() - 1, source.surface_get_material(s))
		fixed.surface_set_name(fixed.get_surface_count() - 1, source.surface_get_name(s))
	if removed + inset == 0:
		return Vector2i.ZERO
	if not _dry:
		fixed.resource_name = source.resource_name
		var path: String = source.resource_path
		fixed.take_over_path(path)
		var error: Error = ResourceSaver.save(fixed, path, ResourceSaver.FLAG_COMPRESS)
		if error != OK:
			push_error("No se pudo guardar " + path)
	return Vector2i(removed, inset)


## Añade al final de un atributo por vértice una copia del valor del vértice `index`.
func _copy_attribute(arrays: Array, attribute: int, index: int) -> void:
	var data: Variant = arrays[attribute]
	if data == null:
		return
	match attribute:
		Mesh.ARRAY_NORMAL:
			var normals: PackedVector3Array = data
			normals.append(normals[index])
			arrays[attribute] = normals
		Mesh.ARRAY_TANGENT:
			var tangents: PackedFloat32Array = data
			for k: int in 4:
				tangents.append(tangents[index * 4 + k])
			arrays[attribute] = tangents
		Mesh.ARRAY_COLOR:
			var colors: PackedColorArray = data
			colors.append(colors[index])
			arrays[attribute] = colors
		_:
			var uvs: PackedVector2Array = data
			uvs.append(uvs[index])
			arrays[attribute] = uvs


## Lista (sin tocar) los solapes coplanares entre grupos de arte distintos.
func _report_art_pairs(groups: Array[Node]) -> void:
	var pairs: Dictionary = {}
	for id: int in _art_normals.size():
		var a: Vector3 = _art[id * 3]
		var b: Vector3 = _art[id * 3 + 1]
		var c: Vector3 = _art[id * 3 + 2]
		if (b - a).cross(c - a).length() < 0.05:
			continue
		var cover: float = _coverage(a, b, c, _art_normals[id], _art_group[id])
		if cover >= 0.3:
			var key: String = "%s ↔ otro grupo" % groups[_art_group[id]].get_path()
			pairs[key] = int(pairs.get(key, 0)) + 1
	for key: String in pairs:
		print("  arte coplanar: ", key, ": ", pairs[key], " triángulos")
