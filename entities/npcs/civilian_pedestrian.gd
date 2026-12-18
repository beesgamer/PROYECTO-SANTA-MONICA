class_name CivilianPedestrian
extends CharacterBody3D
## Peatón civil ultraligero (Sprint 4): máquina de estados sin NavigationAgent.
##
##   WANDER   → camina hacia un punto de ruta al azar (waypoints, los asigna
##              PopulationManager); a veces se detiene unos segundos. Si ObstacleRay
##              detecta algo delante, gira avoid_turn_degrees durante avoid_time.
##   FLEE     → corre alejándose del peligro durante flee_duration segundos. Se
##              activa con EventBus.crime_committed o pedestrian_panicked dentro de
##              panic_radius, o al recibir daño.
##   DEAD     → salud (max_health = 50) en 0: cae con física (HumanoidBody.start_ragdoll), sin colisión,
##              y emite EventBus.crime_committed(CRIME_SEVERITY_MINOR, posición).
##              PopulationManager suelta dinero (pool de PickupItem) al recibir
##              EventBus.pedestrian_hit(..., is_fatal = true) y lo recicla.
##   INACTIVE → oculto y sin física, esperando en el pool.
##   KNOCKED  → atropellado sin morir: ragdoll, se levanta del suelo y huye.
##
## Daño: take_damage_from(cantidad, origen) (balas, golpes, atropellos) o
## take_damage(cantidad). Emite pedestrian_hit y, si sobrevive,
## pedestrian_panicked(origen) para que los demás también huyan.
## Impacto: retrocede en la dirección del golpe (si muere o lo atropellan, ragdoll) y
## destella (HitFlash): blanco si sobrevive, rojo si muere.
##
## Conductores: eject_at() lo hace aparecer junto a un coche, ya huyendo.
##
## Color: el material es compartido (pedestrian_body.gdshader); cada peatón cambia
## su parámetro de instancia "body_color" (cuerpo) y la cabeza un tono de piel.
##
## Capas: collision_layer = PhysicsLayers.PEDESTRIANS, mask = WORLD | PEDESTRIANS
## (choca con el mundo, el jugador y otros peatones; no con coches).
##
## Nodos requeridos (definidos en res://entities/npcs/civilian_pedestrian.tscn):
##   CivilianPedestrian (CharacterBody3D)
##   ├── CollisionShape3D (CapsuleShape3D)
##   └── VisualPivot (Node3D)             ← gira hacia donde camina (frente = -Z)
##       ├── ArtRoot (Node3D)             ← arte sustituible (docs/ART_PIPELINE.md):
##       │                                  Body* y Head* con pedestrian_body.gdshader
##       │                                  reciben un color al azar
##       └── ObstacleRay (RayCast3D)      ← corto, hacia -Z

enum State { WANDER, FLEE, DEAD, INACTIVE, KNOCKED }

const PEDESTRIAN_GROUP: StringName = &"pedestrians"
const COLOR_PARAMETER: StringName = &"body_color"
const ARRIVE_DISTANCE: float = 1.5
const MIN_FACING_SPEED_SQUARED: float = 0.04
## Desnivel (m) con el punto de destino, más pendiente máxima, que aún es camino normal.
const OFF_GRAPH_HEIGHT: float = 0.8
const OFF_GRAPH_GRADE: float = 0.15
## Altura (m) del golpe en el cuerpo físico: defensa de un coche o pecho.
const BUMPER_HEIGHT: float = 0.5
const CHEST_HIT_HEIGHT: float = 1.25
const RUN_OVER_CARRY: float = 0.85
const RUN_OVER_MAX_SPEED: float = 14.0
## Segundos tumbado antes de levantarse.
const KNOCKED_TIME: float = 0.9
const SKIN_TONES: Array[Color] = [
	Color(0.96, 0.8, 0.66), Color(0.85, 0.65, 0.48), Color(0.68, 0.48, 0.33), Color(0.47, 0.32, 0.22),
]

