class_name CrowdSenses
extends Node
## Vista y oído de la gente de la calle (lo crea PopulationManager, uno por nivel).
##
## Los peatones y conductores no escuchan el EventBus: este nodo recibe cada suceso una sola vez y
## decide quién se entera. Quien lo tiene delante y sin paredes en medio lo ve; detrás de un muro
## solo lo oye, y de más cerca. Después avisa con CivilianPedestrian.perceive() o
## TrafficCar.hear_danger(), y cada cual reacciona a su manera.
##
## Además repasa a la gente por turnos (TURN_TIME por vuelta): coches que se les echan encima, gente
## con la que se cruzan, cuerpos en el suelo, charlas y empujones del jugador. Y a los conductores:
## personas en la calzada delante del coche.
##
## Todo va repartido: como mucho RAYS_PER_STEP rayos por paso de física.

enum Stimulus { GUNSHOT, EXPLOSION, CRASH, VIOLENCE, PANIC, HORN, SIREN, BODY, GUN_SEEN, AIMED_AT, SHOVE }

const PLAYER_GROUP: StringName = &"player"
## Alcance (m) a la vista y de oídas, en el orden de Stimulus. Tras una pared se oye a la mitad.
const SIGHT: PackedFloat32Array = [45.0, 75.0, 30.0, 24.0, 18.0, 14.0, 30.0, 11.0, 13.0, 13.0, 2.0]
const HEARING: PackedFloat32Array = [45.0, 75.0, 26.0, 9.0, 12.0, 16.0, 30.0, 0.0, 0.0, 0.0, 2.0]
const RAYS_PER_STEP: int = 8
const EYE_HEIGHT: float = 1.55
const TARGET_HEIGHT: float = 1.1
## Coseno del campo de visión (unos 200° en total) y distancia a la que se nota igual por la espalda.
const VIEW_DOT: float = -0.17
const NOTICE_DISTANCE: float = 2.5
## Dos avisos iguales y seguidos en el mismo sitio (una ráfaga) cuentan una vez.
const REPEAT_TIME: float = 0.5
const REPEAT_DISTANCE: float = 4.0
const MAX_PENDING: int = 400

const TURN_TIME: float = 0.2
const AIM_INTERVAL: float = 0.15
const AIM_HALF_WIDTH: float = 0.7
const VEHICLE_INTERVAL: float = 0.25
const VEHICLE_RANGE: float = 90.0
const MOVING_SPEED: float = 1.5
## Un coche así de rápido (m/s) que llegará en menos de DODGE_TIME obliga a apartarse.
const DODGE_SPEED: float = 4.0
const DODGE_TIME: float = 1.15
const DODGE_WIDTH: float = 1.5
## Para cruzar: hueco (s) que debe quedar antes de que llegue un coche, y paso al cruzar.
const CROSS_GAP: float = 3.5
const CROSS_SPEED: float = 1.7
const CROSS_RANGE: float = 45.0
const PASS_DISTANCE: float = 2.2
const PASS_WIDTH: float = 0.65
const PASS_STRENGTH: float = 0.55
const GLANCE_DISTANCE: float = 3.5
const SHOVE_DISTANCE: float = 0.85
const SHOVE_SPEED: float = 3.0
const CHAT_DISTANCE: float = 2.0
const CHAT_CHANCE: float = 0.08
const CHAT_TIME_MIN: float = 7.0
const CHAT_TIME_MAX: float = 16.0
## Conductores: cuánto miran por delante (m) y margen a los lados del coche.
const DRIVER_RANGE: float = 18.0
const DRIVER_MARGIN: float = 0.75
## A esta distancia (m), apuntarle a un conductor parado lo asusta como un disparo.
const DRIVER_AIM_RANGE: float = 9.0
const DRIVER_ACTIVE_RANGE: float = 80.0
## Radio (m) en el que los conductores se asustan, en el orden de Stimulus (0 = no les afecta).
const DRIVER_FEAR: PackedFloat32Array = [18.0, 30.0, 14.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]

