class_name PoliceCar
extends CharacterBody3D
## Patrulla policial con IA ligera (Sprint 5). CharacterBody3D en lugar de
## VehicleBody3D: movimiento cinemático predecible y barato en móvil (sin ruedas
## físicas). VehicleArt mueve lo que hay en ArtRoot: las ruedas giran y la carrocería
## cabecea y se inclina con una suspensión simulada (muelle amortiguado).
##
## Estados (los cambia PopulationManager, que tiene el pool de patrullas):
##   IDLE    → estacionada: no se mueve ni procesa sensores.
##   PATROL  → recorre tranquila los puntos de patrulla (patrol_speed).
##   PURSUIT → torreta roja/azul parpadeando; acelera hacia el jugador (a pie o
##             en su coche) con un poco de anticipación. Esquiva obstáculos con
##             RayLeft / RayRight (±25°): si uno toca algo, gira hacia el otro lado;
##             si los dos (obstáculo de frente), elige un lado y lo mantiene.
##             Si se atasca, retrocede un momento; si el jugador queda detrás y
##             cerca, maniobra marcha atrás. Se detiene a stop_distance del jugador.
##   BLOCKING → (Sprint 6) en PURSUIT, a menos de deploy_distance del jugador y con
##             algún oficial vivo: frena en seco girando block_angle grados
##             (se cruza estilo bloqueo policial) y la torreta parpadea más rápido.
##   DEPLOYED → parada: sus oficiales vivos bajan a ambos lados (±officer_side_offset
##             en X local) y emite EventBus.police_officers_deployed. Si el jugador
##             huye en coche a más de recall_distance de los oficiales (o a pie a
##             más de foot_recall_distance), los vivos vuelven a IN_VEHICLE y
##             reanuda la persecución con un acelerón.
##   ABANDONED → cayeron todos sus oficiales: motor, sirena y faro apagados, parada
##             donde quedó. Su DoorZone permite al jugador llevársela (hijack()).
##             También si la destruyen: sus oficiales salen a combatir a pie, no se
##             puede robar y, si fue el jugador, gana una estrella al momento.
##   STOLEN  → oculta y fuera de la física: en su lugar está el SedanBase con colores
##             de policía que le asignó PopulationManager (set_drivable_vehicle()).
##             De ABANDONED y STOLEN la saca PopulationManager, lejos del jugador y
##             con tripulación nueva.
##
## Oficiales: PopulationManager le asigna 2 PoliceOfficer del pool con
## assign_officers() (conductor = lado -X, copiloto = +X). recall_officers(true)
## los devuelve vivos y con salud completa (fin de la búsqueda o arresto).
## Escucha EventBus.police_officer_down para saber cuándo cae uno de los suyos.
##
## Visión: en PURSUIT, cada SIGHT_CHECK_INTERVAL s lanza una consulta de rayo (sin
## nodos) hacia el jugador contra la geometría (capa WORLD). Si lo ve dentro de
## sight_range emite EventBus.police_sighting(distancia, velocidad_del_jugador):
## GameManager mantiene así la búsqueda (sin avistamientos corre la evasión). El
## arresto solo lo hacen los oficiales a pie.
##
## Agresividad: con 2 estrellas (set_aggressive()) corre más, despliega antes y sus
## oficiales disparan más a menudo.
##
## Capas: collision_layer = VEHICLES; collision_mask = WORLD | VEHICLES (no choca
## con peatones; los rayos sí los ven para esquivarlos).
##
## Nodos requeridos (definidos en res://entities/vehicles/police_car.tscn):
##   PoliceCar (CharacterBody3D)
##   ├── CollisionShape3D (BoxShape3D, base en y = 0)
##   ├── ArtRoot (Node3D) ← arte sustituible, ver res://docs/ART_PIPELINE.md
##   ├── HeadlightSpot (VehicleHeadlight), TaillightOmni (VehicleTaillight)
##   ├── VehicleHealth (VehicleHealth) ← salud, humo y explosión
##   ├── SirenMount (SirenLights) → LightRed, LightBlue (MeshInstance3D)
##   ├── RayLeft (RayCast3D, +25°)
##   ├── RayRight (RayCast3D, -25°)
##   └── DoorZone (Area3D) → CollisionShape3D   ← creado en _ready(), no crear a mano

enum State { IDLE, PATROL, PURSUIT, BLOCKING, DEPLOYED, ABANDONED, STOLEN }

const PLAYER_GROUP: StringName = &"player"
## Puerta del conductor (local) y radio en el que el jugador puede subir.
const DOOR_ZONE_POSITION: Vector3 = Vector3(-1.1, 0.8, -0.3)
const DOOR_ZONE_RADIUS: float = 2.2
## Altura (m, sobre la raíz) a la que aparece el sedán robado: la de su reposo.
const STOLEN_SEDAN_SPAWN_HEIGHT: float = 0.0