@export_group("Movimiento")
@export var walk_speed: float = 1.4
@export var flee_speed: float = 5.2
## m/s² para alcanzar la velocidad objetivo.
@export var acceleration: float = 10.0
## Mayor = gira antes hacia donde camina.
@export var turn_smoothing: float = 8.0
@export var gravity: float = 18.0

@export_group("Comportamiento")
@export var max_health: float = 50.0
## Radio (m) en el que un delito o un susto hace huir al peatón.
@export var panic_radius: float = 22.0
@export var flee_duration: float = 8.0
@export var avoid_turn_degrees: float = 70.0
@export var avoid_time: float = 0.7
## Probabilidad de quedarse quieto al llegar a un punto de ruta.
@export_range(0.0, 1.0) var idle_chance: float = 0.3
@export var idle_time_min: float = 1.0
@export var idle_time_max: float = 3.0
## Segundos casi sin avanzar antes de cambiar de rumbo.
@export var stuck_time: float = 1.5

@export_group("Impacto")
## Velocidad (m/s) del empujón al recibir daño y sobrevivir.
@export var knockback_speed: float = 4.0

## Puntos de ruta globales (los asigna PopulationManager).
var waypoints: PackedVector3Array = PackedVector3Array()
## Red de banquetas (opcional): camina de un punto a otro conectado, sin atajar por las
## manzanas. La asigna PopulationManager.
var graph: WaypointGraph

var _state: State = State.WANDER
var _health: float = 50.0
var _target: Vector3 = Vector3.ZERO
## Punto de la red al que va y del que viene (-1 = ninguno).
var _graph_index: int = -1
var _previous_graph_index: int = -1
var _flee_from: Vector3 = Vector3.ZERO
var _flee_timer: float = 0.0
var _idle_timer: float = 0.0
var _avoid_timer: float = 0.0
var _avoid_sign: float = 1.0
var _stuck_timer: float = 0.0
var _knocked_timer: float = 0.0
var _humanoid: HumanoidBody
var _hit_flash: HitFlash
var _body_meshes: Array[MeshInstance3D] = []
var _head_meshes: Array[MeshInstance3D] = []
var _rng: RandomNumberGenerator = RandomNumberGenerator.new()

@onready var _collision_shape: CollisionShape3D = $CollisionShape3D
@onready var _visual_pivot: Node3D = $VisualPivot
@onready var _art_root: Node3D = $VisualPivot/ArtRoot
@onready var _obstacle_ray: RayCast3D = $VisualPivot/ObstacleRay


func _ready() -> void:
	add_to_group(PEDESTRIAN_GROUP)
	add_to_group(GameManager.WITNESS_GROUP)
	_hit_flash = HitFlash.new(_art_root)
	for body: Node in _art_root.find_children("*", "HumanoidBody", true, false):
		_humanoid = body as HumanoidBody
	_body_meshes = ArtUtils.find_meshes(_art_root, "Body*")
	_head_meshes = ArtUtils.find_meshes(_art_root, "Head*")
	_rng.randomize()
	_avoid_sign = 1.0 if _rng.randf() < 0.5 else -1.0
	_health = max_health
	_obstacle_ray.collision_mask = PhysicsLayers.HITTABLE
	_obstacle_ray.add_exception(self)
	_randomize_look()
	EventBus.crime_committed.connect(_on_crime_committed)
	EventBus.pedestrian_panicked.connect(_on_pedestrian_panicked)
	ArtUtils.set_dynamic_gi(self)


