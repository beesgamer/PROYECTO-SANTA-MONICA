extends "res://tools/build_santa_monica.gd"
## Coloca una calle vestida (tools/build_calle_<nombre>.py) en la zona de cada manzana, sin tocar las demás:
## 1. Cambia las mallas de banqueta y de la manzana por las recortadas que deja preparar_mapa.py.
## 2. Instancia los negocios en <manzana>/ArtRoot/Calle_<nombre> y el suelo, la fuente y el
##    mobiliario en Suelo/ArtRoot/Calle_<nombre>.
##    godot --headless --path . -s res://tools/place_calle.gd -- plaza_1   (explanada: solo el suelo; teatro: foro, escuela y mobiliario)
##    ... -- manzana Block_Centro_08 [otra]   solo regenera los volúmenes genéricos de esas manzanas
## Las calles de CALLES_FACHADAS (hidalgo...) solo recortan sus manzanas, colocan los edificios en
## <manzana>/ArtRoot/Calle_<nombre> y ponen al suelo de la zona sus materiales con textura.
## Se puede repetir. Va después de place_plaza.gd. No crea luces.
## Las manzanas del sector 05_04 (Block_Poniente_*, Block_SantaAna_*) van en zone_04_poniente y
## zone_05_santa_ana, y su volumen genérico sale de datos/sector_05_04.bin (preparar_sector.py).

const KIT: String = "res://assets/models/streets/"
const ZONE_PATH: String = OUT + "zone_01_centro.tscn"
## Manzana de los negocios de cada calle; vacío si solo es suelo.
const BLOCK_OF_STREET: Dictionary = {"plaza_1": "Block_Centro_10", "explanada": "", "teatro": "Block_Centro_08"}
const GROUND_LAYERS: Dictionary = {"Banquetas": "cantera_banqueta.tres"}

const STREET_MATERIALS: String = "res://assets/materials/streets/"
const GROUND_TEXTURED: Dictionary = {"Asfalto": "asfalto_escaneado.tres", "Banquetas": "calles_suelo_banqueta.tres"}
const SECTOR_DATA: String = DATA + "sector_05_04"
const SECTOR_MESHES: String = OUT + "meshes/sector_05_04/"
const SECTOR_ZONES: Dictionary[String, String] = {"Block_Poniente": "zone_04_poniente", "Block_SantaAna": "zone_05_santa_ana"}

var _street: Dictionary = {}
## Datos de mapa.json o de sector_05_04.json, según la manzana (los lee _entries y _load_mesh).
var _original_map: Dictionary = {}
var _original_vertices: PackedFloat32Array = PackedFloat32Array()
var _sector_map: Dictionary = {}
var _sector_vertices: PackedFloat32Array = PackedFloat32Array()


func _run() -> void:
	var arguments: PackedStringArray = OS.get_cmdline_user_args()
	var street_name: String = arguments[0] if not arguments.is_empty() else ""
	if street_name.is_empty() or (street_name != "manzana" and not FileAccess.file_exists(DATA + "calle_%s.json" % street_name)):
		printerr("Indica una calle con datos/calle_<nombre>.json: -- plaza_1, explanada, teatro, hidalgo...")
		quit(1)
		return
	_map = JSON.parse_string(FileAccess.get_file_as_string(DATA + "mapa.json")) as Dictionary
	if street_name == "manzana":  # -- manzana Block_Centro_08: solo regenera sus mallas genéricas
		_vertices = FileAccess.get_file_as_bytes(DATA + "mapa.bin").to_float32_array()
		_facade = load(MATERIALS + "fachada_generica.tres") as Material
		for block_name: String in arguments.slice(1):
			_update_block(block_name)
		print("Manzanas regeneradas: ", arguments.slice(1))
		print("Falta: resolver_zfighting.gd, acabar_genericos.gd y `python3 tools/sanear_zonas.py` (quita las mallas que queden vacías)")
		quit()
		return
	_street = JSON.parse_string(FileAccess.get_file_as_string(DATA + "calle_%s.json" % street_name)) as Dictionary
	_vertices = FileAccess.get_file_as_bytes(DATA + "mapa.bin").to_float32_array()
	_facade = load(MATERIALS + "fachada_generica.tres") as Material  # volúmenes genéricos de manzana
	if _street.has("senales"):
		_place_facades(street_name)
		return
	var block_name: String = BLOCK_OF_STREET[street_name]
	_update_ground()
	var zone: Node3D = (load(ZONE_PATH) as PackedScene).instantiate(PackedScene.GEN_EDIT_STATE_MAIN) as Node3D
	if block_name.is_empty():
		var pavement: Node3D = _fresh(zone.get_node("Suelo/ArtRoot"), "Calle_" + street_name)
		_instance(pavement, KIT + street_name + "/suelo.glb", "Suelo").position = _vec(_street["origen"])
		_save_scene(zone, ZONE_PATH)
		print("Suelo %s colocado" % street_name)
		quit()
		return
	_update_block(block_name)
	if street_name == "teatro":
		_place_theatre(zone)
		_save_scene(zone, ZONE_PATH)
		print("Teatro del Pueblo y costado del Santuario colocados")
		quit()
		return
	var block: Node3D = zone.get_node("Manzanas/" + block_name) as Node3D
	var shops: Node3D = _fresh(_art(block), "Calle_" + street_name)
	var folder: String = KIT + street_name + "/"
	for entry: Dictionary in _street["negocios"]:
		var shop_name: String = entry["nombre"]
		var shop: Node3D = _instance(shops, folder + "negocio_" + _snake(shop_name) + ".glb", shop_name)
		shop.position = _vec(entry["p"]) - block.position
		shop.rotation.y = float(entry["yaw"])
	var ground: Node3D = _fresh(zone.get_node("Suelo/ArtRoot"), "Calle_" + street_name)
	var origin: Vector3 = _vec(_street["negocios"][0]["p"])
	_instance(ground, folder + "suelo.glb", "Suelo").position = origin
	_instance(ground, folder + "mobiliario.glb", "Mobiliario").position = origin
	var fountain: Node3D = _instance(ground, folder + "fuente.glb", "Fuente")
	fountain.position = _vec(_street["fuente"]["p"])
	fountain.rotation.y = float(_street["fuente"]["yaw"])
	_remove_old_fountain(zone, fountain.position)
	_save_scene(zone, ZONE_PATH)
	print("Calle %s colocada: %d negocios" % [street_name, (_street["negocios"] as Array).size()])
	quit()