const SIGHT_CHECK_INTERVAL: float = 0.2
const EYE_HEIGHT: float = 1.4
const TARGET_HEIGHT: float = 1.0
## Error de rumbo (rad) con el que el volante llega al tope.
const STEER_FULL_ANGLE: float = 0.6
## Por debajo de esta velocidad (m/s) el giro se reduce (no gira en el sitio).
const FULL_TURN_SPEED: float = 4.0
const STUCK_MIN_TARGET_SPEED: float = 1.5
const STUCK_MAX_REAL_SPEED: float = 0.6
## Peso mínimo en los DOS rayos para considerar un obstáculo de frente.
const HEAD_ON_WEIGHT: float = 0.3
const AVOID_COMMIT_TIME: float = 1.0
## Segundos tras esquivar en los que se repite el mismo lado.
const AVOID_MEMORY_TIME: float = 2.0
const AVOID_SIDE_TIE: float = 0.15
const AVOID_SPEED: float = 8.0
## Metros que se reservan delante al calcular la velocidad de frenado.
const AVOID_BRAKE_MARGIN: float = 1.5
## Por debajo de esta velocidad (m/s), con el frente cerrado, retrocede en vez de empujar.
const FRONT_BLOCKED_SPEED: float = 1.5
const STUCK_TIME: float = 1.0
const REVERSE_TIME: float = 1.1
const REVERSE_SPEED: float = 5.0
## Jugador detrás (más de este ángulo, rad) y a menos de BEHIND_DISTANCE: marcha atrás.
const BEHIND_ANGLE: float = 1.9
const BEHIND_DISTANCE: float = 12.0
const PATROL_POINT_RADIUS: float = 7.0
const MAX_BODY_TILT: float = 0.09
const TARGET_SPEED_SMOOTHING: float = 8.0
const BRAKE_LIGHT_DECELERATION: float = 1.5
const MAX_WHEEL_STEER: float = 0.45
## Frenado (m/s²) del frenazo de bloqueo.
const BLOCK_BRAKING: float = 32.0
const BLOCK_TURN_RATE: float = 2.4
const BLOCK_STOP_SPEED: float = 0.3
## Segundos con aceleración extra al reanudar la persecución.
const RESUME_BOOST_TIME: float = 2.0
const RESUME_BOOST_MULTIPLIER: float = 2.5
## Con red de calles: metros de ruta por delante a los que apunta y cada cuánto la recalcula.
## Va de ROUTE_LOOK_AHEAD_MIN (despacio, para no recortar esquinas agudas) a ROUTE_LOOK_AHEAD.
const ROUTE_LOOK_AHEAD: float = 12.0
const ROUTE_LOOK_AHEAD_MIN: float = 6.0
const ROUTE_LOOK_AHEAD_TIME: float = 0.7
## Siguiendo la red, distancia (m) a la que una fachada empieza a empujar el volante: las
## calles del mapa miden unos 10 m y la ruta ya las rodea.
const ROUTE_WALL_RANGE: float = 3.5
const ROUTE_INTERVAL: float = 0.15
## Atascada en el tráfico con el jugador a la vista: si pasa JAM_TIME s maniobrando a
## menos de JAM_SPEED y a menos de JAM_DEPLOY_DISTANCE m, los oficiales siguen a pie.
const JAM_TIME: float = 3.0
const JAM_SPEED: float = 6.0
const JAM_DEPLOY_DISTANCE: float = 22.0
## Distancia (m) al punto de patrulla a partir de la cual vuelve por la red de calles.
const PATROL_ROUTE_DISTANCE: float = 24.0
## Segundos desplegada sin que nadie vea al jugador antes de reanudar la persecución.
const UNSEEN_RESUME_TIME: float = 6.0
const SLOPE_SMOOTHING: float = 8.0
## Medias medidas (m) de la caja de colisión.
const HALF_LENGTH: float = 2.2
const HALF_WIDTH: float = 0.95

@export var start_state: State = State.IDLE

@export_group("Conducción")
@export var pursuit_speed: float = 19.0
@export var patrol_speed: float = 8.5
## m/s² al acelerar y al frenar.
@export var acceleration: float = 9.0
@export var braking: float = 18.0
## Giro máximo (rad/s) y aceleración lateral máxima (m/s²): limitan el radio de giro.
@export var max_turn_rate: float = 1.9
@export var max_lateral_accel: float = 16.0
## Distancia (m) a la que se detiene junto al jugador.
@export var stop_distance: float = 5.0
## Distancia (m) desde stop_distance en la que empieza a frenar al acercarse.
@export var approach_slowdown: float = 14.0
## Segundos de anticipación máxima al perseguir (apunta a donde irá el jugador).
@export var pursuit_lead_time: float = 0.5
@export var gravity: float = 20.0
@export var wheel_radius: float = 0.36

@export_group("Agresividad (2 estrellas)")
@export var aggressive_speed_multiplier: float = 1.2
@export var aggressive_acceleration_multiplier: float = 1.3

@export_group("Oficiales")
## Distancia (m) al jugador a la que frena y despliega a sus oficiales.
@export var deploy_distance: float = 13.0
## Distancia lateral (m, X local) a la que bajan los oficiales.
@export var officer_side_offset: float = 1.8
## Grados que gira al frenar para cruzarse.
@export var block_angle_degrees: float = 35.0
## Si el jugador huye EN COCHE a más de esta distancia de los oficiales, suben y sigue.
@export var recall_distance: float = 24.0
## Igual, pero si huye a pie (los oficiales lo siguen corriendo hasta aquí).
@export var foot_recall_distance: float = 40.0
## Segundos tras recoger a los oficiales antes de poder volver a desplegarlos.
@export var redeploy_cooldown: float = 4.0

@export_group("Sensores")
@export var avoid_ray_length: float = 9.0
@export var avoid_strength: float = 1.6
## Alcance (m) de la línea de visión que mantiene la búsqueda.
@export var sight_range: float = 35.0

