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

## Desnivel (m) a partir del cual dos calles que se cruzan en planta son distintas (puente y calle de abajo).
const LEVEL_GAP: float = 4.0
## Lado (m) de las celdas del índice de conexiones: la red de toda la ciudad tiene decenas de miles.
const CELL_SIZE: float = 64.0

@export var points: PackedVector3Array = PackedVector3Array()
@export var links: PackedInt32Array = PackedInt32Array()
## Pasos solo para peatones (parejas de puntos): el minimapa los dibuja, pero nadie conduce por ellos.
@export var footpaths: PackedVector3Array = PackedVector3Array()

var _astar: AStar3D
## Celda → índices de las conexiones (parejas de `links`) que la tocan.
var _cells: Dictionary[Vector2i, PackedInt32Array] = {}
var _cells_ready: bool = false


func get_neighbors(index: int) -> PackedInt64Array:
	return _get_astar().get_point_connections(index)


## Índice del punto más cercano (-1 si la red está vacía).
func find_closest(location: Vector3) -> int:
	return _get_astar().get_closest_point(location)


## true si el tramo de `from` a `to` corta alguna conexión de esta red (en planta, a la misma altura).
func is_crossed_by(from: Vector3, to: Vector3) -> bool:
	var a: Vector2 = Vector2(from.x, from.z)
	var b: Vector2 = Vector2(to.x, to.z)
	for pair: int in _pairs_in(Rect2(a, Vector2.ZERO).expand(b)):
		var c: Vector3 = points[links[pair * 2]]
		if absf(c.y - from.y) > LEVEL_GAP:
			continue
		var d: Vector3 = points[links[pair * 2 + 1]]
		if Geometry2D.segment_intersects_segment(a, b, Vector2(c.x, c.z), Vector2(d.x, d.z)) != null:
			return true
	return false


## Conexiones (índices de pareja: puntos `links[i * 2]` y `links[i * 2 + 1]`) a menos de `radius` de `center`, en planta.
## Puede incluir alguna un poco más lejana: sirve para descartar rápido, no para medir.
func get_links_near(center: Vector3, radius: float) -> PackedInt32Array:
	return _pairs_in(Rect2(center.x - radius, center.z - radius, radius * 2.0, radius * 2.0))


func _pairs_in(area: Rect2) -> PackedInt32Array:
	_build_cells()
	var found: PackedInt32Array = PackedInt32Array()
	var low: Vector2i = Vector2i((area.position / CELL_SIZE).floor())
	var high: Vector2i = Vector2i((area.end / CELL_SIZE).floor())
	var single: bool = low == high
	for cell_x: int in range(low.x, high.x + 1):
		for cell_y: int in range(low.y, high.y + 1):
			var cell: PackedInt32Array = _cells.get(Vector2i(cell_x, cell_y), PackedInt32Array())
			if single:
				return cell
			for pair: int in cell:
				if not found.has(pair):
					found.append(pair)
	return found


## Una conexión entra en todas las celdas que toca su rectángulo.
func _build_cells() -> void:
	if _cells_ready:
		return
	_cells_ready = true
	for pair: int in floori(links.size() / 2.0):
		var c: Vector3 = points[links[pair * 2]]
		var d: Vector3 = points[links[pair * 2 + 1]]
		var low: Vector2i = Vector2i((Vector2(minf(c.x, d.x), minf(c.z, d.z)) / CELL_SIZE).floor())
		var high: Vector2i = Vector2i((Vector2(maxf(c.x, d.x), maxf(c.z, d.z)) / CELL_SIZE).floor())
		for cell_x: int in range(low.x, high.x + 1):
			for cell_y: int in range(low.y, high.y + 1):
				var key: Vector2i = Vector2i(cell_x, cell_y)
				if not _cells.has(key):
					_cells[key] = PackedInt32Array()
				_cells[key].append(pair)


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