## Calle de fachadas: no toca la malla ni la colisión del suelo.
func _place_facades(street_name: String) -> void:
	var zones: Dictionary[String, Node3D] = {}  # cada manzana va en la escena de su zona
	var folder: String = KIT + street_name + "/"
	var groups: Dictionary[String, Node3D] = {}
	for entry: Dictionary in _street["negocios"]:
		var block_name: String = entry["manzana"]
		var zone_path: String = _zone_of(block_name)
		if not zones.has(zone_path):
			zones[zone_path] = (load(zone_path) as PackedScene).instantiate(PackedScene.GEN_EDIT_STATE_MAIN) as Node3D
		var block: Node3D = zones[zone_path].get_node("Manzanas/" + block_name) as Node3D
		if not groups.has(block_name):
			_update_block(block_name)
			groups[block_name] = _fresh(_art(block), "Calle_" + street_name)
		var building: Node3D = _instance(groups[block_name], folder + str(entry["nombre"]).to_snake_case() + ".glb", entry["nombre"])
		building.position = _vec(entry["p"]) - block.position
		building.rotation.y = float(entry["yaw"])
	# El mobiliario va en la zona de la primera manzana.
	var first: Node3D = zones[_zone_of(str(_street["negocios"][0]["manzana"]))]
	var ground: Node3D = _fresh(first.get_node("Suelo/ArtRoot"), "Calle_" + street_name)
	if ResourceLoader.exists(folder + "mobiliario.glb"):
		_instance(ground, folder + "mobiliario.glb", "Mobiliario").position = _vec(_street["origen"])
	for zone_path: String in zones:
		for child: Node in zones[zone_path].get_node("Suelo/ArtRoot").get_children():
			var mesh_node: MeshInstance3D = child as MeshInstance3D
			for layer: String in GROUND_TEXTURED:
				if mesh_node != null and mesh_node.name.begins_with(layer):
					mesh_node.material_override = load(STREET_MATERIALS + str(GROUND_TEXTURED[layer])) as Material
		_save_scene(zones[zone_path], zone_path)
	print("Calle %s colocada: %d edificios en %s" % [street_name, (_street["negocios"] as Array).size(), ", ".join(PackedStringArray(groups.keys()))])
	quit()


func _zone_of(block_name: String) -> String:
	var sector_prefix: String = _sector_prefix(block_name)
	if not sector_prefix.is_empty():
		return OUT + SECTOR_ZONES[sector_prefix] + ".tscn"
	if block_name.begins_with("Block_Cuestas"):
		return OUT + "zone_02_cuestas.tscn"
	return OUT + "zone_03_ribera_puente.tscn" if block_name.begins_with("Block_Ribera") else ZONE_PATH


## El foro y la escuela sustituyen a sus bloques provisionales; su colisión viene en el .glb.
func _place_theatre(zone: Node3D) -> void:
	var folder: String = KIT + "teatro/"
	for pair: Array in [["Block_Centro_Teatro", "foro", "Foro"], ["Block_Centro_Escuela", "escuela", "Escuela"]]:
		var block: Node3D = zone.get_node("Manzanas/" + str(pair[0])) as Node3D
		var art: Node3D = _art(block)
		for child: Node in art.get_children():
			art.remove_child(child)
			child.free()
		if block.has_node("Collision"):
			var old: Node = block.get_node("Collision")
			block.remove_child(old)
			old.free()
		var data: Dictionary = _street[pair[1]]
		var model: Node3D = _instance(art, folder + str(pair[1]) + ".glb", str(pair[2]))
		model.position = _vec(data["p"]) - block.position
		model.rotation.y = float(data["yaw"])
	var ground: Node3D = _fresh(zone.get_node("Suelo/ArtRoot"), "Calle_teatro")
	_instance(ground, folder + "mobiliario.glb", "Mobiliario").position = _vec(_street["asta"]["p"])