@export_group("Suspensión visual")
@export var suspension_stiffness: float = 70.0
@export var suspension_damping: float = 9.0
## Cabeceo (rad) por m/s² de aceleración longitudinal.
@export var pitch_per_accel: float = 0.006
## Balanceo (rad) por m/s² de aceleración lateral.
@export var roll_per_lateral: float = 0.004

var _state: State = State.IDLE
var _speed: float = 0.0
var _steer: float = 0.0
var _player: Node3D
var _target: Node3D
var _target_velocity: Vector3 = Vector3.ZERO
var _target_speed: float = 0.0
var _last_target_position: Vector3 = Vector3.ZERO
var _patrol_points: PackedVector3Array = PackedVector3Array()
var _patrol_index: int = 0
var _home_transform: Transform3D = Transform3D.IDENTITY
var _sight_timer: float = 0.0
var _has_sight: bool = false
var _stuck_timer: float = 0.0
var _reverse_timer: float = 0.0
var _avoid_side: float = 1.0
var _avoid_timer: float = 0.0
var _officers: Array[PoliceOfficer] = []
var _block_yaw: float = 0.0
var _redeploy_timer: float = 0.0
var _jam_timer: float = 0.0
var _boost_timer: float = 0.0
var _road_graph: WaypointGraph
var _route_point: Vector3 = Vector3.ZERO
var _route_timer: float = 0.0
var _is_routing: bool = false
var _unseen_time: float = 0.0
## Inclinación de la calle bajo el coche (cabeceo, balanceo), suavizada.
var _slope: Vector2 = Vector2.ZERO
var _drivable_vehicle: SedanBase
var _door_zone: Area3D
var _player_near: bool = false
var _art: VehicleArt
var _is_aggressive: bool = false
var _avoid_memory: float = 0.0
var _pitch: float = 0.0
var _pitch_velocity: float = 0.0
var _roll: float = 0.0
var _roll_velocity: float = 0.0
var _sight_query: PhysicsRayQueryParameters3D

@onready var _art_root: Node3D = $ArtRoot
@onready var _headlight: VehicleHeadlight = $HeadlightSpot
@onready var _health: VehicleHealth = $VehicleHealth
@onready var _taillight_omni: VehicleTaillight = $TaillightOmni
@onready var _siren: SirenLights = $SirenMount
@onready var _ray_left: RayCast3D = $RayLeft
@onready var _ray_right: RayCast3D = $RayRight


func _ready() -> void:
	collision_layer = PhysicsLayers.VEHICLES
	collision_mask = PhysicsLayers.WORLD | PhysicsLayers.VEHICLES
	add_to_group(GameManager.WITNESS_GROUP)
	for ray: RayCast3D in [_ray_left, _ray_right]:
		ray.collision_mask = PhysicsLayers.HITTABLE
		ray.add_exception(self)
		ray.target_position = ray.target_position.normalized() * avoid_ray_length

	_sight_query = PhysicsRayQueryParameters3D.new()
	_sight_query.collision_mask = PhysicsLayers.WORLD
	_home_transform = global_transform
	_art = VehicleArt.new(self, _art_root, _taillight_omni)
	_art.add_mount(_siren)
	_headlight.set_lenses(_art.get_headlight_lenses())
	_headlight.lit_changed.connect(_art.set_tail_lights)
	_build_door_zone()
	_health.setup(self, _art)
	_health.critical_reached.connect(_on_critical_reached)

	EventBus.player_entered_vehicle.connect(_on_player_entered_vehicle)
	EventBus.player_exited_vehicle.connect(_on_player_exited_vehicle)
	EventBus.police_officer_down.connect(_on_police_officer_down)
	EventBus.police_sighting.connect(_on_police_sighting)
	_set_state(start_state)
	ArtUtils.set_dynamic_gi(self)


## Lo llama PopulationManager una vez: a quién perseguir y por dónde patrullar.
func setup(player: Node3D, patrol_points: PackedVector3Array, road_graph: WaypointGraph = null) -> void:
	_player = player
	_road_graph = road_graph
	_patrol_points = patrol_points
	_set_target(player)
	if _state == State.PATROL:
		_patrol_index = _find_nearest_patrol_index()


