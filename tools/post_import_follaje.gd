@tool
extends EditorScenePostImport
## Script de importación (import_script/path) de los .glb con árboles: aplica tools/follaje.gd
## a cada malla con hojas o agua. Lo ponen en los .import tools/importar_calle.py (árboles y
## fuentes de las calles) y, a mano, los .glb de la plaza (jardín, quiosco y fuentes).

const Follaje = preload("res://tools/follaje.gd")
const WATER_VOLUME: Script = preload("res://entities/world/water_volume.gd")
const FOUNTAIN_JETS: Script = preload("res://entities/world/fountain_jets.gd")
## Diseño de los chorros (FountainJets.Design) de cada fuente, por el nombre de su malla principal.
const JET_DESIGNS: Dictionary[String, int] = {
	"KioscoFuente": 0, "FuenteGarza": 1, "FuenteBicentenario": 2, "Fuente": 3,
}


func _post_import(scene: Node) -> Object:
	var index: int = 0
	for node: Node in scene.find_children("*", "MeshInstance3D", true, false):
		var mesh_instance: MeshInstance3D = node
		var mesh: ArrayMesh = mesh_instance.mesh as ArrayMesh
		if mesh == null:
			continue
		var far: bool = mesh_instance.name.ends_with("Lejos")
		# La versión lejana lleva menos racimos: rompen la silueta sin coste apreciable.
		var better: ArrayMesh = Follaje.upgrade(mesh, true, 4.0 if far else 13.0, index + 17)
		index += 1
		if better != null:
			better.resource_name = mesh.resource_name
			mesh_instance.mesh = better
			if not far:
				_add_water_volume(scene, mesh_instance, better)
	return scene


## Crea un WaterVolume en la pila más baja de la malla (los platos altos no se pisan).
func _add_water_volume(scene: Node, mesh_instance: MeshInstance3D, mesh: ArrayMesh) -> void:
	var water: Material = load(Follaje.WATER)
	for surface: int in mesh.get_surface_count():
		if mesh.surface_get_material(surface) != water:
			continue
		# La superficie comparte el arreglo de vértices con la malla: solo cuentan sus índices.
		var arrays: Array = mesh.surface_get_arrays(surface)
		var all_vertices: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
		var indices: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
		var vertices: PackedVector3Array = PackedVector3Array()
		if indices.is_empty():
			vertices = all_vertices
		else:
			for i: int in indices:
				vertices.append(all_vertices[i])
		var lowest: float = INF
		for v: Vector3 in vertices:
			lowest = minf(lowest, v.y)
		var low_min: Vector2 = Vector2(INF, INF)
		var low_max: Vector2 = Vector2(-INF, -INF)
		for v: Vector3 in vertices:
			if v.y < lowest + 0.05:
				low_min = low_min.min(Vector2(v.x, v.z))
				low_max = low_max.max(Vector2(v.x, v.z))
		var middle: Vector2 = (low_min + low_max) * 0.5
		var center: Vector3 = Vector3(middle.x, 0.0, middle.y)
		var reach: float = 0.0
		for v: Vector3 in vertices:
			if v.y < lowest + 0.05:
				reach = maxf(reach, Vector2(v.x - center.x, v.z - center.z).length())
		var volume: Area3D = Area3D.new()
		volume.name = "WaterVolume"
		volume.set_script(WATER_VOLUME)
		volume.set("radius", reach)
		volume.set("surface_y", lowest)
		volume.set("depth", 0.5)
		volume.transform = mesh_instance.transform * Transform3D(Basis.IDENTITY, center)
		mesh_instance.get_parent().add_child(volume)
		volume.owner = scene
		if JET_DESIGNS.has(String(mesh_instance.name)):
			var jets: MultiMeshInstance3D = MultiMeshInstance3D.new()
			jets.name = "Chorros"
			jets.set_script(FOUNTAIN_JETS)
			jets.set("design", JET_DESIGNS[String(mesh_instance.name)])
			jets.transform = mesh_instance.transform
			mesh_instance.get_parent().add_child(jets)
			jets.owner = scene
		return