func _snake(text: String) -> String:
	return "ofy" if text == "OFY" else text.to_snake_case()


func _fresh(parent: Node, node_name: String) -> Node3D:
	if parent.has_node(node_name):
		var old: Node = parent.get_node(node_name)
		parent.remove_child(old)
		old.free()
	return _add(parent, Node3D.new(), node_name) as Node3D


## Lo que se queda sin geometría se guarda vacío solo hasta que tools/sanear_zonas.py quite el nodo y el
## recurso: un nodo con malla o colisión vacía da "array_len == 0" en el editor.
func _update_block(block_name: String) -> void:
	var in_sector: bool = not _sector_prefix(block_name).is_empty()
	_use_sector_data(in_sector)
	var folder: String = SECTOR_MESHES if in_sector else OUT + "meshes/"
	var has_details: bool = false
	var has_blockout: bool = false
	for entry: Dictionary in _entries("manzana"):  # de cualquier zona
		if entry["nombre"] != block_name:
			continue
		var origin: Vector3 = _vec(entry["origen"])
		var path: String = folder + block_name.to_lower()
		if entry["capa"] == "Blockout":
			has_blockout = true
			ResourceSaver.save(_load_mesh(entry, origin, _facade), path + ".res", ResourceSaver.FLAG_COMPRESS)
			ResourceSaver.save(_load_shape(entry, origin), path + "_col.res", ResourceSaver.FLAG_COMPRESS)
		else:
			has_details = true
			ResourceSaver.save(_load_mesh(entry, origin, _facade), path + "_detalles.res", ResourceSaver.FLAG_COMPRESS)
	if not has_blockout and ResourceLoader.exists(folder + "%s.res" % block_name.to_lower()):
		ResourceSaver.save(ArrayMesh.new(), folder + "%s.res" % block_name.to_lower(), ResourceSaver.FLAG_COMPRESS)
		ResourceSaver.save(ConcavePolygonShape3D.new(), folder + "%s_col.res" % block_name.to_lower(), ResourceSaver.FLAG_COMPRESS)
	if not has_details:  # ya no queda nada genérico a la vista: sin esto se vería la versión anterior
		var old: String = folder + "%s_detalles.res" % block_name.to_lower()
		if ResourceLoader.exists(old):
			ResourceSaver.save(ArrayMesh.new(), old, ResourceSaver.FLAG_COMPRESS)
	_use_sector_data(false)


func _sector_prefix(block_name: String) -> String:
	for prefix: String in SECTOR_ZONES:
		if block_name.begins_with(prefix + "_"):
			return prefix
	return ""


## Cambia _map y _vertices a los del sector 05_04 (se cargan la primera vez) o de vuelta a los de mapa.json.
func _use_sector_data(on: bool) -> void:
	if _original_map.is_empty():
		_original_map = _map
		_original_vertices = _vertices
	if on and _sector_map.is_empty():
		_sector_map = JSON.parse_string(FileAccess.get_file_as_string(SECTOR_DATA + ".json")) as Dictionary
		_sector_vertices = FileAccess.get_file_as_bytes(SECTOR_DATA + ".bin").to_float32_array()
	_map = _sector_map if on else _original_map
	_vertices = _sector_vertices if on else _original_vertices


## Las banquetas sin el tramo vestido: ese suelo y su colisión vienen en suelo.glb.
func _update_ground() -> void:
	for entry: Dictionary in _entries("suelo", 0):
		var layer: String = entry["capa"]
		if not GROUND_LAYERS.has(layer):
			continue
		var path: String = OUT + "meshes/centro_%s_%s" % [layer.to_lower(), str(entry["trozo"]).to_lower()]
		if not ResourceLoader.exists(path + ".res"):
			printerr("Falta ", path)
			continue
		var current: ConcavePolygonShape3D = load(path + "_col.res") as ConcavePolygonShape3D
		if current.get_faces().size() == int(entry["vertices"]):
			continue
		var material: Material = load(MATERIALS + str(GROUND_LAYERS[layer])) as Material
		ResourceSaver.save(_load_mesh(entry, Vector3.ZERO, material), path + ".res", ResourceSaver.FLAG_COMPRESS)
		ResourceSaver.save(_load_shape(entry, Vector3.ZERO), path + "_col.res", ResourceSaver.FLAG_COMPRESS)
		print("Suelo recortado: ", path.get_file())


## La fuente provisional que place_plaza.gd deja en este mismo sitio.
func _remove_old_fountain(zone: Node3D, at: Vector3) -> void:
	var block: Node3D = zone.get_node("Manzanas/Block_Centro_PlazaPrincipal") as Node3D
	var fountains: Node = block.get_node_or_null("ArtRoot/Fuentes")
	if fountains == null:
		return
	for child: Node in fountains.get_children():
		var fountain: Node3D = child as Node3D
		if (fountain.position + block.position).distance_to(at) < 2.0:
			fountains.remove_child(fountain)
			fountain.free()