func _physics_process(delta: float) -> void:
	_track_target(delta)
	if _state == State.IDLE:
		return
	if _state == State.ABANDONED:
		_update_visuals(delta, 0.0, 0.0)  # La carrocería se asienta; nada más se mueve.
		return
	_redeploy_timer = maxf(_redeploy_timer - delta, 0.0)
	var is_jammed: bool = _state == State.PURSUIT and _has_sight and absf(_speed) < JAM_SPEED and _target_speed < JAM_SPEED
	_jam_timer = maxf(_jam_timer + (delta if is_jammed else -delta), 0.0)
	_boost_timer = maxf(_boost_timer - delta, 0.0)
	if is_pursuing() and _is_crew_dead():
		_set_state(State.ABANDONED)
		return
	if _state == State.BLOCKING or _state == State.DEPLOYED:
		_physics_roadblock(delta)
		return

	_route_timer -= delta
	var goal: Vector3 = _get_goal_position()
	var to_goal: Vector3 = goal - global_position
	to_goal.y = 0.0
	var distance: float = to_goal.length()
	var target_distance: float = distance
	if _is_routing and _target != null:
		target_distance = global_position.distance_to(_target.global_position)
	var forward: Vector3 = -global_basis.z
	forward.y = 0.0
	var heading_error: float = forward.signed_angle_to(to_goal, Vector3.UP) if distance > 0.1 else 0.0

	if _state == State.PURSUIT and _should_deploy():
		_start_blocking(heading_error)
		_physics_roadblock(delta)
		return

	var steer: float = clampf(heading_error / STEER_FULL_ANGLE, -1.0, 1.0)
	var target_speed: float = _get_cruise_target(INF if _is_routing else distance)
	# Frena en los giros cerrados.
	target_speed *= lerpf(1.0, 0.35, clampf(absf(heading_error) / (PI * 0.6), 0.0, 1.0))

	# Esquiva: un rayo que toca algo empuja el volante hacia el lado contrario.
	var left_weight: float = _get_ray_weight(_ray_left)
	var right_weight: float = _get_ray_weight(_ray_right)
	steer = clampf(steer + (right_weight - left_weight) * avoid_strength, -1.0, 1.0)
	# Obstáculo de frente (los dos rayos): elige un lado y lo mantiene un rato; si
	# no, los dos empujes se anulan y el coche choca de frente.
	_avoid_timer = maxf(_avoid_timer - delta, 0.0)
	_avoid_memory = maxf(_avoid_memory - delta, 0.0)
	if minf(left_weight, right_weight) > HEAD_ON_WEIGHT and _avoid_timer <= 0.0:
		_commit_avoid_side(left_weight, right_weight, heading_error, AVOID_COMMIT_TIME)
	if _avoid_timer > 0.0:
		steer = _avoid_side
		target_speed = minf(target_speed, AVOID_SPEED)
	# Frena según el espacio libre: del todo si el frente está cerrado, algo si
	# solo hay un obstáculo a un lado.
	var free_ahead: float = (1.0 - minf(left_weight, right_weight)) * avoid_ray_length - AVOID_BRAKE_MARGIN
	target_speed = minf(target_speed, sqrt(2.0 * braking * maxf(free_ahead, 0.0)) + 1.0)
	if maxf(left_weight, right_weight) > 0.5:
		target_speed = minf(target_speed, _get_pursuit_speed() * 0.6)

	var is_target_behind: bool = (
		_state == State.PURSUIT and not _is_routing and distance < BEHIND_DISTANCE and distance > stop_distance
		and absf(heading_error) > BEHIND_ANGLE
	)
	if _reverse_timer > 0.0 or is_target_behind:
		_reverse_timer = maxf(_reverse_timer - delta, 0.0)
		target_speed = -REVERSE_SPEED
	elif _update_stuck(delta, target_speed) or (free_ahead <= 0.0 and absf(_speed) < FRONT_BLOCKED_SPEED):
		# Atascado o frente cerrado: marcha atrás girando el morro hacia el lado libre.
		_reverse_timer = REVERSE_TIME
		target_speed = -REVERSE_SPEED
		_commit_avoid_side(left_weight, right_weight, heading_error, REVERSE_TIME + AVOID_COMMIT_TIME)
		steer = _avoid_side

	var rate: float = acceleration if absf(target_speed) > absf(_speed) and signf(target_speed) == signf(_speed) else braking
	if rate == acceleration:
		if _boost_timer > 0.0:
			rate *= RESUME_BOOST_MULTIPLIER
		elif _is_aggressive:
			rate *= aggressive_acceleration_multiplier
	var previous_speed: float = _speed
	_speed = move_toward(_speed, target_speed, rate * delta)
	_steer = move_toward(_steer, steer, 4.0 * delta)

	# Giro limitado por velocidad: radio mínimo y aceleración lateral máxima. En
	# marcha atrás el morro también gira hacia el lado del volante (maniobra).
	var abs_speed: float = absf(_speed)
	var max_rate: float = minf(max_turn_rate, max_lateral_accel / maxf(abs_speed, 0.1))
	var yaw_rate: float = _steer * max_rate * clampf(abs_speed / FULL_TURN_SPEED, 0.0, 1.0)
	rotation.y = wrapf(rotation.y + yaw_rate * delta, -PI, PI)

	var heading: Vector3 = -global_basis.z
	velocity.x = heading.x * _speed
	velocity.z = heading.z * _speed
	velocity.y = -0.5 if is_on_floor() else velocity.y - gravity * delta
	move_and_slide()

	# Si chocó, la velocidad real manda (no acumula velocidad contra un muro).
	var real_velocity: Vector3 = get_real_velocity()
	real_velocity.y = 0.0
	if real_velocity.length() < abs_speed:
		_speed = signf(_speed) * real_velocity.length()

	_update_visuals(delta, (_speed - previous_speed) / delta, abs_speed * yaw_rate)
	if _state == State.PURSUIT:
		_update_sight(delta, target_distance)


# --- API para PopulationManager ---------------------------------------------------

func start_pursuit() -> void:
	_set_state(State.PURSUIT)


func start_patrol() -> void:
	_set_state(State.PATROL)


## Teletransporta la patrulla (reposición desde el pool), parada y sin inercia.
func place_at(spawn_transform: Transform3D) -> void:
	_health.restore()  # Recién llegada desde fuera de cámara.
	global_transform = spawn_transform
	velocity = Vector3.ZERO
	_speed = 0.0
	_stuck_timer = 0.0
	_reverse_timer = 0.0
	_reset_suspension()