var _pedestrians: Array[CivilianPedestrian] = []
var _traffic: Array[TrafficCar] = []
var _officers: Array[PoliceOfficer] = []
var _player: Node3D
var _player_body: CharacterBody3D
var _road_graph: WaypointGraph
var _sidewalk_graph: WaypointGraph
var _player_vehicle: Node3D
var _is_aiming: bool = false
var _has_gun: bool = false
var _aim_timer: float = 0.0
var _vehicle_timer: float = 0.0
var _next_pedestrian: int = 0
var _next_car: int = 0
## Avisos por comprobar: peatón, Stimulus y lugar.
var _pending_who: Array[CivilianPedestrian] = []
var _pending_kind: PackedInt32Array = PackedInt32Array()
var _pending_where: PackedVector3Array = PackedVector3Array()
var _pending_next: int = 0
var _last_time: PackedFloat32Array = PackedFloat32Array()
var _last_where: PackedVector3Array = PackedVector3Array()
var _clock: float = 0.0
## Vehículos que se mueven cerca: posición (x, z), velocidad (x, z) y quién es.
var _vehicle_nodes: Array[Node3D] = []
var _vehicle_at: PackedVector2Array = PackedVector2Array()
var _vehicle_speed: PackedVector2Array = PackedVector2Array()
## Tramos de banqueta ya consultados: ¿cruza una calle?
var _crossings: Dictionary[Vector2i, bool] = {}
var _ray: PhysicsRayQueryParameters3D = PhysicsRayQueryParameters3D.new()
var _rng: RandomNumberGenerator = RandomNumberGenerator.new()


func _ready() -> void:
	_rng.randomize()
	_ray.collision_mask = PhysicsLayers.WORLD
	_last_time.resize(Stimulus.size())
	_last_time.fill(-10.0)
	_last_where.resize(Stimulus.size())
	EventBus.weapon_fired.connect(_on_weapon_fired)
	EventBus.vehicle_exploded.connect(_on_vehicle_exploded)
	EventBus.vehicle_crashed.connect(_on_vehicle_crashed)
	EventBus.vehicle_honked.connect(_on_vehicle_honked)
	EventBus.siren_pulse.connect(_on_siren_pulse)
	EventBus.crime_committed.connect(_on_crime_committed)
	EventBus.pedestrian_panicked.connect(_on_pedestrian_panicked)
	EventBus.action_aim_changed.connect(_on_action_aim_changed)
	EventBus.weapon_changed.connect(_on_weapon_changed)
	EventBus.player_entered_vehicle.connect(_on_player_entered_vehicle)
	EventBus.player_exited_vehicle.connect(_on_player_exited_vehicle)


## Lo llama PopulationManager al terminar sus pools. Las redes pueden ser null.
func setup(player: Node3D, pedestrians: Array[CivilianPedestrian], traffic: Array[TrafficCar], officers: Array[PoliceOfficer], road_graph: WaypointGraph, sidewalk_graph: WaypointGraph) -> void:
	_player = player
	_player_body = player as CharacterBody3D
	_pedestrians = pedestrians
	_traffic = traffic
	_officers = officers
	_road_graph = road_graph
	_sidewalk_graph = sidewalk_graph
	if _player_body != null:
		_ray.exclude = [_player_body.get_rid()]
	for pedestrian: CivilianPedestrian in _pedestrians:
		pedestrian.senses = self


func _physics_process(delta: float) -> void:
	if _pedestrians.is_empty():
		return
	_clock += delta
	_resolve_pending()
	_vehicle_timer -= delta
	if _vehicle_timer <= 0.0:
		_vehicle_timer = VEHICLE_INTERVAL
		_collect_vehicles()
	_aim_timer -= delta
	if _aim_timer <= 0.0:
		_aim_timer = AIM_INTERVAL
		if _is_aiming and _has_gun and _is_player_on_foot():
			_check_aim()
	var share: float = minf(delta / TURN_TIME, 1.0)
	for step: int in ceili(_pedestrians.size() * share):
		_next_pedestrian = (_next_pedestrian + 1) % _pedestrians.size()
		_observe(_pedestrians[_next_pedestrian], _next_pedestrian)
	for step: int in ceili(_traffic.size() * share):
		_next_car = (_next_car + 1) % _traffic.size()
		_watch_road(_traffic[_next_car])


