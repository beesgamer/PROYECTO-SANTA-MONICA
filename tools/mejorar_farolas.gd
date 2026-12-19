extends SceneTree
## Vidrio transparente y foco para las farolas de la plaza (plaza_farola[_lejos].res). Repetible.
## Ejecutarlo después de place_plaza.gd, que vuelve a escribir esas mallas:
##   godot --headless --path . -s res://tools/mejorar_farolas.gd

const Faroles = preload("res://tools/faroles.gd")
const MESHES: String = "res://world/santa_monica/meshes/"
## Celda "vidrio" de plaza_atlas (2048 px), con su margen.
const GLASS_CELL: Rect2 = Rect2(1400.0, 1016.0, 144.0, 144.0)


func _init() -> void:
	for entry: Array in [["plaza_farola.res", 0.055], ["plaza_farola_lejos.res", 0.0]]:
		var path: String = MESHES + str(entry[0])
		var better: ArrayMesh = Faroles.upgrade(load(path) as ArrayMesh, _is_glass, float(entry[1]))
		if better == null:
			print(path, ": ya tenía vidrio")
			continue
		print(path, ": ", error_string(ResourceSaver.save(better, path, ResourceSaver.FLAG_COMPRESS)), ", superficies ", better.get_surface_count())
	quit()


func _is_glass(uv: Vector2, _color: Color, _normal: Vector3) -> bool:
	return GLASS_CELL.has_point(uv * 2048.0)
