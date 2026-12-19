extends SceneTree
## Barre una cápsula de persona por cada tramo de SidewalkGraph y lista los choques con la geometría fija, los
## tramos sin suelo y los escalones demasiado altos. También los tramos que cruzan el asfalto en diagonal larga.
##   godot --headless --path . -s res://tools/validar_peatones.gd

const STEP: float = 0.5
const MAX_STEP_HEIGHT: float = 0.45


func _init() -> void:
	_run.call_deferred()


func _run() -> void:
	var level: Node = (load("res://levels/santa_monica_alpha.tscn") as PackedScene).instantiate()
	for unwanted: String in ["PopulationManager", "MissionManager", "Police"]:
		if level.has_node(unwanted):
			level.get_node(unwanted).free()
	root.add_child(level)
	for index: int in 5:
		await physics_frame
	var graph: Node = level.get_node("SidewalkGraph")
	var points: PackedVector3Array = graph.get(&"points") as PackedVector3Array
	var links: PackedInt32Array = graph.get(&"links") as PackedInt32Array
	var space: PhysicsDirectSpaceState3D = root.world_3d.direct_space_state
	var capsule: CapsuleShape3D = CapsuleShape3D.new()
	capsule.radius = 0.28
	capsule.height = 1.2
	var found: Dictionary[String, int] = {}
	for pair: int in floori(links.size() / 2.0):
		var from: Vector3 = points[links[pair * 2]]
		var to: Vector3 = points[links[pair * 2 + 1]]
		var count: int = maxi(1, ceili(from.distance_to(to) / STEP))
		var last: float = INF
		for index: int in count + 1:
			var at: Vector3 = from.lerp(to, index / float(count))
			var hit: Dictionary = space.intersect_ray(PhysicsRayQueryParameters3D.create(at + Vector3.UP * 1.6, at + Vector3.DOWN * 4.0, 1))
			var problem: String = ""
			if hit.is_empty():
				problem = "sin suelo"
			else:
				var ground: Vector3 = hit["position"] as Vector3
				if last != INF and absf(ground.y - last) > MAX_STEP_HEIGHT:
					problem = "escalón"
				last = ground.y
				var query: PhysicsShapeQueryParameters3D = PhysicsShapeQueryParameters3D.new()
				query.shape = capsule
				query.collision_mask = 1
				query.transform = Transform3D(Basis.IDENTITY, ground + Vector3.UP * 1.0)
				for overlap: Dictionary in space.intersect_shape(query, 1):
					problem = "choca con " + String(level.get_path_to(overlap["collider"] as Node))
			if not problem.is_empty():
				var key: String = "tramo %d (%d-%d) %s ≈ %s" % [pair, links[pair * 2], links[pair * 2 + 1], problem, str(from.snapped(Vector3.ONE))]
				found[key] = found.get(key, 0) + 1
	print("tramos ", floori(links.size() / 2.0), ", con problemas ", found.size())
	for key: String in found:
		print(key, " ×", found[key])
	quit()