func _physics_process(delta: float) -> void:
	_hit_flash.update(delta)
	if _state == State.DEAD:
		if not _hit_flash.is_active():
			set_physics_process(false)  # El cuerpo lo lleva HumanoidBody.
		return
	if _state == State.KNOCKED:
		_update_knocked(delta)
		return

	var direction: Vector3 = Vector3.ZERO
	var speed: float = walk_speed
	if _state == State.FLEE:
		_flee_timer -= delta
		if _flee_timer <= 0.0:
			_state = State.WANDER
			_graph_index = -1
			_pick_target()
		else:
			direction = _get_flee_direction()
			speed = flee_speed
	if _state == State.WANDER:
		direction = _get_wander_direction(delta)

	if direction != Vector3.ZERO:
		if _obstacle_ray.is_colliding():
			_avoid_timer = avoid_time
		if _avoid_timer > 0.0:
			_avoid_timer -= delta
			direction = direction.rotated(Vector3.UP, deg_to_rad(avoid_turn_degrees) * _avoid_sign)
		if _state == State.FLEE and is_on_wall():
			direction = _slide_along_wall(direction)

	var horizontal: Vector3 = Vector3(velocity.x, 0.0, velocity.z).move_toward(direction * speed, acceleration * delta)
	velocity.x = horizontal.x
	velocity.z = horizontal.z
	if is_on_floor():
		velocity.y = 0.0
	else:
		velocity.y -= gravity * delta
	move_and_slide()

	if horizontal.length_squared() > MIN_FACING_SPEED_SQUARED:
		var facing_yaw: float = atan2(-horizontal.x, -horizontal.z)
		_visual_pivot.rotation.y = lerp_angle(_visual_pivot.rotation.y, facing_yaw, 1.0 - exp(-turn_smoothing * delta))

	_update_stuck(delta, direction, speed)


## Daño con origen (balas, golpes, atropellos): huye de `from_position`.
func take_damage_from(amount: float, from_position: Vector3) -> void:
	if amount <= 0.0 or _state == State.DEAD or _state == State.INACTIVE:
		return
	_health = maxf(_health - amount, 0.0)
	var is_fatal: bool = _health <= 0.0
	_hit_flash.start(is_fatal)
	EventBus.pedestrian_hit.emit(self, amount, is_fatal)
	var push: Vector3 = global_position - from_position
	push.y = 0.0
	push = push.normalized()
	var vehicle: Node3D = _find_hitting_vehicle(from_position)
	if is_fatal:
		_die(_get_fall_push(vehicle, push, amount), BUMPER_HEIGHT if vehicle != null else CHEST_HIT_HEIGHT)
	elif _state == State.KNOCKED:
		return
	elif vehicle != null:
		EventBus.pedestrian_panicked.emit(from_position)
		_knock_down(_get_fall_push(vehicle, push, amount), from_position)
	else:
		velocity += push * knockback_speed
		if _humanoid != null:
			_humanoid.react_to_hit(push)
		EventBus.pedestrian_panicked.emit(from_position)
		_start_flee(from_position)


## Daño sin origen conocido: huye hacia atrás.
func take_damage(amount: float) -> void:
	take_damage_from(amount, global_position - _visual_pivot.global_basis.z)


func get_state() -> State:
	return _state


func get_health() -> float:
	return _health


func is_dead() -> bool:
	return _state == State.DEAD


## true si quedó a otra altura que su banqueta (p. ej. en el río, bajo el puente).
func is_off_graph() -> bool:
	if graph == null or _state != State.WANDER:
		return false
	var offset: Vector3 = _target - global_position
	return absf(offset.y) > OFF_GRAPH_HEIGHT + Vector2(offset.x, offset.z).length() * OFF_GRAPH_GRADE


## Testigo (GameManager.WITNESS_GROUP): vivo y en el mundo.
func can_witness() -> bool:
	return is_active() and not is_dead() and _health > 0.0


## Voz de mujer u hombre (SoundDirector).
func is_female() -> bool:
	return _humanoid != null and _humanoid.is_female()


func is_active() -> bool:
	return _state != State.INACTIVE


## Reaparece vivo y caminando en `world_position` (reciclado desde el pool).
func respawn(world_position: Vector3) -> void:
	_state = State.WANDER
	_health = max_health
	_flee_timer = 0.0
	_idle_timer = 0.0
	_avoid_timer = 0.0
	_stuck_timer = 0.0
	velocity = Vector3.ZERO
	global_position = world_position
	_visual_pivot.position = Vector3.ZERO
	_visual_pivot.rotation = Vector3(0.0, _rng.randf() * TAU, 0.0)
	_hit_flash.clear()
	if _humanoid != null:
		_humanoid.revive()
	_collision_shape.set_deferred(&"disabled", false)
	_obstacle_ray.enabled = true
	_randomize_look()
	visible = true
	set_physics_process(true)
	_graph_index = -1
	_pick_target()


