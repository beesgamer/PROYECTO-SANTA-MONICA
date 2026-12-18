extends SceneTree
## Pasa compacto.glb, suv.glb y pickup.glb (tools/build_vehiculos.py) a mallas .res con los materiales
## del proyecto y crea un VehicleModel por vehículo (el taxi es el compacto con otra pintura y letrero).
##    godot --headless --path . -s res://tools/importar_vehiculos.gd

const DIR: String = "res://assets/models/vehicles/"
const MATERIALS: Dictionary[String, String] = {
	"vidrio": "vehicle_glass", "negro": "vehicle_plastic", "defensa": "vehicle_bumper", "tolva": "vehicle_well",
	"cromo": "vehicle_chrome", "cromo_mate": "vehicle_metal", "ambar": "vehicle_amber", "blanco": "vehicle_reverse",
	"placa": "vehicle_plate", "interior": "vehicle_dash", "tela": "vehicle_seat", "faro": "vehicle_headlight",
	"calavera": "vehicle_taillight", "pintura": "pintura_auto", "letrero": "vehicle_sign", "letras": "vehicle_letters",
}
const COLORS: Dictionary[String, Array] = {
	"compacto": [Color(0.62, 0.07, 0.06), Color(0.36, 0.40, 0.43), Color(0.86, 0.86, 0.83), Color(0.10, 0.22, 0.42)],
	"suv": [Color(0.055, 0.06, 0.065), Color(0.50, 0.50, 0.48), Color(0.22, 0.05, 0.06), Color(0.88, 0.88, 0.86)],
	"pickup": [Color(0.88, 0.88, 0.85), Color(0.42, 0.07, 0.05), Color(0.10, 0.16, 0.13), Color(0.55, 0.47, 0.34)],
	"taxi": [Color(0.90, 0.90, 0.87)],
}

## Manejo (VehicleModel): factores sobre el sedán.
const HANDLING: Dictionary[String, Dictionary] = {
	"compacto": {"mass": 950.0, "acceleration": 0.96, "top_speed": 0.95, "braking": 1.05, "steering": 1.12, "steering_speed": 1.3, "front_grip": 1.04, "rear_grip": 1.04, "engine_pitch": 1.14},
	"taxi": {"mass": 990.0, "acceleration": 0.9, "top_speed": 0.92, "braking": 0.97, "steering": 1.08, "steering_speed": 1.15, "front_grip": 1.0, "rear_grip": 0.96, "engine_pitch": 1.08},
	"suv": {"mass": 1650.0, "acceleration": 0.88, "top_speed": 1.0, "braking": 0.9, "steering": 0.92, "steering_speed": 0.8, "front_grip": 0.96, "rear_grip": 1.0, "engine_pitch": 0.9},
	"pickup": {"mass": 1750.0, "acceleration": 0.94, "top_speed": 1.04, "braking": 0.84, "steering": 0.88, "steering_speed": 0.75, "front_grip": 0.96, "rear_grip": 0.86, "engine_pitch": 0.94, "engine_v8": true},
}


func _init() -> void:
	_run.call_deferred()


func _run() -> void:
	var sizes: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://tools/vehiculos.json"))
	for vehicle: String in sizes:
		var scene: Node = (load(DIR + vehicle + ".glb") as PackedScene).instantiate()
		for node: Node in scene.find_children("*", "MeshInstance3D", true, false):
			var mesh: ArrayMesh = (node as MeshInstance3D).mesh.duplicate() as ArrayMesh
			for surface: int in mesh.get_surface_count():
				var material_name: String = mesh.surface_get_material(surface).resource_name
				mesh.surface_set_material(surface, load("res://assets/materials/%s.tres" % MATERIALS[material_name]) as Material)
			mesh.resource_name = node.name
			ResourceSaver.save(mesh, _mesh_path(node.name), ResourceSaver.FLAG_COMPRESS)
		scene.free()
		_save_model(vehicle, vehicle, sizes[vehicle] as Dictionary)
	_save_model("taxi", "compacto", sizes["compacto"] as Dictionary)
	quit()


func _mesh_path(mesh_name: String) -> String:
	return DIR + mesh_name + ".res"


func _save_model(model_name: String, mesh_name: String, size: Dictionary) -> void:
	var path: String = DIR + model_name + ".tres"
	var model: Resource = (load("res://entities/vehicles/vehicle_model.gd") as GDScript).new() as Resource
	for part: PackedStringArray in [["body", "shell"], ["glass", "greenhouse"], ["roof", "roof"], ["trim", "trim"], ["headlight", "headlight"], ["taillight", "taillight"]]:
		model.set(part[0], load(_mesh_path(mesh_name + "_" + part[1])))
	if model_name == "taxi":
		model.set("extras", [load(_mesh_path("compacto_taxi")), load(_mesh_path("compacto_taxi_texto"))] as Array[ArrayMesh])
	model.set("half_length", size["largo"])
	model.set("width", float(size["ancho"]) * 2.0)
	model.set("height", size["techo"])
	model.set("headlight_position", _vector(size["faro"] as Array))
	model.set("taillight_position", _vector(size["calavera"] as Array))
	model.set("hood_height", float(size["cintura"]) + 0.05)
	model.set("colors", Array(COLORS[model_name], TYPE_COLOR, &"", null))
	var doors: Vector3 = _vector(size["puertas"] as Array)
	var hood: Array = size["cofre"] as Array
	var gate: Array = size["porton"] as Array
	var fuel: Array = size["tapa"] as Array
	var length: float = size["largo"]
	var parameters: Dictionary[StringName, Variant] = {
		&"door_lines": doors, &"belt": size["cintura"], &"sill": size["faldon"], &"arch_radius": float(size["arco"]) + 0.045,
		&"fascia": Vector2(-length + 0.27, length - 0.22), &"hood": Vector2(hood[0], hood[1]), &"trunk": Vector2(99.0, 99.0),
		&"gate": Vector2(gate[0], gate[1]), &"tail_z": length - 0.2, &"fuel": Vector2(fuel[0], fuel[1]),
		&"bed_line": (size["caja"] as Array)[0] - 0.035 if size["caja"] != null else 99.0,
	}
	if model_name == "taxi":
		parameters[&"band_color"] = Color(0.05, 0.27, 0.15, 1.0)
		parameters[&"band_y"] = Vector2(0.60, 0.645)
	model.set("paint_parameters", parameters)
	for key: String in HANDLING[model_name]:
		model.set(key, HANDLING[model_name][key])
	print("%s: %s" % [model_name, error_string(ResourceSaver.save(model, path))])


func _vector(values: Array) -> Vector3:
	return Vector3(values[0], values[1], values[2])