## Vuelve a su plaza de estacionamiento original (posición de la escena) en IDLE.
func park_at_home() -> void:
	place_at(_home_transform)
	_set_state(State.IDLE)


func get_state() -> State:
	return _state


## Persecución de 2 estrellas: más rápida y con oficiales más agresivos.
func set_aggressive(is_aggressive: bool) -> void:
	_is_aggressive = is_aggressive
	for officer: PoliceOfficer in _officers:
		officer.set_aggressive(is_aggressive)


## Testigo (GameManager.WITNESS_GROUP): si está en servicio y con alguien dentro.
func can_witness() -> bool:
	return _state != State.ABANDONED and _state != State.STOLEN and count_alive_officers() > 0


## true en persecución, frenando para el bloqueo o con los oficiales desplegados.
func is_pursuing() -> bool:
	return _state == State.PURSUIT or _state == State.BLOCKING or _state == State.DEPLOYED


func is_deployed() -> bool:
	return _state == State.DEPLOYED


## Lo llama PopulationManager: su tripulación del pool (conductor, copiloto).
## Reemplaza la anterior; quien deja la patrulla queda libre en el pool.
func assign_officers(officers: Array[PoliceOfficer]) -> void:
	for previous: PoliceOfficer in _officers:
		if not officers.has(previous) and previous.get_vehicle() == self:
			previous.release_vehicle()
	_officers = officers.duplicate()
	for officer: PoliceOfficer in _officers:
		officer.assign_vehicle(self)
		officer.set_aggressive(_is_aggressive)


## Saca a un oficial de la tripulación (PopulationManager se lo lleva al pool).
func remove_officer(officer: PoliceOfficer) -> void:
	_officers.erase(officer)
	if officer.get_vehicle() == self:
		officer.release_vehicle()


func count_alive_officers() -> int:
	return _count_alive_officers()


## Balas del jugador (WeaponSystem).
func take_damage_from(amount: float, _from_position: Vector3) -> void:
	_health.apply_bullet(amount, true)


## Balas que no son del jugador (policía).
func take_damage(amount: float) -> void:
	_health.apply_bullet(amount, false)


func get_vehicle_health() -> VehicleHealth:
	return _health


## true si cayeron todos sus oficiales y quedó vacía en la calle (o la destruyeron).
func is_abandoned() -> bool:
	return _state == State.ABANDONED


## true si el jugador se la llevó (este nodo está oculto).
func is_stolen() -> bool:
	return _state == State.STOLEN


## Sedán con colores de policía que aparecerá al robarla (lo asigna PopulationManager).
func set_drivable_vehicle(vehicle: SedanBase) -> void:
	_drivable_vehicle = vehicle


func get_drivable_vehicle() -> SedanBase:
	return _drivable_vehicle


## El jugador se lleva la patrulla abandonada: devuelve el SedanBase que ocupa su
## lugar (null si no se puede).
func hijack() -> SedanBase:
	if _state != State.ABANDONED or _health.is_disabled() or _drivable_vehicle == null or not _drivable_vehicle.is_parked_hidden():
		return null
	var stolen: SedanBase = _drivable_vehicle
	_drivable_vehicle = null  # El manager le asignará otro al reciclarla.
	var spawn_transform: Transform3D = global_transform.translated(Vector3.UP * STOLEN_SEDAN_SPAWN_HEIGHT)
	var location: Vector3 = global_position
	_set_state(State.STOLEN)  # Primero sale de la física: el sedán aparece en el mismo sitio.
	stolen.spawn_at(spawn_transform, Vector3.ZERO)
	stolen.get_vehicle_health().copy_from(_health)
	EventBus.crime_committed.emit(EventBus.CRIME_SEVERITY_MINOR, location)
	return stolen


func get_officers() -> Array[PoliceOfficer]:
	return _officers


## Sube a los oficiales. Con restore = true también revive a los abatidos y les
## devuelve la salud (vuelven limpios al pool para la próxima persecución).
func recall_officers(restore: bool) -> void:
	for officer: PoliceOfficer in _officers:
		if restore:
			officer.restore()
		else:
			officer.return_to_vehicle()


## true si en la última comprobación veía al jugador (dentro de sight_range).
func has_line_of_sight() -> bool:
	return _has_sight


func get_speed() -> float:
	return _speed


# --- IA ----------------------------------------------------------------------------

func _set_state(new_state: State) -> void:
	var was_roadblock: bool = _state == State.BLOCKING or _state == State.DEPLOYED
	if was_roadblock and new_state != State.DEPLOYED and new_state != State.BLOCKING and not _health.is_disabled():
		recall_officers(false)  # Nadie se queda en la calle si la patrulla se va.
	if new_state == State.STOLEN:
		visible = false
		process_mode = Node.PROCESS_MODE_DISABLED
	elif _state == State.STOLEN:
		visible = true
		process_mode = Node.PROCESS_MODE_INHERIT
	_state = new_state
	_update_door_zone()
	_headlight.set_powered(new_state == State.PATROL or is_pursuing())
	_has_sight = false
	_jam_timer = 0.0
	_sight_timer = 0.0
	var is_pursuing_now: bool = is_pursuing()
	_siren.set_active(is_pursuing_now, new_state == State.BLOCKING or new_state == State.DEPLOYED)
	var is_moving: bool = new_state == State.PATROL or is_pursuing_now
	_ray_left.enabled = is_moving
	_ray_right.enabled = is_moving
	if not is_moving:
		velocity = Vector3.ZERO
		_speed = 0.0
		_art.set_brake_lights(false)
	if new_state == State.IDLE:
		_reset_suspension()
	elif new_state == State.PATROL:
		_patrol_index = _find_nearest_patrol_index()


