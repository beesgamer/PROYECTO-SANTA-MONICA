class_name Minimap
extends Control
## Radar 2D dibujado por completo en _draw(): sin SubViewport ni cámara extra. Todas las
## formas van en un solo lote (ShapeBatch), es decir, en un draw call.
##
## Gira con la cámara (arriba = hacia donde miras) y muestra hasta range_meters:
##   flecha blanca → jugador (o su coche), orientada según su frente
##   rombo amarillo → objetivo de misión (EventBus.mission_target_changed); si queda
##                    fuera del radio se pega al borde
##   puntos azules → patrullas en servicio
##   puntos grises → otros vehículos (más oscuros si están destruidos)
##   "N"           → norte (-Z), sobre el anillo
##
## Los vehículos se leen del grupo VehicleHealth.GROUP. Lo crea hud.gd; usa
## MOUSE_FILTER_IGNORE, así que el joystick funciona también debajo.

const PLAYER_GROUP: StringName = &"player"
## Redibujados por segundo y segundos entre lecturas del grupo de vehículos.
const REDRAW_INTERVAL: float = 1.0 / 30.0
const REFRESH_INTERVAL: float = 1.0
const RADIUS: float = 66.0
const EDGE_MARGIN: float = 8.0
const RING_WIDTH: float = 1.5
const NORTH_FONT_SIZE: int = 12
const VEHICLE_DOT_RADIUS: float = 2.5
const POLICE_DOT_RADIUS: float = 4.0

const BACK_COLOR: Color = Color(0.04, 0.05, 0.06, 0.45)
const RING_COLOR: Color = Color(1.0, 1.0, 1.0, 0.55)
const NORTH_COLOR: Color = Color(1.0, 1.0, 1.0, 0.9)
const PLAYER_COLOR: Color = Color(1.0, 1.0, 1.0)
const MISSION_COLOR: Color = Color(0.93, 0.79, 0.45)
const POLICE_COLOR: Color = Color(0.36, 0.58, 0.92)
const VEHICLE_COLOR: Color = Color(0.78, 0.8, 0.82, 0.85)
const WRECK_COLOR: Color = Color(0.32, 0.32, 0.32)
const ROAD_COLOR: Color = Color(0.78, 0.8, 0.82, 0.42)
const ROAD_WIDTH: float = 7.0
## Puentes y pasos peatonales: más finos que una calle.
const FOOTPATH_SCALE: float = 0.45
const OUTLINE_COLOR: Color = Color(0.0, 0.0, 0.0, 0.7)

## Radio del mundo (m) que abarca el radar.
var range_meters: float = 60.0

var _player: Player
var _road_graph: WaypointGraph
var _player_vehicle: SedanBase
var _mission_target: Node3D
var _vehicles: Array[Node3D] = []
var _redraw_timer: float = 0.0
var _refresh_timer: float = 0.0
var _center: Vector3 = Vector3.ZERO
## Ejes de la pantalla sobre el plano XZ del mundo.
var _screen_up: Vector2 = Vector2(0.0, -1.0)
var _screen_right: Vector2 = Vector2(1.0, 0.0)


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	custom_minimum_size = Vector2.ONE * RADIUS * 2.0
	EventBus.player_entered_vehicle.connect(_on_player_entered_vehicle)
	EventBus.player_exited_vehicle.connect(_on_player_exited_vehicle)
	EventBus.mission_target_changed.connect(_on_mission_target_changed)


func _process(delta: float) -> void:
	_refresh_timer -= delta
	if _refresh_timer <= 0.0:
		_refresh_timer = REFRESH_INTERVAL
		_refresh_nodes()
	_redraw_timer -= delta
	if _redraw_timer <= 0.0:
		_redraw_timer = REDRAW_INTERVAL
		_update_view()
		queue_redraw()


## Punto del mundo → punto del control, con el jugador en el centro.
func world_to_map(point: Vector3) -> Vector2:
	var offset: Vector2 = Vector2(point.x - _center.x, point.z - _center.z) * (RADIUS / range_meters)
	return Vector2.ONE * RADIUS + Vector2(offset.dot(_screen_right), -offset.dot(_screen_up))


func _refresh_nodes() -> void:
	_player = get_tree().get_first_node_in_group(PLAYER_GROUP) as Player
	_road_graph = get_tree().get_first_node_in_group(WaypointGraph.ROAD_GROUP) as WaypointGraph
	_vehicles.clear()
	for node: Node in get_tree().get_nodes_in_group(VehicleHealth.GROUP):
		var vehicle: Node3D = node as Node3D
		if vehicle != null:
			_vehicles.append(vehicle)


func _update_view() -> void:
	if is_instance_valid(_player_vehicle):
		_center = _player_vehicle.global_position
	elif is_instance_valid(_player):
		_center = _player.global_position
	var camera: Camera3D = get_viewport().get_camera_3d()
	if camera == null:
		return
	var forward: Vector2 = Vector2(-camera.global_basis.z.x, -camera.global_basis.z.z)
	if forward.length_squared() > 0.0001:
		_screen_up = forward.normalized()
		_screen_right = Vector2(-_screen_up.y, _screen_up.x)


