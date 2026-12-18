extends "res://tools/place_plaza.gd"
## Cambia los árboles facetados del blockout (Arbolado/ArtRoot/Arboles_*) de una zona por los de la
## plaza, en el mismo sitio y con el mismo tamaño. La colisión de los troncos no se toca: de ella
## salen los sitios (la malla antigua no los guarda por separado).
##    godot --headless --path . -s res://tools/arbolado_zonas.gd -- zone_02_cuestas zone_03_ribera_puente
## Se puede repetir. No usarlo en zone_01: allí ya lo hace place_plaza.gd.

## Radio del tronco en la colisión por unidad de tamaño del árbol (preparar_mapa.py).
const TRUNK_RADIUS: float = 0.2


func _run() -> void:
	for zone_name: String in OS.get_cmdline_user_args():
		if zone_name.begins_with("zone_01"):
			continue
		var path: String = OUT + zone_name + ".tscn"
		var zone: Node3D = (load(path) as PackedScene).instantiate(PackedScene.GEN_EDIT_STATE_MAIN) as Node3D
		var count: int = _replace_trees(zone)
		_save_scene(zone, path)
		print(zone_name, ": ", count, " árboles")
	quit()


func _replace_trees(zone: Node3D) -> int:
	var placed: Dictionary = {"ArbolA": [] as Array[Transform3D], "ArbolB": [] as Array[Transform3D]}
	var rng: RandomNumberGenerator = RandomNumberGenerator.new()
	rng.seed = 7
	var index: int = 0
	for child: Node in zone.get_node("Arbolado/Collision").get_children():
		var trunk: CollisionShape3D = child as CollisionShape3D
		if trunk == null or not trunk.shape is ConcavePolygonShape3D:
			continue
		for box: AABB in _trunks((trunk.shape as ConcavePolygonShape3D).get_faces()):
			index += 1
			var tree_size: float = maxf(box.size.x, box.size.z) / (2.0 * TRUNK_RADIUS)
			var at: Vector3 = trunk.position + Vector3(box.get_center().x, box.position.y + 0.3, box.get_center().z)
			var turn: Basis = Basis(Vector3.UP, rng.randf_range(0.0, TAU)).scaled(Vector3.ONE * tree_size * 0.85)
			(placed["ArbolA" if index % 2 == 0 else "ArbolB"] as Array[Transform3D]).append(Transform3D(turn, at))
	if index > 0:
		_clear(_art(zone.get_node("Arbolado") as Node3D))
		_scatter(_art(zone.get_node("Arbolado") as Node3D), placed)
	return index


## Una caja por tronco: los árboles están a más de 4 m entre sí y cada tronco mide menos de 1 m.
func _trunks(faces: PackedVector3Array) -> Array[AABB]:
	var boxes: Array[AABB] = []
	for point: Vector3 in faces:
		var found: bool = false
		for i: int in boxes.size():
			var center: Vector3 = boxes[i].get_center()
			if Vector2(center.x - point.x, center.z - point.z).length() < 1.5:
				boxes[i] = boxes[i].expand(point)
				found = true
				break
		if not found:
			boxes.append(AABB(point, Vector3.ZERO))
	return boxes
