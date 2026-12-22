extends SceneTree
## Fusiona las mallas lejanas (*Lejos) de los edificios vecinos de cada calle: eran la mitad de los draw
## calls del nivel (uno por edificio, más otro por cascada de sombra).
##    godot --headless --path . -s res://tools/fusionar_lejanas.gd && python3 tools/sanear_zonas.py
## Guarda world/santa_monica/meshes/lejanas/*.res y lejanas.json; sanear_zonas.py pone los nodos
## `Lejanas_N` (world/lejana_fusionada.gd) en las escenas. Los edificios no se tocan: se puede seguir
## editando calle por calle. Repetirlo después de exportar o colocar una calle.

const OUT: String = "res://world/santa_monica/meshes/lejanas/"
const ZONES: PackedStringArray = ["zone_01_centro", "zone_02_cuestas", "zone_03_ribera_puente", "zone_04_poniente", "zone_05_santa_ana"]
## Radio máximo del grupo: la malla fusionada aparece a NEAR + radio + margen de su centro.
const MAX_RADIUS: float = 22.0
const NEAR: float = 45.0
const MARGIN: float = 2.0
const FAR: float = 240.0


func _init() -> void:
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(OUT))
	for file: String in DirAccess.get_files_at(OUT):
		DirAccess.remove_absolute(ProjectSettings.globalize_path(OUT + file))
	var entries: Array[Dictionary] = []
	var merged: int = 0
	for zone_name: String in ZONES:
		var zone: Node = (load("res://world/santa_monica/%s.tscn" % zone_name) as PackedScene).instantiate()
		for block: Node in zone.get_node("Manzanas").get_children():
			var art: Node = block.get_node_or_null("ArtRoot")
			if art == null:
				continue
			for street: Node in art.get_children():
				if not String(street.name).begins_with("Calle_"):
					continue
				var index: int = 0
				for group: Array in _clusters(street as Node3D):
					if group.size() < 2:
						continue
					var file: String = "%s_%s_%d.res" % [String(block.name).to_lower(), String(street.name).to_lower(), index]
					var entry: Dictionary = _merge(street as Node3D, group, OUT + file)
					entry.merge({"zona": zone_name, "padre": String(zone.get_path_to(street)), "nodo": "Lejanas_%d" % index, "malla": OUT + file})
					entries.append(entry)
					merged += group.size()
					index += 1
		zone.free()
	var json: FileAccess = FileAccess.open(OUT + "lejanas.json", FileAccess.WRITE)
	json.store_string(JSON.stringify(entries, "\t"))
	json.close()
	print("%d edificios en %d mallas lejanas" % [merged, entries.size()])
	quit()


func _far_meshes(building: Node) -> Array[MeshInstance3D]:
	var found: Array[MeshInstance3D] = []
	for child: Node in building.get_children():
		var mesh: MeshInstance3D = child as MeshInstance3D
		if mesh != null and String(mesh.name).ends_with("Lejos") and mesh.mesh != null:
			found.append(mesh)
	return found


## Edificios consecutivos de la calle mientras quepan en MAX_RADIUS.
func _clusters(street: Node3D) -> Array[Array]:
	var groups: Array[Array] = []
	var current: Array = []
	for child: Node in street.get_children():
		var building: Node3D = child as Node3D
		if building == null or _far_meshes(building).is_empty():
			continue
		if not current.is_empty() and _radius(current + [building]).x > MAX_RADIUS:
			groups.append(current)
			current = []
		current.append(building)
	if not current.is_empty():
		groups.append(current)
	return groups


func _bounds(buildings: Array) -> AABB:
	var box: AABB = AABB()
	var first: bool = true
	for building: Node3D in buildings:
		for mesh: MeshInstance3D in _far_meshes(building):
			var own: AABB = building.transform * mesh.transform * mesh.mesh.get_aabb()
			box = own if first else box.merge(own)
			first = false
	return box


## x = distancia del centro del grupo al centro más alejado de sus edificios.
func _radius(buildings: Array) -> Vector2:
	var center: Vector3 = _bounds(buildings).get_center()
	var radius: float = 0.0
	for building: Node3D in buildings:
		for mesh: MeshInstance3D in _far_meshes(building):
			radius = maxf(radius, center.distance_to((building.transform * mesh.transform * mesh.mesh.get_aabb()).get_center()))
	return Vector2(radius, 0.0)


func _merge(_street: Node3D, buildings: Array, path: String) -> Dictionary:
	var tools: Dictionary[Material, SurfaceTool] = {}
	var names: PackedStringArray = PackedStringArray()
	for building: Node3D in buildings:
		names.append(building.name)
		for mesh: MeshInstance3D in _far_meshes(building):
			for surface: int in mesh.mesh.get_surface_count():
				var material: Material = mesh.get_active_material(surface)
				if not tools.has(material):
					tools[material] = SurfaceTool.new()
					tools[material].begin(Mesh.PRIMITIVE_TRIANGLES)
				tools[material].append_from(mesh.mesh, surface, building.transform * mesh.transform)
	var result: ArrayMesh = ArrayMesh.new()
	for material: Material in tools:
		tools[material].set_material(material)
		tools[material].commit(result, Mesh.ARRAY_FLAG_COMPRESS_ATTRIBUTES)
	ResourceSaver.save(result, path, ResourceSaver.FLAG_COMPRESS)
	return {"edificios": names, "desde": snappedf(NEAR + _radius(buildings).x + MARGIN, 0.1), "hasta": FAR}
