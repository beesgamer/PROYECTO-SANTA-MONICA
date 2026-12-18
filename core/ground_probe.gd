class_name GroundProbe
extends RefCounted
## Apoya objetos en el suelo con un rayo vertical: solo cuenta la geometría fija
## (StaticBody3D de la capa WORLD), no el jugador ni las cajas sueltas.

const RAY_UP: float = 1.0
const RAY_DOWN: float = 12.0
## Cuerpos que no son suelo y se pueden atravesar antes de rendirse.
const MAX_SKIPPED_BODIES: int = 4


## Coloca `node` sobre el suelo que tenga debajo, plano sobre la pendiente y girado `yaw`
## radianes. Devuelve false, sin moverlo, si no hay suelo (o aún no está cargado).
static func settle(node: Node3D, yaw: float) -> bool:
	var state: PhysicsDirectSpaceState3D = node.get_world_3d().direct_space_state
	var from: Vector3 = node.global_position + Vector3.UP * RAY_UP
	var query: PhysicsRayQueryParameters3D = PhysicsRayQueryParameters3D.create(
		from, from + Vector3.DOWN * (RAY_UP + RAY_DOWN), PhysicsLayers.WORLD
	)
	var skipped: Array[RID] = []
	for attempt: int in MAX_SKIPPED_BODIES:
		var hit: Dictionary = state.intersect_ray(query)
		if hit.is_empty():
			return false
		if hit["collider"] is StaticBody3D:
			var normal: Vector3 = hit["normal"]
			var point: Vector3 = hit["position"]
			node.global_transform = Transform3D(_get_ground_basis(normal, yaw), point)
			return true
		skipped.append(hit["rid"])
		query.exclude = skipped
	return false


static func _get_ground_basis(normal: Vector3, yaw: float) -> Basis:
	return Basis(Quaternion(Vector3.UP, normal)) * Basis(Vector3.UP, yaw)