## Reaparece en `world_position` huyendo de `danger_position` (conductor expulsado).
func eject_at(world_position: Vector3, danger_position: Vector3) -> void:
	respawn(world_position)
	_start_flee(danger_position)
	var direction: Vector3 = _get_flee_direction()
	_visual_pivot.rotation.y = atan2(-direction.x, -direction.z)


## Lo oculta y lo saca de la simulación (queda libre en el pool).
func deactivate() -> void:
	_state = State.INACTIVE
	velocity = Vector3.ZERO
	visible = false
	if _humanoid != null:
		_humanoid.revive()
	_collision_shape.set_deferred(&"disabled", true)
	_obstacle_ray.enabled = false
	set_physics_process(false)


func _get_wander_direction(delta: float) -> Vector3:
	if _idle_timer > 0.0:
		_idle_timer -= delta
		return Vector3.ZERO
	var to_target: Vector3 = _target - global_position
	to_target.y = 0.0
	if to_target.length() < ARRIVE_DISTANCE:
		if _rng.randf() < idle_chance:
			_idle_timer = _rng.randf_range(idle_time_min, idle_time_max)
		_pick_target()
		return Vector3.ZERO
	return to_target.normalized()


func _get_flee_direction() -> Vector3:
	var away: Vector3 = global_position - _flee_from
	away.y = 0.0
	if away.length_squared() < 0.01:
		away = _visual_pivot.global_basis.z  # Peligro encima: correr hacia atrás.
		away.y = 0.0
	return away.normalized()


## Huyendo contra una pared, la bordea en vez de quedarse empujándola.
func _slide_along_wall(direction: Vector3) -> Vector3:
	var normal: Vector3 = get_wall_normal()
	normal.y = 0.0
	if normal.is_zero_approx() or direction.dot(normal) >= 0.0:
		return direction
	normal = normal.normalized()
	var along: Vector3 = direction.slide(normal)
	if along.length_squared() < 0.04:
		along = normal.cross(Vector3.UP) * _avoid_sign
	# Un poco hacia la pared: así el contacto sigue y no vuelve a embestirla.
	return (along.normalized() - normal * 0.1).normalized()


func _update_stuck(delta: float, direction: Vector3, speed: float) -> void:
	if direction == Vector3.ZERO:
		_stuck_timer = 0.0
		return
	var real_velocity: Vector3 = get_real_velocity()
	real_velocity.y = 0.0
	if real_velocity.length() < speed * 0.25:
		_stuck_timer += delta
		if _stuck_timer >= stuck_time:
			_stuck_timer = 0.0
			_avoid_sign = -_avoid_sign
			_avoid_timer = avoid_time * 2.0
			if _state == State.WANDER:
				if _previous_graph_index != -1:
					_graph_index = _previous_graph_index  # Camino cortado: media vuelta.
				_pick_target()
	else:
		_stuck_timer = 0.0


func _pick_target() -> void:
	if graph != null:
		_pick_graph_target()
		return
	if waypoints.is_empty():
		_target = global_position + Vector3(_rng.randf_range(-10.0, 10.0), 0.0, _rng.randf_range(-10.0, 10.0))
		return
	var candidate: Vector3 = waypoints[_rng.randi() % waypoints.size()]
	if waypoints.size() > 1 and candidate.distance_squared_to(_target) < 0.01:
		candidate = waypoints[(waypoints.find(candidate) + 1) % waypoints.size()]
	_target = candidate


func _pick_graph_target() -> void:
	if _graph_index == -1:
		_previous_graph_index = -1
		_graph_index = graph.find_closest(global_position)
	else:
		var neighbors: PackedInt64Array = graph.get_neighbors(_graph_index)
		if neighbors.is_empty():
			return
		var pick: int = _rng.randi() % neighbors.size()
		if neighbors[pick] == _previous_graph_index:
			pick = (pick + 1) % neighbors.size()  # Solo vuelve atrás si no hay otra salida.
		_previous_graph_index = _graph_index
		_graph_index = neighbors[pick]
	_target = graph.points[_graph_index]


