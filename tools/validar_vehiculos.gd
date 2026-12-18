extends SceneTree
## Barre una caja del tamaño de un coche por TrafficCircuit y por cada calle de RoadGraph y lista
## los choques con la geometría fija (fachadas, postes, puestos).
##   godot --headless --path . -s res://tools/validar_vehiculos.gd

func _init() -> void: _r.call_deferred()
func _r() -> void:
	var level: Node = (load("res://levels/santa_monica_alpha.tscn") as PackedScene).instantiate()
	for n: String in ["PopulationManager", "Population", "MissionManager"]:
		if level.has_node(n): level.get_node(n).free()
	root.add_child(level)
	for i: int in 5: await physics_frame
	var lineas: Array = []
	for p: Node in level.find_children("*", "Path3D", true, false):
		var c: Curve3D = (p as Path3D).curve
		var pts: PackedVector3Array = PackedVector3Array()
		var d: float = 0.0
		while d < c.get_baked_length():
			pts.append((p as Path3D).global_transform * c.sample_baked(d)); d += 1.0
		lineas.append([String(p.name), pts])
	for g: Node in level.find_children("RoadGraph", "", true, false):
		var pos: Variant = g.get("points"); var ed: Variant = g.get("links")
		print("grafo ", g.get_path(), " ", typeof(pos), " ", typeof(ed), " ", pos.size() if pos != null else -1, " ", ed.size() if ed != null else -1)
		if pos != null and ed != null:
			for k: int in range(0, ed.size(), 2):
				var a: Vector3 = pos[ed[k]]
				var b: Vector3 = pos[ed[k + 1]]
				var q: PackedVector3Array = PackedVector3Array()
				for s: int in int(a.distance_to(b)) + 1: q.append(a.move_toward(b, s))
				lineas.append(["grafo", q])
	var sp: PhysicsDirectSpaceState3D = root.world_3d.direct_space_state
	var box: BoxShape3D = BoxShape3D.new(); box.size = Vector3(1.8, 0.9, 4.2)
	var t: Dictionary = {}; var n: int = 0
	for l: Array in lineas:
		var q: PackedVector3Array = l[1]
		for i: int in range(0, q.size() - 1):
			var dir: Vector3 = (q[i + 1] - q[i]); dir.y = 0
			if dir.length() < 0.01: continue
			var hit: Dictionary = sp.intersect_ray(PhysicsRayQueryParameters3D.create(q[i] + Vector3.UP * 2.5, q[i] + Vector3.DOWN * 6, 1))
			if hit.is_empty(): print("sin suelo ", l[0], " ", q[i]); continue
			var pr: PhysicsShapeQueryParameters3D = PhysicsShapeQueryParameters3D.new()
			pr.shape = box; pr.collision_mask = 1
			pr.transform = Transform3D(Basis.looking_at(dir.normalized()), (hit["position"] as Vector3) + Vector3.UP * 1.35)
			n += 1
			for h: Dictionary in sp.intersect_shape(pr, 4):
				var r: String = l[0] + " ↔ " + String(level.get_path_to(h["collider"]))
				if not t.has(r): t[r] = [0, q[i]]
				t[r][0] += 1
	print("posiciones ", n, " lineas ", lineas.size())
	for r: String in t: print("choque ", r, " ", t[r])
	quit()