# --- Sucesos -----------------------------------------------------------------------

## Reparte un suceso entre quienes podrían notarlo; la vista se comprueba después, por turnos.
func post(kind: Stimulus, where: Vector3) -> void:
	if _clock - _last_time[kind] < REPEAT_TIME and _last_where[kind].distance_to(where) < REPEAT_DISTANCE:
		return
	_last_time[kind] = _clock
	_last_where[kind] = where
	var reach: float = maxf(SIGHT[kind], HEARING[kind])
	for pedestrian: CivilianPedestrian in _pedestrians:
		if pedestrian.can_react() and pedestrian.global_position.distance_squared_to(where) < reach * reach:
			_queue(pedestrian, kind, where)
	if DRIVER_FEAR[kind] <= 0.0:
		return
	for car: TrafficCar in _traffic:
		if car.global_position.distance_squared_to(where) < DRIVER_FEAR[kind] * DRIVER_FEAR[kind]:
			car.hear_danger(where, kind != Stimulus.CRASH)


func _queue(pedestrian: CivilianPedestrian, kind: Stimulus, where: Vector3) -> void:
	if _pending_who.size() - _pending_next >= MAX_PENDING:
		return
	_pending_who.append(pedestrian)
	_pending_kind.append(kind)
	_pending_where.append(where)


func _resolve_pending() -> void:
	var rays: int = RAYS_PER_STEP
	while rays > 0 and _pending_next < _pending_who.size():
		var pedestrian: CivilianPedestrian = _pending_who[_pending_next]
		var kind: Stimulus = _pending_kind[_pending_next] as Stimulus
		var where: Vector3 = _pending_where[_pending_next]
		_pending_next += 1
		if not pedestrian.can_react():
			continue
		var distance: float = pedestrian.global_position.distance_to(where)
		var is_open: bool = true
		if distance > NOTICE_DISTANCE:
			rays -= 1
			is_open = has_line(pedestrian.global_position + Vector3.UP * EYE_HEIGHT, where + Vector3.UP * TARGET_HEIGHT)
		var is_seen: bool = is_open and distance <= SIGHT[kind] and _is_in_front(pedestrian, where, distance)
		var is_heard: bool = distance <= HEARING[kind] * (1.0 if is_open else 0.5)
		if is_seen or is_heard:
			pedestrian.perceive(kind, where, is_seen)
	if _pending_next > 0 and _pending_next >= _pending_who.size():
		_pending_who.clear()
		_pending_kind.clear()
		_pending_where.clear()
		_pending_next = 0


## true si ninguna pared corta la línea. El jugador no tapa.
func has_line(from: Vector3, to: Vector3) -> bool:
	_ray.from = from
	_ray.to = to
	var hit: Dictionary = _player.get_world_3d().direct_space_state.intersect_ray(_ray)
	return hit.is_empty() or (hit["position"] as Vector3).distance_squared_to(to) < 1.0


func _is_in_front(pedestrian: CivilianPedestrian, where: Vector3, distance: float) -> bool:
	if distance <= NOTICE_DISTANCE:
		return true
	return pedestrian.get_facing().dot((where - pedestrian.global_position) / distance) > VIEW_DOT


# --- Repaso de los peatones ----------------------------------------------------------

func _observe(pedestrian: CivilianPedestrian, index: int) -> void:
	if not pedestrian.can_react():
		return
	var here: Vector3 = pedestrian.global_position
	if _check_charging_vehicle(pedestrian, here):
		return
	_check_neighbors(pedestrian, here, index)
	if not pedestrian.is_calm():
		return
	if _is_player_on_foot():
		var to_player: Vector3 = _player.global_position - here
		var distance: float = to_player.length()
		if distance < SHOVE_DISTANCE and _player_body != null and _player_body.velocity.dot(-to_player) > SHOVE_SPEED * distance:
			pedestrian.perceive(Stimulus.SHOVE, _player.global_position, true)
		elif distance < GLANCE_DISTANCE and _is_in_front(pedestrian, _player.global_position, distance):
			pedestrian.glance_at(_player.global_position + Vector3.UP * EYE_HEIGHT)
	_check_bodies(pedestrian, here)