func _draw() -> void:
	var middle: Vector2 = Vector2.ONE * RADIUS
	var batch: ShapeBatch = ShapeBatch.new()
	batch.add_disc(middle, RADIUS, BACK_COLOR)
	if is_instance_valid(_road_graph):
		_add_roads(batch, middle)
	batch.add_ring(middle, RADIUS, RING_WIDTH, RING_COLOR)
	for vehicle: Node3D in _vehicles:
		if is_instance_valid(vehicle) and vehicle != _player_vehicle and vehicle.is_visible_in_tree():
			_add_vehicle(batch, vehicle)
	if is_instance_valid(_mission_target):
		_add_mission_target(batch)
	_add_player(batch, middle)
	batch.flush(self)
	var north: Vector2 = Vector2(-_screen_right.y, _screen_up.y) * (RADIUS - EDGE_MARGIN)
	HudStyle.draw_centered_text(self, middle + north, "N", NORTH_FONT_SIZE, NORTH_COLOR)


## Calles cercanas, recortadas al círculo del radar.
func _add_roads(batch: ShapeBatch, middle: Vector2) -> void:
	# Solo las del índice cercano: la red de toda la ciudad tiene decenas de miles de tramos.
	for pair: int in _road_graph.get_links_near(_center, range_meters * 1.5):
		_add_road(batch, middle, _road_graph.points[_road_graph.links[pair * 2]], _road_graph.points[_road_graph.links[pair * 2 + 1]], ROAD_WIDTH)
	for pair: int in floori(_road_graph.footpaths.size() / 2.0):
		_add_road(batch, middle, _road_graph.footpaths[pair * 2], _road_graph.footpaths[pair * 2 + 1], ROAD_WIDTH * FOOTPATH_SCALE)


func _add_road(batch: ShapeBatch, middle: Vector2, start_point: Vector3, end_point: Vector3, width: float) -> void:
	var limit: float = RADIUS - ROAD_WIDTH * 0.5
	var from: Vector2 = world_to_map(start_point) - middle
	var to: Vector2 = world_to_map(end_point) - middle
	var along: Vector2 = to - from
	var length: float = along.length()
	if length < 0.01:
		return
	along /= length
	var nearest: float = -from.dot(along)
	var offset: float = (from + along * nearest).length()
	if offset >= limit:
		return
	var half_chord: float = sqrt(limit * limit - offset * offset)
	var start: float = maxf(nearest - half_chord, 0.0)
	var end: float = minf(nearest + half_chord, length)
	if end > start:
		batch.add_line(middle + from + along * start, middle + from + along * end, width, ROAD_COLOR)


func _add_vehicle(batch: ShapeBatch, vehicle: Node3D) -> void:
	var offset: Vector3 = vehicle.global_position - _center
	if Vector2(offset.x, offset.z).length() > range_meters:
		return
	var point: Vector2 = _clamp_to_edge(world_to_map(vehicle.global_position))
	var police_car: PoliceCar = vehicle as PoliceCar
	if police_car != null and not police_car.is_abandoned():
		batch.add_disc(point, POLICE_DOT_RADIUS + 1.0, OUTLINE_COLOR)
		batch.add_disc(point, POLICE_DOT_RADIUS, POLICE_COLOR)
		return
	var vehicle_health: VehicleHealth = VehicleHealth.of(vehicle)
	var is_wrecked: bool = vehicle_health != null and vehicle_health.is_wrecked()
	batch.add_disc(point, VEHICLE_DOT_RADIUS, WRECK_COLOR if is_wrecked else VEHICLE_COLOR)


func _add_mission_target(batch: ShapeBatch) -> void:
	var point: Vector2 = _clamp_to_edge(world_to_map(_mission_target.global_position))
	_add_diamond(batch, point, 7.0, OUTLINE_COLOR)
	_add_diamond(batch, point, 5.5, MISSION_COLOR)


func _add_diamond(batch: ShapeBatch, point: Vector2, extent: float, color: Color) -> void:
	batch.add_polygon(PackedVector2Array([
		point + Vector2.UP * extent, point + Vector2.RIGHT * extent,
		point + Vector2.DOWN * extent, point + Vector2.LEFT * extent,
	]), color)


func _add_player(batch: ShapeBatch, middle: Vector2) -> void:
	var yaw: float = 0.0
	if is_instance_valid(_player_vehicle):
		yaw = _player_vehicle.get_heading_yaw()
	elif is_instance_valid(_player):
		yaw = _player.get_facing_yaw()
	var facing: Vector2 = Vector2(-sin(yaw), -cos(yaw))
	var front: Vector2 = Vector2(facing.dot(_screen_right), -facing.dot(_screen_up))
	var side: Vector2 = Vector2(-front.y, front.x)
	var arrow: PackedVector2Array = PackedVector2Array([
		middle + front * 8.5, middle - front * 6.0 + side * 5.5, middle - front * 3.0, middle - front * 6.0 - side * 5.5,
	])
	batch.add_outline(arrow, 2.5, OUTLINE_COLOR)
	batch.add_polygon(arrow, PLAYER_COLOR)


func _clamp_to_edge(point: Vector2) -> Vector2:
	var middle: Vector2 = Vector2.ONE * RADIUS
	return middle + (point - middle).limit_length(RADIUS - EDGE_MARGIN)


func _on_player_entered_vehicle(vehicle: Node3D) -> void:
	_player_vehicle = vehicle as SedanBase


func _on_player_exited_vehicle(_vehicle: Node3D) -> void:
	_player_vehicle = null


func _on_mission_target_changed(target: Node3D) -> void:
	_mission_target = target
