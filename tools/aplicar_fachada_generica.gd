extends SceneTree
## Pone fachada_generica.tres (estuco del atlas, shader) en los volúmenes genéricos de la zona 1:
## block_centro_NN(.res / _detalles.res) y centro_fondo.res. Las manzanas especiales (Santuario,
## Escuela, Presidencia, Teatro, plaza) y lo demás que usa fachada_neutra (árboles genéricos,
## pintura vial, barreras) se quedan como están.
##
##   godot --headless --path . -s res://tools/aplicar_fachada_generica.gd
## place_calle.gd y place_portales.gd ya guardan con este material las manzanas que recortan.

const MESHES: String = "res://world/santa_monica/meshes/"
const GENERIC: String = "res://assets/materials/world/fachada_generica.tres"


func _init() -> void:
	var material: Material = load(GENERIC) as Material
	var count: int = 0
	for file: String in DirAccess.get_files_at(MESHES):
		if not is_generic(file.get_basename()):
			continue
		var mesh: ArrayMesh = load(MESHES + file) as ArrayMesh
		if mesh == null:
			continue
		for surface: int in mesh.get_surface_count():
			mesh.surface_set_material(surface, material)
		ResourceSaver.save(mesh, MESHES + file, ResourceSaver.FLAG_COMPRESS)
		count += 1
	print("fachada genérica en %d mallas" % count)
	quit()


## Nombre (sin extensión) de una malla de volumen genérico de la zona 1.
static func is_generic(base_name: String) -> bool:
	if base_name == "centro_fondo":
		return true
	var regex: RegEx = RegEx.create_from_string("^block_centro_\\d+(_detalles)?$")
	return regex.search(base_name) != null