## Un coche rápido que le va a pasar por encima: se aparta hacia el lado más cercano.
func _check_charging_vehicle(pedestrian: CivilianPedestrian, here: Vector3) -> bool:
	var at: Vector2 = Vector2(here.x, here.z)
	for index: int in _vehicle_nodes.size():
		var speed: float = _vehicle_speed[index].length()
		if speed < DODGE_SPEED:
			continue
		var direction: Vector2 = _vehicle_speed[index] / speed
		# La lista se renueva cada VEHICLE_INTERVAL: adelanta la posición lo que haya pasado.
		var offset: Vector2 = at - (_vehicle_at[index] + _vehicle_speed[index] * (VEHICLE_INTERVAL - _vehicle_timer))
		var ahead: float = offset.dot(direction)
		var side: float = direction.cross(offset)
		if ahead < 0.5 or ahead > speed * DODGE_TIME + 2.2 or absf(side) > DODGE_WIDTH:
			continue
		var vehicle: Node3D = _vehicle_nodes[index]
		var car: TrafficCar = vehicle as TrafficCar
		if car != null and car.is_under_control():
			continue  # El conductor ya los vio y frena.
		if not is_instance_valid(vehicle) or absf(vehicle.global_position.y - here.y) > 2.5:
			continue
		var away: Vector2 = Vector2(-direction.y, direction.x) * (1.0 if side >= 0.0 else -1.0)
		pedestrian.dodge(Vector3(away.x, 0.0, away.y), vehicle.global_position, speed)
		return true
	return false


## Para cruzarse con alguien sin chocar se abre hacia su derecha. De paso, alguna charla.
func _check_neighbors(pedestrian: CivilianPedestrian, here: Vector3, index: int) -> void:
	var facing: Vector3 = pedestrian.get_facing()
	var right: Vector3 = facing.cross(Vector3.UP)
	var push: float = 0.0
	for other_index: int in _pedestrians.size():
		if other_index == index:
			continue
		var other: CivilianPedestrian = _pedestrians[other_index]
		var offset: Vector3 = other.global_position - here
		if absf(offset.x) > PASS_DISTANCE or absf(offset.z) > PASS_DISTANCE or not other.is_active():
			continue
		push = maxf(push, _get_pass_push(offset, facing, right))
		if other_index > index and pedestrian.wants_chat() and other.wants_chat() and offset.length() < CHAT_DISTANCE and _rng.randf() < CHAT_CHANCE:
			var seconds: float = _rng.randf_range(CHAT_TIME_MIN, CHAT_TIME_MAX)
			pedestrian.start_chat(other, seconds)
			other.start_chat(pedestrian, seconds)
			return
	if _is_player_on_foot():
		push = maxf(push, _get_pass_push(_player.global_position - here, facing, right))
	pedestrian.set_side_step(right * push)


func _get_pass_push(offset: Vector3, facing: Vector3, right: Vector3) -> float:
	var ahead: float = offset.dot(facing)
	if ahead <= 0.1 or ahead > PASS_DISTANCE or absf(offset.dot(right)) > PASS_WIDTH:
		return 0.0
	return PASS_STRENGTH * (1.3 - ahead / PASS_DISTANCE)


func _check_bodies(pedestrian: CivilianPedestrian, here: Vector3) -> void:
	for other: CivilianPedestrian in _pedestrians:
		if other.is_dead():
			_notice_body(pedestrian, here, other)
	for officer: PoliceOfficer in _officers:
		if officer.is_dead():
			_notice_body(pedestrian, here, officer)


func _notice_body(pedestrian: CivilianPedestrian, here: Vector3, body: Node3D) -> void:
	if here.distance_squared_to(body.global_position) < SIGHT[Stimulus.BODY] * SIGHT[Stimulus.BODY] and pedestrian.discover(body):
		_queue(pedestrian, Stimulus.BODY, body.global_position)


