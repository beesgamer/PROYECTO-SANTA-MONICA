class_name WaypointGraph
extends Node3D
## Red de puntos conectados (nodo del nivel). La ciudad usa dos: la de calles, para que
## las patrullas rodeen las manzanas, y la de banquetas, para los peatones.
##
## Los puntos están en coordenadas globales: deja el nodo en el origen. `links` son
## parejas de índices (a, b, a, b…) y se recorren en los dos sentidos.
##
## Si está en el grupo ROAD_GROUP, el minimapa dibuja sus conexiones como calles.

const ROAD_GROUP: StringName = &"road_graph"

## Lo más lejos (m) que puede empezar una conexión que corte un tramo, y desnivel entre dos calles distintas.
const LINK_REACH: float = 40.0
const LEVEL_GAP: float = 4.0

@export var points: PackedVector3Array = PackedVector3Array()
@export var links: PackedInt32Array = PackedInt32Array()
## Pasos solo para peatones (parejas de puntos): el minimapa los dibuja, pero nadie conduce por ellos.
@export var footpaths: PackedVector3Array = PackedVector3Array()

var _astar: AStar3D


func get_neighbors(index: int) -> PackedInt64Array:
	return _get_astar().get_point_connections(index)


## Índice del punto más cercano (-1 si la red está vacía).
func find_closest(location: Vector3) -> int:
	return _get_astar().get_closest_point(location)


## true si el tramo de `from` a `to` corta alguna conexión de esta red (en planta, a la misma altura).
func is_crossed_by(from: Vector3, to: Vector3) -> bool:
	var a: Vector2 = Vector2(from.x, from.z)
	var b: Vector2 = Vector2(to.x, to.z)
	for pair: int in floori(links.size() / 2.0):
		var c: Vector3 = points[links[pair * 2]]
		if absf(c.x - from.x) > LINK_REACH or absf(c.z - from.z) > LINK_REACH or absf(c.y - from.y) > LEVEL_GAP:
			continue
		var d: Vector3 = points[links[pair * 2 + 1]]
		if Geometry2D.segment_intersects_segment(a, b, Vector2(c.x, c.z), Vector2(d.x, d.z)) != null:
			return true
	return false


## Punto al que conducir desde `from` para llegar a `to` siguiendo la red: el que queda
## `look_ahead` metros más adelante en la ruta (o `to`, si la ruta es más corta).
func get_steering_point(from: Vector3, to: Vector3, look_ahead: float) -> Vector3:
	var astar: AStar3D = _get_astar()
	if astar.get_point_count() == 0:
		return to
	var route: PackedVector3Array = astar.get_point_path(astar.get_closest_point(from), astar.get_closest_point(to))
	var first: int = 0
	if route.size() >= 2 and (from - route[0]).dot(route[1] - route[0]) > 0.0:
		first = 1  # El punto más cercano ya quedó atrás.
	var previous: Vector3 = from
	var remaining: float = look_ahead
	for index: int in range(first, route.size()):
		var step: float = previous.distance_to(route[index])
		if step >= remaining:
			return previous.lerp(route[index], remaining / step)
		remaining -= step
		previous = route[index]
	return to


func _get_astar() -> AStar3D:
	if _astar == null:
		_astar = AStar3D.new()
		for index: int in points.size():
			_astar.add_point(index, points[index])
		for pair: int in floori(links.size() / 2.0):
			_astar.connect_points(links[pair * 2], links[pair * 2 + 1])
	return _astar
