extends SceneTree
## Comprueba una calle de fachadas: rutas, luces, huecos en la colisión y recorridos a pie por banqueta, guarnición y calzada.
##    godot --headless --path . -s res://tools/validar_calle.gd -- hidalgo
var body: CharacterBody3D
func _init() -> void:
	_run.call_deferred()
func _run() -> void:
	var calle: String = OS.get_cmdline_user_args()[0]
	var bad: int = 0
	var zone: Node3D = Node3D.new()  # todas las zonas vestidas: una calle puede tocar manzanas de varias
	root.add_child(zone)
	for zone_name: String in ["zone_01_centro", "zone_02_cuestas", "zone_03_ribera_puente", "zone_04_poniente", "zone_05_santa_ana"]:
		var path: String = "res://world/santa_monica/%s.tscn" % zone_name
		for l: String in FileAccess.get_file_as_string(path).split("\n"):
			if l.begins_with("[ext_resource"):
				var p: String = l.get_slice("path=\"", 1).get_slice("\"", 0)
				if not ResourceLoader.exists(p): print("RUTA ROTA ", p); bad += 1
		zone.add_child((load(path) as PackedScene).instantiate())
	print("rutas rotas: ", bad)
	print("luces en la calle: ", _lights(zone, calle))
	var data: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://tools/la_piedad/datos/calle_%s.json" % calle))
	await physics_frame
	await physics_frame
	var space: PhysicsDirectSpaceState3D = root.world_3d.direct_space_state
	# Una esfera de 4 cm empujada contra cada frente, cada 10 cm: no debe haber agujeros ni cuerpos ajenos delante.
	var total: int = 0
	var problems: PackedStringArray = []
	var ball: SphereShape3D = SphereShape3D.new()
	ball.radius = 0.04
	for n: Dictionary in data["negocios"]:
		if float(n.get("patio", 0.0)) > 0.0: continue  # su frente no está en la línea de la calle
		var node: Node3D = _building(zone, n["manzana"], calle, n["nombre"])
		var u: float = 0.053
		while u < float(n["ancho"]):
			for y: float in [0.57, 1.03, 2.011, 3.017]:
				total += 1
				var q: PhysicsShapeQueryParameters3D = PhysicsShapeQueryParameters3D.new()
				q.shape = ball
				q.transform.origin = node.global_transform * Vector3(-u, y, -1.0)
				q.motion = node.global_basis * Vector3(0, 0, 2.0)
				var travel: float = space.cast_motion(q)[0] * 2.0
				if travel < 0.9 or travel > 1.4:
					problems.append("%s u=%.2f y=%.2f avance=%.2f" % [n["nombre"], u, y, travel])
			u += 0.097
	print("sondas: ", total, ", con problema: ", problems.size(), " ", problems.slice(0, 1200))
	body = CharacterBody3D.new()
	var shape: CollisionShape3D = CollisionShape3D.new()
	var cap: CapsuleShape3D = CapsuleShape3D.new()
	cap.radius = 0.32; cap.height = 1.72
	shape.shape = cap; shape.position.y = 0.86
	body.add_child(shape); root.add_child(body)
	# La línea de la guarnición evita dar de frente con los postes: van a 1.5 m del muro en banquetas de 1.7.
	var curb_lane: float = 1.15 if not (data["postes"] as Array).is_empty() and float(data["banqueta"]) > 1.6 else 1.45
	var blocks: Dictionary[String, bool] = {}
	for n: Dictionary in data["negocios"]:
		blocks[n["tramo"]] = true
	for block: String in blocks:
		var list: Array = data["negocios"].filter(func(n: Dictionary) -> bool: return n["tramo"] == block)
		var a: Node3D = _building(zone, block.get_slice("/", 0), calle, list[0]["nombre"])
		var last: Dictionary = list[-1]
		var b: Node3D = _building(zone, block.get_slice("/", 0), calle, last["nombre"])
		for lane: Array in [["banqueta", (float(data.get("banqueta", 1.7)) - 0.45) / 2.0], ["guarnición", curb_lane], ["calzada", 3.0]]:
			var d: float = lane[1]
			await _walk("%s %s" % [block, lane[0]], a.global_transform * Vector3(0, 0.3, -d), b.global_transform * Vector3(-float(last["ancho"]), 0.3, -d))
	quit()
func _building(all: Node3D, block: String, calle: String, building: String) -> Node3D:
	for z: Node in all.get_children():
		var found: Node = z.get_node_or_null("Manzanas/%s/ArtRoot/Calle_%s/%s" % [block, calle, building])
		if found != null: return found as Node3D
	return null
func _lights(zone: Node, calle: String) -> int:
	var c: int = 0
	for l: Node in zone.find_children("*", "Light3D", true, false):
		if str(l.get_path()).contains("Calle_" + calle): c += 1
	return c
func _walk(label: String, from: Vector3, to: Vector3) -> void:
	body.global_position = from
	body.velocity = Vector3.ZERO
	var total: float = Vector2(to.x - from.x, to.z - from.z).length()
	var t: int = 0
	var lowest: float = 1e9
	while t < 1800:
		var left: Vector3 = to - body.global_position
		left.y = 0.0
		if left.length() < 0.4: break
		var v: Vector3 = left.normalized() * 5.0
		body.velocity = Vector3(v.x, body.velocity.y - 18.0 / 60.0, v.z)
		body.move_and_slide()
		lowest = minf(lowest, body.global_position.y)
		t += 1
		await physics_frame
	var rest: float = Vector2(to.x - body.global_position.x, to.z - body.global_position.z).length()
	print("recorrido ", label, ": ", "CAE AL VACÍO" if lowest < minf(from.y, to.y) - 1.5 else "OK" if rest < 0.5 else "ATASCADO", " %.1f m en %.1f s (ideal %.1f), y mínima %.2f" % [total, t / 60.0, total / 5.0, lowest])
	if rest >= 0.5:
		for i: int in body.get_slide_collision_count():
			var hit: KinematicCollision3D = body.get_slide_collision(i)
			print("   tope en ", hit.get_position(), " normal ", hit.get_normal(), " con ", (hit.get_collider() as Node).get_path())