## El jugador apunta con un arma: el que está en la mira y los que lo ven.
func _check_aim() -> void:
	var camera: Camera3D = get_viewport().get_camera_3d()
	if camera == null:
		return
	var forward: Vector3 = -camera.global_basis.z
	forward.y = 0.0
	forward = forward.normalized()
	var from: Vector3 = _player.global_position
	for pedestrian: CivilianPedestrian in _pedestrians:
		var offset: Vector3 = pedestrian.global_position - from
		if offset.length_squared() > SIGHT[Stimulus.AIMED_AT] * SIGHT[Stimulus.AIMED_AT] or not pedestrian.can_react():
			continue
		var ahead: float = offset.dot(forward)
		var is_target: bool = ahead > 0.0 and absf(offset.dot(forward.cross(Vector3.UP))) < AIM_HALF_WIDTH
		if is_target and pedestrian.is_surrendering():
			pedestrian.perceive(Stimulus.AIMED_AT, from, true)  # Sigue en la mira: no baja las manos.
		elif is_target or pedestrian.is_calm():
			_queue(pedestrian, Stimulus.AIMED_AT if is_target else Stimulus.GUN_SEEN, from)
	for car: TrafficCar in _traffic:
		var offset: Vector3 = car.global_position - from
		if car.is_driving() and car.get_speed() < MOVING_SPEED and offset.length() < DRIVER_AIM_RANGE \
				and offset.dot(forward) > 0.0 and absf(offset.dot(forward.cross(Vector3.UP))) < AIM_HALF_WIDTH * 2.0:
			car.hear_danger(from, true)


# --- Calles y coches -----------------------------------------------------------------

func _collect_vehicles() -> void:
	_vehicle_nodes.clear()
	_vehicle_at.clear()
	_vehicle_speed.clear()
	var focus: Vector3 = _player_vehicle.global_position if is_instance_valid(_player_vehicle) else _player.global_position
	for node: Node in get_tree().get_nodes_in_group(VehicleHealth.GROUP):
		var vehicle: Node3D = node as Node3D
		if vehicle == null or not vehicle.visible or vehicle.global_position.distance_squared_to(focus) > VEHICLE_RANGE * VEHICLE_RANGE:
			continue
		var velocity: Vector3 = _get_velocity(vehicle)
		if velocity.length_squared() < MOVING_SPEED * MOVING_SPEED:
			continue
		_vehicle_nodes.append(vehicle)
		_vehicle_at.append(Vector2(vehicle.global_position.x, vehicle.global_position.z))
		_vehicle_speed.append(Vector2(velocity.x, velocity.z))


static func _get_velocity(vehicle: Node3D) -> Vector3:
	var car: TrafficCar = vehicle as TrafficCar
	if car != null:
		return car.get_velocity()
	var body: RigidBody3D = vehicle as RigidBody3D
	if body != null:
		return body.linear_velocity
	var character: CharacterBody3D = vehicle as CharacterBody3D
	return character.velocity if character != null else Vector3.ZERO


## true si el tramo de banqueta entre dos puntos de la red atraviesa una calle.
func is_crossing(from_index: int, to_index: int) -> bool:
	if _road_graph == null or _sidewalk_graph == null or from_index < 0 or to_index < 0:
		return false
	var key: Vector2i = Vector2i(mini(from_index, to_index), maxi(from_index, to_index))
	if not _crossings.has(key):
		_crossings[key] = _road_graph.is_crossed_by(_sidewalk_graph.points[from_index], _sidewalk_graph.points[to_index])
	return _crossings[key]


## Coche que llegaría al paso antes de que dé tiempo a cruzar de `from` a `to` (null = vía libre).
func find_oncoming(from: Vector3, to: Vector3) -> Node3D:
	var start: Vector2 = Vector2(from.x, from.z)
	var path: Vector2 = Vector2(to.x, to.z) - start
	var length: float = path.length()
	if length < 0.1:
		return null
	path /= length
	var needed: float = maxf(length / CROSS_SPEED, CROSS_GAP)
	for index: int in _vehicle_nodes.size():
		if not is_instance_valid(_vehicle_nodes[index]) or _vehicle_at[index].distance_squared_to(start) > CROSS_RANGE * CROSS_RANGE:
			continue
		var velocity: Vector2 = _vehicle_speed[index]
		var across: float = path.cross(velocity)
		if absf(across) < 0.3 * velocity.length():
			continue  # Va en paralelo al paso.
		var offset: Vector2 = _vehicle_at[index] - start
		var time: float = -path.cross(offset) / across
		var along: float = (offset + velocity * time).dot(path)
		if time > -0.4 and time < needed and along > -1.5 and along < length + 1.5:
			return _vehicle_nodes[index]
	return null