func _start_flee(from_position: Vector3) -> void:
	if _state == State.DEAD or _state == State.INACTIVE or _state == State.KNOCKED:
		return
	_state = State.FLEE
	_flee_from = from_position
	_flee_timer = flee_duration
	_idle_timer = 0.0


func _die(fall_push: Vector3, hit_height: float) -> void:
	_state = State.DEAD
	_fall(fall_push, hit_height)
	EventBus.crime_committed.emit(EventBus.CRIME_SEVERITY_MINOR, global_position)


func _fall(fall_push: Vector3, hit_height: float) -> void:
	velocity = Vector3.ZERO
	_collision_shape.set_deferred(&"disabled", true)
	_obstacle_ray.enabled = false
	if _humanoid != null:
		_humanoid.start_ragdoll(fall_push, hit_height)


func _knock_down(fall_push: Vector3, from_position: Vector3) -> void:
	_state = State.KNOCKED
	_knocked_timer = KNOCKED_TIME
	_flee_from = from_position
	_fall(fall_push, BUMPER_HEIGHT)


## Espera tumbado, se levanta y sale huyendo.
func _update_knocked(delta: float) -> void:
	if _humanoid != null and _humanoid.is_fallen():
		if _humanoid.is_lying():
			_knocked_timer -= delta
			if _knocked_timer <= 0.0:
				_humanoid.get_up(_visual_pivot)
		return
	_collision_shape.set_deferred(&"disabled", false)
	_obstacle_ray.enabled = true
	_state = State.WANDER
	_graph_index = -1
	_start_flee(_flee_from)


## Golpe de un vehículo: devuelve cuál (el sensor de SedanBase pasa su posición exacta) o null.
func _find_hitting_vehicle(from_position: Vector3) -> Node3D:
	for node: Node in get_tree().get_nodes_in_group(VehicleHealth.GROUP):
		var vehicle: Node3D = node as Node3D
		if vehicle != null and vehicle.global_position.is_equal_approx(from_position):
			return vehicle
	return null


## Empujón (m/s) que recibe el cuerpo físico: el coche lo lanza con su velocidad; una bala o un
## golpe, con la fuerza del daño.
func _get_fall_push(vehicle: Node3D, push: Vector3, amount: float) -> Vector3:
	var body: RigidBody3D = vehicle as RigidBody3D
	if body != null:
		var speed: Vector3 = body.linear_velocity
		speed.y = 0.0
		return (speed * RUN_OVER_CARRY + push * 0.8).limit_length(RUN_OVER_MAX_SPEED) + Vector3.UP * minf(speed.length() * 0.14, 2.2)
	return push * clampf(amount * 0.05, 1.2, 3.5)


func _randomize_look() -> void:
	# Ropa de diario: tonos apagados (los saturados se veían de juguete).
	var body_color: Color = Color.from_hsv(_rng.randf(), _rng.randf_range(0.08, 0.45), _rng.randf_range(0.22, 0.88))
	var skin_color: Color = SKIN_TONES[_rng.randi() % SKIN_TONES.size()]
	for mesh: MeshInstance3D in _body_meshes:
		mesh.set_instance_shader_parameter(COLOR_PARAMETER, body_color)
	for mesh: MeshInstance3D in _head_meshes:
		mesh.set_instance_shader_parameter(COLOR_PARAMETER, skin_color)


func _on_crime_committed(_severity: int, location: Vector3) -> void:
	_react_to_danger(location)


func _on_pedestrian_panicked(origin: Vector3) -> void:
	_react_to_danger(origin)


func _react_to_danger(origin: Vector3) -> void:
	if _state == State.DEAD or _state == State.INACTIVE:
		return
	if global_position.distance_squared_to(origin) <= panic_radius * panic_radius:
		_start_flee(origin)