func _get_goal_position() -> Vector3:
	_is_routing = false
	if _state == State.PURSUIT and _target != null:
		if _road_graph != null and not _has_sight:
			return _get_route_point(_target.global_position)
		var distance: float = global_position.distance_to(_target.global_position)
		var lead: float = pursuit_lead_time * clampf(distance / 30.0, 0.0, 1.0)
		return _target.global_position + _target_velocity * lead
	if _patrol_points.is_empty():
		return global_position - global_basis.z * 10.0
	var point: Vector3 = _patrol_points[_patrol_index]
	if Vector2(point.x - global_position.x, point.z - global_position.z).length() < PATROL_POINT_RADIUS:
		_patrol_index = (_patrol_index + 1) % _patrol_points.size()
		point = _patrol_points[_patrol_index]
	if _road_graph != null and global_position.distance_to(point) > PATROL_ROUTE_DISTANCE:
		return _get_route_point(point)
	return point


## Siguiente punto hacia `destination` siguiendo las calles (no atraviesa manzanas).
func _get_route_point(destination: Vector3) -> Vector3:
	_is_routing = true
	if _route_timer <= 0.0:
		_route_timer = ROUTE_INTERVAL
		_route_point = _road_graph.get_steering_point(global_position, destination, clampf(absf(_speed) * ROUTE_LOOK_AHEAD_TIME, ROUTE_LOOK_AHEAD_MIN, ROUTE_LOOK_AHEAD))
	return _route_point


func _get_cruise_target(distance: float) -> float:
	if _state != State.PURSUIT:
		return patrol_speed
	var approach: float = clampf((distance - stop_distance) / approach_slowdown, 0.0, 1.0)
	# No frena del todo si el jugador se aleja rápido: iguala su velocidad.
	var top_speed: float = _get_pursuit_speed()
	return maxf(top_speed * approach, minf(_target_speed, top_speed) * approach)


func _get_pursuit_speed() -> float:
	return pursuit_speed * (aggressive_speed_multiplier if _is_aggressive else 1.0)


## 0 (libre) .. 1 (obstáculo pegado) para un rayo de esquiva. Ignora al objetivo.
func _get_ray_weight(ray: RayCast3D) -> float:
	if not ray.is_colliding():
		return 0.0
	var collider: Object = ray.get_collider()
	if collider == _target or collider == _player:
		return 0.0
	var hit_distance: float = ray.global_position.distance_to(ray.get_collision_point())
	var reach: float = ROUTE_WALL_RANGE if _is_routing and collider is StaticBody3D else avoid_ray_length
	return 1.0 - clampf(hit_distance / reach, 0.0, 1.0)


## Devuelve true en el frame en que detecta un atasco (y arranca la marcha atrás).
func _update_stuck(delta: float, target_speed: float) -> bool:
	var real_velocity: Vector3 = get_real_velocity()
	real_velocity.y = 0.0
	if target_speed > STUCK_MIN_TARGET_SPEED and real_velocity.length() < STUCK_MAX_REAL_SPEED:
		_stuck_timer += delta
		if _stuck_timer >= STUCK_TIME:
			_stuck_timer = 0.0
			_reverse_timer = REVERSE_TIME
			return true
	else:
		_stuck_timer = 0.0
	return false


## Elige hacia qué lado rodear (+1 izquierda, -1 derecha) y lo mantiene `duration`
## s. Repite el último lado si esquivó hace poco (no oscila ante un muro largo).
func _commit_avoid_side(left_weight: float, right_weight: float, heading_error: float, duration: float) -> void:
	if _avoid_memory <= 0.0:
		if absf(left_weight - right_weight) > AVOID_SIDE_TIE:
			_avoid_side = 1.0 if left_weight < right_weight else -1.0
		else:
			_avoid_side = 1.0 if heading_error >= 0.0 else -1.0
	_avoid_timer = duration
	_avoid_memory = duration + AVOID_MEMORY_TIME


func _find_nearest_patrol_index() -> int:
	var best_index: int = 0
	var best_distance: float = INF
	for index: int in _patrol_points.size():
		var distance: float = global_position.distance_squared_to(_patrol_points[index])
		if distance < best_distance:
			best_distance = distance
			best_index = index
	# El siguiente al más cercano: sigue el sentido del circuito sin dar media vuelta.
	return (best_index + 1) % _patrol_points.size() if not _patrol_points.is_empty() else 0


# --- Bloqueo y oficiales -------------------------------------------------------

func _should_deploy() -> bool:
	if _target == null or _redeploy_timer > 0.0 or _count_alive_officers() == 0:
		return false
	if _road_graph != null and not _has_sight:
		return false  # Hay una manzana en medio.
	var to_target: Vector3 = _target.global_position - global_position
	var reach: float = deploy_distance if _jam_timer < JAM_TIME else maxf(deploy_distance, JAM_DEPLOY_DISTANCE)
	return Vector2(to_target.x, to_target.z).length() < reach


