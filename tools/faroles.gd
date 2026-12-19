@tool
extends RefCounted
## Saca los vidrios de farol del atlas opaco: pasan a una superficie con vidrio_farol.tres y dentro se
## añade un foco (foco_farol.tres). Lo usan tools/mejorar_farolas.gd (farolas de la plaza),
## tools/post_import_farol.gd (esquinas de los portales) y tools/post_import_calle.gd (faroles de
## pared). Repetible: una malla ya
## tratada no tiene vidrios en el atlas y devuelve null.

const GLASS: String = "res://assets/materials/world/vidrio_farol.tres"
const BULB: String = "res://assets/materials/world/foco_farol.tres"

## Dos vidrios a menos de esta distancia (m) son del mismo farol.
const LAMP_SIZE: float = 0.7


## is_glass(uv: Vector2, color: Color, face_normal: Vector3) -> bool, por vértice. La normal es la de la
## cara: las de los vértices van suavizadas. bulb_radius 0 = sin foco.
static func upgrade(mesh: ArrayMesh, is_glass: Callable, bulb_radius: float) -> ArrayMesh:
	var result: ArrayMesh = ArrayMesh.new()
	var found: bool = false
	for surface: int in mesh.get_surface_count():
		var arrays: Array = mesh.surface_get_arrays(surface)
		var flags: int = mesh.surface_get_format(surface) & Mesh.ARRAY_FLAG_COMPRESS_ATTRIBUTES
		if arrays[Mesh.ARRAY_TEX_UV] == null:  # vidrio o foco ya separados
			_add(result, arrays, flags, mesh.surface_get_material(surface))
			continue
		var uvs: PackedVector2Array = arrays[Mesh.ARRAY_TEX_UV]
		var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
		var normals: PackedVector3Array = arrays[Mesh.ARRAY_NORMAL]
		var colors: PackedColorArray = arrays[Mesh.ARRAY_COLOR] if arrays[Mesh.ARRAY_COLOR] != null else PackedColorArray()
		if arrays[Mesh.ARRAY_INDEX] == null:
			arrays[Mesh.ARRAY_INDEX] = PackedInt32Array(range((arrays[Mesh.ARRAY_VERTEX] as PackedVector3Array).size()))
		var indices: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
		var solid: PackedInt32Array = PackedInt32Array()
		var panes: PackedInt32Array = PackedInt32Array()
		for i: int in range(0, indices.size(), 3):
			var is_pane: bool = not colors.is_empty()
			var corner: Vector3 = points[indices[i]]
			var face_normal: Vector3 = (points[indices[i + 2]] - corner).cross(points[indices[i + 1]] - corner).normalized()
			for k: int in 3:
				is_pane = is_pane and bool(is_glass.call(uvs[indices[i + k]], colors[indices[i + k]], face_normal))
			for k: int in 3:
				(panes if is_pane else solid).append(indices[i + k])
		if panes.is_empty():
			_add(result, arrays, flags, mesh.surface_get_material(surface))
			continue
		found = true
		arrays[Mesh.ARRAY_INDEX] = solid
		_add(result, arrays, flags, mesh.surface_get_material(surface))
		var glass: SurfaceTool = SurfaceTool.new()
		glass.begin(Mesh.PRIMITIVE_TRIANGLES)
		var lamps: Array[AABB] = []
		for index: int in panes:
			glass.set_normal(normals[index])
			glass.add_vertex(points[index])
			var lamp: int = 0
			while lamp < lamps.size() and lamps[lamp].get_center().distance_to(points[index]) > LAMP_SIZE:
				lamp += 1
			if lamp == lamps.size():
				lamps.append(AABB(points[index], Vector3.ZERO))
			lamps[lamp] = lamps[lamp].expand(points[index])
		_add(result, glass.commit_to_arrays(), 0, load(GLASS) as Material)
		if bulb_radius > 0.0:
			var bulbs: SurfaceTool = SurfaceTool.new()
			bulbs.begin(Mesh.PRIMITIVE_TRIANGLES)
			var sphere: SphereMesh = _bulb(bulb_radius)
			for box: AABB in lamps:
				bulbs.append_from(sphere, 0, Transform3D(Basis.IDENTITY, box.get_center()))
			_add(result, bulbs.commit_to_arrays(), 0, load(BULB) as Material)
	return result if found else null


static func _bulb(radius: float) -> SphereMesh:
	var sphere: SphereMesh = SphereMesh.new()
	sphere.radius = radius
	sphere.height = radius * 2.6
	sphere.radial_segments = 10
	sphere.rings = 5
	return sphere


static func _add(mesh: ArrayMesh, arrays: Array, flags: int, material: Material) -> void:
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays, [], {}, flags)
	mesh.surface_set_material(mesh.get_surface_count() - 1, material)
