extends SceneTree
## Pasa las mallas de assets/models/vehicles/sedan.glb (tools/build_sedan.py) a los sedan_*.res que
## usan las escenas, con los materiales del proyecto y los niveles de detalle del importador.
##    godot --headless --path . -s res://tools/importar_sedan.gd

const DIR: String = "res://assets/models/vehicles/"
const MATERIALS: Dictionary[String, String] = {
	"vidrio": "vehicle_glass", "negro": "vehicle_plastic", "defensa": "vehicle_bumper", "tolva": "vehicle_well",
	"cromo": "vehicle_chrome", "cromo_mate": "vehicle_metal", "ambar": "vehicle_amber", "blanco": "vehicle_reverse",
	"placa": "vehicle_plate", "interior": "vehicle_dash", "tela": "vehicle_seat", "faro": "vehicle_headlight",
	"calavera": "vehicle_taillight", "pintura": "pintura_auto",
}


func _init() -> void:
	var scene: Node = (load(DIR + "sedan.glb") as PackedScene).instantiate()
	for node: Node in scene.find_children("*", "MeshInstance3D", true, false):
		var mesh: ArrayMesh = (node as MeshInstance3D).mesh.duplicate() as ArrayMesh
		for surface: int in mesh.get_surface_count():
			var material_name: String = mesh.surface_get_material(surface).resource_name
			mesh.surface_set_material(surface, load("res://assets/materials/%s.tres" % MATERIALS[material_name]) as Material if MATERIALS.has(material_name) else null)
		mesh.resource_name = node.name
		var error: Error = ResourceSaver.save(mesh, DIR + String(node.name) + ".res", ResourceSaver.FLAG_COMPRESS)
		print("%s: %d superficies, %s" % [node.name, mesh.get_surface_count(), error_string(error)])
	scene.free()
	quit()