func _start_blocking(heading_error: float) -> void:
	_set_state(State.BLOCKING)
	# Gira hacia el lado contrario al jugador: la patrulla queda cruzada, de costado.
	var side: float = -1.0 if heading_error >= 0.0 else 1.0
	_block_yaw = wrapf(rotation.y + deg_to_rad(block_angle_degrees) * side, -PI, PI)
	_steer = side


func _physics_roadblock(delta: float) -> void:
	var previous_speed: float = _speed
	var yaw_rate: float = 0.0
	if _state == State.BLOCKING:
		_speed = move_toward(_speed, 0.0, BLOCK_BRAKING * delta)
		var remaining: float = wrapf(_block_yaw - rotation.y, -PI, PI)
		yaw_rate = clampf(remaining / maxf(delta, 0.001), -BLOCK_TURN_RATE, BLOCK_TURN_RATE)
		if absf(_speed) < 1.0:
			yaw_rate = 0.0  # Parado ya no gira.
		rotation.y = wrapf(rotation.y + yaw_rate * delta, -PI, PI)
	else:
		_speed = 0.0
	var heading: Vector3 = -global_basis.z
	velocity.x = heading.x * _speed
	velocity.z = heading.z * _speed
	velocity.y = -0.5 if is_on_floor() else velocity.y - gravity * delta
	move_and_slide()

	var real_velocity: Vector3 = get_real_velocity()
	real_velocity.y = 0.0
	if real_velocity.length() < absf(_speed):
		_speed = signf(_speed) * real_velocity.length()
	_update_visuals(delta, (_speed - previous_speed) / delta, absf(_speed) * yaw_rate)

	var distance: float = INF
	if _target != null:
		distance = Vector2(_target.global_position.x - global_position.x, _target.global_position.z - global_position.z).length()
		_update_sight(delta, distance)

	if _state == State.BLOCKING:
		if absf(_speed) <= BLOCK_STOP_SPEED:
			_deploy_officers()
		return
	_unseen_time += delta
	if _is_player_escaping() or (_road_graph != null and _unseen_time > UNSEEN_RESUME_TIME):
		_resume_pursuit()


func _deploy_officers() -> void:
	_state = State.DEPLOYED
	_unseen_time = 0.0
	_speed = 0.0
	velocity = Vector3.ZERO
	_place_officers()
	EventBus.police_officers_deployed.emit(self, global_position)


## Baja a los oficiales vivos que siguen dentro, uno a cada lado.
func _place_officers() -> void:
	var target_position: Vector3 = _target.global_position if _target != null else global_position
	for index: int in _officers.size():
		var officer: PoliceOfficer = _officers[index]
		if not officer.is_alive() or officer.is_deployed():
			continue
		var side: float = -1.0 if index % 2 == 0 else 1.0
		var spawn: Vector3 = global_transform * Vector3(side * officer_side_offset, 0.05, -0.3)
		officer.deploy_at(spawn, target_position - spawn)


## El jugador se alejó de los oficiales desplegados: en coche a recall_distance,
## a pie a foot_recall_distance.
func _is_player_escaping() -> bool:
	if _target == null:
		return false
	var limit: float = recall_distance if _target != _player else foot_recall_distance
	var nearest: float = INF
	for officer: PoliceOfficer in _officers:
		if officer.is_deployed():
			nearest = minf(nearest, officer.global_position.distance_to(_target.global_position))
	return nearest > limit


func _resume_pursuit() -> void:
	_set_state(State.PURSUIT)  # Recoge a los vivos (ver _set_state).
	_redeploy_timer = redeploy_cooldown
	_boost_timer = RESUME_BOOST_TIME


func _count_alive_officers() -> int:
	var alive: int = 0
	for officer: PoliceOfficer in _officers:
		if officer.is_alive():
			alive += 1
	return alive


func _on_police_officer_down(officer: Node3D, _position: Vector3) -> void:
	var own: PoliceOfficer = officer as PoliceOfficer
	if own == null or not _officers.has(own):
		return
	if is_pursuing() and _is_crew_dead():
		_set_state(State.ABANDONED)


## Destruida: queda fuera de servicio y los oficiales que iban dentro bajan a combatir.
func _on_critical_reached(is_player_fault: bool) -> void:
	_set_state(State.ABANDONED)
	if is_player_fault:
		GameManager.add_heat(GameManager.HEAT_PER_STAR)  # Avisan por radio: no hace falta testigo.
	if GameManager.wanted_stars > 0:
		_place_officers()


## true si tiene tripulación asignada y ninguno de sus oficiales sigue vivo.
func _is_crew_dead() -> bool:
	return not _officers.is_empty() and _count_alive_officers() == 0


# --- Puerta (solo abandonada) --------------------------------------------------

func _build_door_zone() -> void:
	_door_zone = Area3D.new()
	_door_zone.name = "DoorZone"
	_door_zone.collision_layer = 0
	_door_zone.collision_mask = PhysicsLayers.WORLD  # Capa del jugador.
	_door_zone.monitorable = false
	_door_zone.monitoring = false
	_door_zone.position = DOOR_ZONE_POSITION
	var shape: CollisionShape3D = CollisionShape3D.new()
	var sphere: SphereShape3D = SphereShape3D.new()
	sphere.radius = DOOR_ZONE_RADIUS
	shape.shape = sphere
	_door_zone.add_child(shape)
	add_child(_door_zone)
	_door_zone.body_entered.connect(_on_door_zone_body_entered)
	_door_zone.body_exited.connect(_on_door_zone_body_exited)


