extends "res://tools/build_santa_monica.gd"
## Casa segura y taller: escribe sus escenas (muebles, zona interior y punto de uso) y las pone dentro
## de su edificio real. Los muros, el piso y la puerta son del edificio.
##    godot --headless --path . -s res://tools/place_interiores.gd
## Se puede repetir. Va después de place_calle.gd de las dos calles y de tools/build_interiores_juego.py.

const FURNITURE: String = "res://assets/models/interiors/"
## Escena, nodo en Interiores, calle, edificio, altura libre, `sube` de su receta y zona del mapa.
const PLACES: Array[Dictionary] = [
	{"file": "casa_segura", "node": "CasaSegura", "street": "riva_palacio_ote", "building": "CasaTejaVerde", "height": 3.3, "lift": 0.06, "zone": "zone_02_cuestas.tscn"},
	{"file": "taller_mecanico", "node": "TallerMecanico", "street": "boulevard_norte", "building": "LlanteraBlanca", "height": 3.9, "lift": 0.0, "zone": "zone_03_ribera_puente.tscn"},
]


func _run() -> void:
	for place: Dictionary in PLACES:
		var building: Dictionary = _find_building(str(place["street"]), str(place["building"]))
		if building.is_empty():
			printerr("No está ", place["building"])
			quit(1)
			return
		var width: float = float(building["ancho"])
		var depth: float = float((building["planta"] as Array)[2][1])
		_build_scene(place, width, depth)
		_place(place, building, width, depth)
	print("Interiores colocados")
	quit()


func _find_building(street: String, building_name: String) -> Dictionary:
	var data: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(DATA + "calle_%s.json" % street)) as Dictionary
	for entry: Dictionary in data["negocios"]:
		if entry["nombre"] == building_name:
			return entry
	return {}


func _build_scene(place: Dictionary, width: float, depth: float) -> void:
	var interior: Node3D = Node3D.new()
	interior.name = str(place["node"])
	var art: Node3D = _add(interior, Node3D.new(), "ArtRoot") as Node3D
	_instance(art, FURNITURE + str(place["file"]) + ".glb", "Muebles")
	var zone: Node3D = _instance(interior, "res://world/interior_zone.tscn", "InteriorZone")
	zone.set(&"zone_size", _v(width - 0.6, float(place["height"]), depth - 0.6))
	if place["node"] == "TallerMecanico":
		zone.set(&"interior_name", "Taller Mecánico")
		zone.set(&"interior_view_distance", 150.0)
		zone.set(&"include_vehicles", true)
		_instance(interior, "res://world/repair_point.tscn", "PuntoDeReparacion").position = _v(0.3, 0.02, 0.2)
	else:
		zone.set(&"interior_name", "Casa Segura")
		zone.set(&"interior_view_distance", 80.0)
		_instance(interior, "res://world/save_point.tscn", "PuntoDeGuardado").position = _v(1.2, 0.02, 0.6)
	_save_scene(interior, OUT + "interiors/%s.tscn" % place["file"])


## El piso del local queda 4 cm sobre el punto más alto de la banqueta (Edificio.piso en fachadas_kit.py).
func _place(place: Dictionary, building: Dictionary, width: float, depth: float) -> void:
	var path: String = OUT + str(place["zone"])
	var zone: Node3D = (load(path) as PackedScene).instantiate(PackedScene.GEN_EDIT_STATE_MAIN) as Node3D
	var floor_height: float = 0.0
	for height: float in building["piso"]:
		floor_height = maxf(floor_height, height)
	var basis: Basis = Basis(Vector3.UP, float(building["yaw"]))
	var node: Node3D = zone.get_node("Interiores/" + str(place["node"])) as Node3D
	node.transform = Transform3D(basis, _vec(building["p"]) + basis * _v(-width * 0.5, floor_height + 0.04 + float(place["lift"]), depth * 0.5))
	_save_scene(zone, path)