## Le dice al conductor a cuántos metros tiene a alguien en la calzada (-1 = a nadie).
func _watch_road(car: TrafficCar) -> void:
	if not car.is_driving() or car.global_position.distance_squared_to(_player.global_position) > DRIVER_ACTIVE_RANGE * DRIVER_ACTIVE_RANGE:
		car.set_person_ahead(-1.0, null)
		return
	var origin: Vector3 = car.global_position
	var heading: Vector3 = car.get_heading()
	var side: Vector3 = heading.cross(Vector3.UP)
	var width: float = car.get_half_width() + DRIVER_MARGIN
	var nearest: float = INF
	var person: Node3D = null
	for pedestrian: CivilianPedestrian in _pedestrians:
		if not pedestrian.is_on_road():
			continue
		var distance: float = _get_distance_on_path(pedestrian.global_position - origin, pedestrian.get_planned_velocity(), heading, side, width)
		if distance < nearest:
			nearest = distance
			person = pedestrian
	if _is_player_on_foot() and _player_body != null:
		var distance: float = _get_distance_on_path(_player.global_position - origin, _player_body.velocity, heading, side, width)
		if distance < nearest:
			nearest = distance
			person = _player
	car.set_person_ahead(nearest - car.get_half_length() if person != null else -1.0, person)


## Metros hasta alguien que está, o estará en un segundo, en el ancho del coche. INF si no estorba.
func _get_distance_on_path(offset: Vector3, velocity: Vector3, heading: Vector3, side: Vector3, width: float) -> float:
	var ahead: float = offset.dot(heading)
	if ahead < 0.0 or ahead > DRIVER_RANGE or absf(offset.y) > 3.0:
		return INF
	var now: float = offset.dot(side)
	var later: float = now + velocity.dot(side)
	if minf(now, later) > width or maxf(now, later) < -width:
		return INF
	return ahead


func _is_player_on_foot() -> bool:
	return _player != null and not is_instance_valid(_player_vehicle)


# --- EventBus ------------------------------------------------------------------------

func _on_weapon_fired(_shooter: Node3D, _weapon_id: StringName, origin: Vector3, _direction: Vector3) -> void:
	post(Stimulus.GUNSHOT, origin - Vector3.UP * TARGET_HEIGHT)


func _on_vehicle_exploded(_vehicle: Node3D, where: Vector3) -> void:
	post(Stimulus.EXPLOSION, where)


func _on_vehicle_crashed(_vehicle: Node3D, where: Vector3, _impact_speed: float) -> void:
	post(Stimulus.CRASH, where)


func _on_vehicle_honked(_vehicle: Node3D, where: Vector3) -> void:
	post(Stimulus.HORN, where)


func _on_siren_pulse(where: Vector3, _direction: Vector3) -> void:
	post(Stimulus.SIREN, where)


func _on_crime_committed(_severity: int, location: Vector3) -> void:
	post(Stimulus.VIOLENCE, location)


func _on_pedestrian_panicked(origin: Vector3) -> void:
	post(Stimulus.PANIC, origin)


func _on_action_aim_changed(is_aiming: bool) -> void:
	_is_aiming = is_aiming


func _on_weapon_changed(weapon_slot: int, _weapon_name: String, _clip_ammo: int, _reserve_ammo: int) -> void:
	_has_gun = weapon_slot != WeaponSystem.WeaponId.UNARMED


func _on_player_entered_vehicle(vehicle: Node3D) -> void:
	_player_vehicle = vehicle


func _on_player_exited_vehicle(_vehicle: Node3D) -> void:
	_player_vehicle = null