func _update_door_zone() -> void:
	var is_open: bool = _state == State.ABANDONED and not _health.is_disabled()
	_door_zone.set_deferred(&"monitoring", is_open)
	if not is_open and _player_near:
		_player_near = false
		EventBus.player_near_vehicle.emit(self, false)


func _on_door_zone_body_entered(body: Node3D) -> void:
	if body.is_in_group(PLAYER_GROUP) and _state == State.ABANDONED:
		_player_near = true
		EventBus.player_near_vehicle.emit(self, true)


func _on_door_zone_body_exited(body: Node3D) -> void:
	if body.is_in_group(PLAYER_GROUP) and _player_near:
		_player_near = false
		EventBus.player_near_vehicle.emit(self, false)


# --- Objetivo y visión -------------------------------------------------------------

func _set_target(target: Node3D) -> void:
	_target = target
	if _target != null:
		_last_target_position = _target.global_position
	_target_velocity = Vector3.ZERO
	_target_speed = 0.0
	var excluded: Array[RID] = [get_rid()]
	for body: Node3D in [_player, _target]:
		var collision_object: CollisionObject3D = body as CollisionObject3D
		if collision_object != null:
			excluded.append(collision_object.get_rid())
	if _sight_query != null:
		_sight_query.exclude = excluded


## Estima la velocidad del objetivo por diferencia de posiciones (sirve igual a
## pie que en coche, sin depender del tipo de cuerpo).
func _track_target(delta: float) -> void:
	if _target == null or delta <= 0.0:
		return
	var position_now: Vector3 = _target.global_position
	var instant_velocity: Vector3 = (position_now - _last_target_position) / delta
	_last_target_position = position_now
	var weight: float = 1.0 - exp(-TARGET_SPEED_SMOOTHING * delta)
	_target_velocity = _target_velocity.lerp(instant_velocity, weight)
	_target_speed = Vector2(_target_velocity.x, _target_velocity.z).length()


func _update_sight(delta: float, distance: float) -> void:
	_sight_timer -= delta
	if _sight_timer > 0.0 or _target == null:
		return
	_sight_timer = SIGHT_CHECK_INTERVAL
	_has_sight = false
	if distance > sight_range:
		return
	_sight_query.from = global_position + Vector3.UP * EYE_HEIGHT
	_sight_query.to = _target.global_position + Vector3.UP * TARGET_HEIGHT
	var hit: Dictionary = get_world_3d().direct_space_state.intersect_ray(_sight_query)
	if hit.is_empty():
		_has_sight = true
		EventBus.police_sighting.emit(distance, _target_speed)


# --- Visual ------------------------------------------------------------------------

func _update_visuals(delta: float, longitudinal_accel: float, lateral_accel: float) -> void:
	# Suspensión: muelle amortiguado hacia el cabeceo/balanceo que pide la inercia.
	var target_pitch: float = clampf(longitudinal_accel * pitch_per_accel, -MAX_BODY_TILT, MAX_BODY_TILT)
	var target_roll: float = clampf(-lateral_accel * roll_per_lateral, -MAX_BODY_TILT, MAX_BODY_TILT)
	_pitch_velocity += ((target_pitch - _pitch) * suspension_stiffness - _pitch_velocity * suspension_damping) * delta
	_roll_velocity += ((target_roll - _roll) * suspension_stiffness - _roll_velocity * suspension_damping) * delta
	_pitch = clampf(_pitch + _pitch_velocity * delta, -MAX_BODY_TILT, MAX_BODY_TILT)
	_roll = clampf(_roll + _roll_velocity * delta, -MAX_BODY_TILT, MAX_BODY_TILT)
	var slope: Vector2 = Vector2.ZERO
	if is_on_floor():
		var normal: Vector3 = global_basis.inverse() * get_floor_normal()
		slope = Vector2(atan2(normal.z, normal.y), atan2(-normal.x, normal.y))
	elif _state == State.ABANDONED:
		slope = _slope  # Ya no se mueve: conserva la inclinación de la calle.
	_slope = _slope.lerp(slope, 1.0 - exp(-SLOPE_SMOOTHING * delta))
	# La caja de colisión no se inclina y se apoya en su esquina alta: baja el arte al suelo.
	var lift: float = HALF_LENGTH * tan(absf(_slope.x)) + HALF_WIDTH * tan(absf(_slope.y))
	_art.set_lean(_pitch + _slope.x, _roll + _slope.y, -lift)

	_art.roll_wheels(_speed * delta, wheel_radius, _steer * MAX_WHEEL_STEER)
	if _state != State.ABANDONED:
		# Frenando, dando marcha atrás o detenida en el bloqueo.
		var is_slowing: bool = longitudinal_accel * signf(_speed) < -BRAKE_LIGHT_DECELERATION
		_art.set_brake_lights(is_slowing or _speed < -0.1 or (is_pursuing() and is_zero_approx(_speed)))


func _reset_suspension() -> void:
	_pitch = 0.0
	_roll = 0.0
	_pitch_velocity = 0.0
	_roll_velocity = 0.0
	_art.set_lean(0.0, 0.0)


func _on_police_sighting(_distance: float, _target_speed_seen: float) -> void:
	_unseen_time = 0.0


func _on_player_entered_vehicle(vehicle: Node3D) -> void:
	_set_target(vehicle)


func _on_player_exited_vehicle(_vehicle: Node3D) -> void:
	_set_target(_player)
