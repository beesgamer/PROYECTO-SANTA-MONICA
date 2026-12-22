extends SceneTree
## Lista las mallas sin superficies y las colisiones sin caras de world/santa_monica/meshes y de su carpeta
## del sector 05_04 (una por línea).
## Lo usa tools/sanear_zonas.py.

const FOLDERS: PackedStringArray = ["res://world/santa_monica/meshes/", "res://world/santa_monica/meshes/sector_05_04/"]


func _init() -> void:
	for folder: String in FOLDERS:
		_list(folder)
	quit()


func _list(folder: String) -> void:
	for file: String in DirAccess.get_files_at(folder):
		if not file.ends_with(".res"):
			continue
		var resource: Resource = load(folder + file)
		var mesh: Mesh = resource as Mesh
		var shape: ConcavePolygonShape3D = resource as ConcavePolygonShape3D
		if (mesh != null and mesh.get_surface_count() == 0) or (shape != null and shape.get_faces().is_empty()):
			print("VACIO ", folder + file)
