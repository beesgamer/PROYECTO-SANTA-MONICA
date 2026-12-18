extends SceneTree
## Lista las mallas sin superficies y las colisiones sin caras de world/santa_monica/meshes (una por línea).
## Lo usa tools/sanear_zonas.py.

const MESHES: String = "res://world/santa_monica/meshes/"


func _init() -> void:
	for file: String in DirAccess.get_files_at(MESHES):
		if not file.ends_with(".res"):
			continue
		var resource: Resource = load(MESHES + file)
		var mesh: Mesh = resource as Mesh
		var shape: ConcavePolygonShape3D = resource as ConcavePolygonShape3D
		if (mesh != null and mesh.get_surface_count() == 0) or (shape != null and shape.get_faces().is_empty()):
			print("VACIO ", MESHES + file)
	quit()
