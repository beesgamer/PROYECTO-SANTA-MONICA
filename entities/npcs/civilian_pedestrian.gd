class_name CivilianPedestrian
extends CharacterBody3D
## Peatón civil: máquina de estados sin NavigationAgent.
##
##   WANDER   → camina por la red de banquetas, por su derecha; a veces se detiene unos
##              segundos. Antes de cruzar una calle mira y espera a que no venga nadie. Se abre
##              para no chocar con quien viene de frente y rodea lo que encuentra ObstacleRay.
##   WATCH    → quieto mirando algo: un choque, un cuerpo, una pelea lejana, quien lo empujó… o
##              charlando con otro peatón.
##   FLEE     → corre por las banquetas en la dirección que más lo aleja del peligro y mira
##              hacia atrás de vez en cuando. Al calmarse sigue caminando deprisa un rato.
##   COWER    → agachado cubriéndose la cabeza; cuando pasa el susto, huye.
##   HANDS_UP → manos arriba mientras le apunten; después huye.
##   DODGE    → salta a un lado para que no lo atropellen.
##   DEAD     → salud (max_health = 50) en 0: cae con física (HumanoidBody.start_ragdoll), sin colisión,
##              y emite EventBus.crime_committed(CRIME_SEVERITY_MINOR, posición).
##              PopulationManager suelta dinero (pool de PickupItem) al recibir
##              EventBus.pedestrian_hit(..., is_fatal = true) y lo recicla.
##   INACTIVE → oculto y sin física, esperando en el pool.
##   KNOCKED  → atropellado sin morir: ragdoll, se levanta del suelo y huye.
##
## Daño: take_damage_from(cantidad, origen) (balas, golpes, atropellos) o
## take_damage(cantidad). Emite pedestrian_hit y, si sobrevive, pedestrian_panicked(origen).
##
## Percepción: no escucha sucesos por su cuenta. CrowdSenses comprueba si los ve u oye y llama a
## perceive(); la respuesta depende de la distancia y del temple de cada uno (_nerve, al azar).
##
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

enum State { WANDER, FLEE, DEAD, INACTIVE, KNOCKED, WATCH, COWER, HANDS_UP, DODGE }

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
const EYE_HEIGHT: float = 1.55
## Cuánto tarda en reaccionar (s), más lo que suma la distancia (s por metro).
const REACTION_MIN: float = 0.12
const REACTION_MAX: float = 0.4
const REACTION_PER_METER: float = 0.008
## Distancias (m) a las que cada cosa ya no es para quedarse mirando.
const GUN_FEAR: float = 9.0
const SHOT_FEAR: float = 28.0
const SHOT_COWER: float = 10.0
const BLAST_COWER: float = 25.0
const FIGHT_FEAR: float = 8.0
const CRASH_FEAR: float = 6.0
## Segundos con las manos arriba desde la última vez que le apuntaron.
const SURRENDER_HOLD: float = 1.4
const FLEE_BURST: float = 0.7
const FLEE_BURST_DISTANCE: float = 5.0
const FLEE_SAFE_DISTANCE: float = 14.0
const FLEE_EXTENSIONS: int = 3
const ALERT_TIME: float = 14.0
const CROSS_TIMEOUT: float = 9.0
const CROSS_CHECK_INTERVAL: float = 0.3
## Espera (s) a partir de la cual los coches lo ven con ganas de cruzar y ceden el paso.
const CROSS_ASK_TIME: float = 1.5
const DODGE_TIME: float = 0.6
const DODGE_COOLDOWN: float = 1.4
## Desde esta velocidad (m/s) el susto del coche lo hace correr; más lento, solo protesta.
const DODGE_FLEE_SPEED: float = 9.0
const FREEZE_SPEED: float = 14.0
const FREEZE_CHANCE: float = 0.25
const CHAT_COOLDOWN: float = 50.0
const GLANCE_COOLDOWN: float = 7.0
const MAX_KNOWN_BODIES: int = 6
const SKIN_TONES: Array[Color] = [
	Color(0.96, 0.8, 0.66), Color(0.85, 0.65, 0.48), Color(0.68, 0.48, 0.33), Color(0.47, 0.32, 0.22),
]

@export_group("Movimiento")
@export var walk_speed: float = 1.4
@export var flee_speed: float = 5.2
@export var cross_speed: float = 1.75
## Paso ligero: tras un susto, o si le pitan al cruzar.
@export var alert_speed: float = 2.2
@export var dodge_speed: float = 4.6
## m/s² para alcanzar la velocidad objetivo.
@export var acceleration: float = 10.0
@export var flee_acceleration: float = 20.0
## Mayor = gira antes hacia donde camina.
@export var turn_smoothing: float = 8.0
@export var gravity: float = 18.0

@export_group("Comportamiento")
@export var max_health: float = 50.0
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
## Vista y oído (se asigna sola en CrowdSenses.setup()). Sin ella solo reacciona a los golpes.
var senses: CrowdSenses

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
## De 0 (asustadizo) a 1 (temerario).
var _nerve: float = 0.5
## Metros a la derecha de la línea de la banqueta por los que camina.
var _lane: float = 0.2
var _side_step: Vector3 = Vector3.ZERO
## Reacción decidida que aún no empieza (INACTIVE = ninguna), y su duración.
var _next_state: State = State.INACTIVE
var _next_seconds: float = 0.0
var _reaction_timer: float = 0.0
## Lo que mira y los segundos que le quedan de WATCH, COWER, HANDS_UP o DODGE.
var _focus: Vector3 = Vector3.ZERO
var _state_timer: float = 0.0
var _look_timer: float = 0.0
var _glance_timer: float = 0.0
var _look_back_timer: float = 0.0
var _alert_timer: float = 0.0
var _burst_timer: float = 0.0
var _flee_extensions: int = 0
var _is_crossing: bool = false
var _is_waiting: bool = false
var _wait_timer: float = 0.0
var _check_timer: float = 0.0
var _dodge_direction: Vector3 = Vector3.ZERO
var _dodge_timer: float = 0.0
var _dodge_flees: bool = false
var _chat_partner: CivilianPedestrian
var _chat_timer: float = 0.0
var _known_bodies: Array[Node3D] = []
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

	_update_attention(delta)
	var direction: Vector3 = Vector3.ZERO
	var speed: float = walk_speed
	var pace: float = acceleration
	match _state:
		State.WANDER:
			direction = _get_wander_direction(delta)
			if direction != Vector3.ZERO:
				direction = (direction + _side_step).normalized()
			speed = _get_walk_speed()
		State.FLEE:
			direction = _get_flee_route(delta)
			speed = flee_speed
			pace = flee_acceleration
		State.DODGE:
			direction = _dodge_direction
			speed = dodge_speed
			pace = flee_acceleration
			_update_still(delta)
		_:
			_update_still(delta)

	if direction != Vector3.ZERO and _state != State.DODGE:
		if _avoid_timer <= 0.0 and _is_path_blocked():
			_avoid_sign = _find_free_side(direction)
			_avoid_timer = avoid_time
		if _avoid_timer > 0.0:
			_avoid_timer -= delta
			direction = direction.rotated(Vector3.UP, deg_to_rad(avoid_turn_degrees) * _avoid_sign)
		if _state == State.FLEE and is_on_wall():
			direction = _slide_along_wall(direction)

	var horizontal: Vector3 = Vector3(velocity.x, 0.0, velocity.z).move_toward(direction * speed, pace * delta)
	velocity.x = horizontal.x
	velocity.z = horizontal.z
	if is_on_floor():
		velocity.y = 0.0
	else:
		velocity.y -= gravity * delta
	move_and_slide()

	if direction != Vector3.ZERO and horizontal.length_squared() > MIN_FACING_SPEED_SQUARED:
		_turn_to(horizontal, turn_smoothing, delta)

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


# --- Percepción (CrowdSenses) ----------------------------------------------------

## Se enteró de algo. `is_seen` = lo vio; si no, solo lo oyó.
func perceive(kind: CrowdSenses.Stimulus, where: Vector3, is_seen: bool) -> void:
	if not can_react():
		return
	var distance: float = global_position.distance_to(where)
	match kind:
		CrowdSenses.Stimulus.AIMED_AT:
			if _state == State.HANDS_UP:
				_focus = where
				_state_timer = SURRENDER_HOLD
			elif distance < GUN_FEAR and _nerve < 0.8:
				_react(State.HANDS_UP, where, SURRENDER_HOLD)
			else:
				_react(State.FLEE, where, flee_duration)
		CrowdSenses.Stimulus.GUN_SEEN:
			if distance < GUN_FEAR or _nerve < 0.5:
				_react(State.FLEE, where, flee_duration * 0.7)
			else:
				_react(State.WATCH, where, 3.0)
		CrowdSenses.Stimulus.GUNSHOT, CrowdSenses.Stimulus.EXPLOSION:
			var is_blast: bool = kind == CrowdSenses.Stimulus.EXPLOSION
			_alert_timer = ALERT_TIME
			if distance < (BLAST_COWER if is_blast else SHOT_COWER) and _nerve < 0.35:
				_react(State.COWER, where, _rng.randf_range(2.0, 4.5))
			elif is_seen or distance < SHOT_FEAR:
				_react(State.FLEE, where, flee_duration)
			else:
				_react(State.WATCH, where, 2.0)
		CrowdSenses.Stimulus.VIOLENCE:
			_alert_timer = ALERT_TIME
			if distance < FIGHT_FEAR or _nerve < 0.45:
				_react(State.FLEE, where, flee_duration)
			else:
				_react(State.WATCH, where, _rng.randf_range(3.0, 6.0))
		CrowdSenses.Stimulus.PANIC:
			if distance < FIGHT_FEAR or _nerve < 0.35:
				_react(State.FLEE, where, flee_duration * 0.6)
			else:
				_react(State.WATCH, where, _rng.randf_range(2.0, 4.0))
		CrowdSenses.Stimulus.CRASH:
			if distance < CRASH_FEAR:
				_react(State.FLEE, where, 2.0)
			else:
				_react(State.WATCH, where, _rng.randf_range(2.5, 6.0))
		CrowdSenses.Stimulus.BODY:
			_alert_timer = ALERT_TIME
			if _nerve < 0.4:
				_react(State.FLEE, where, 4.0)
			else:
				_react(State.WATCH, where, _rng.randf_range(4.0, 9.0))
		CrowdSenses.Stimulus.HORN, CrowdSenses.Stimulus.SIREN:
			if is_calm():
				_look_for(where + Vector3.UP, 1.6)
				if _is_crossing and distance < CRASH_FEAR * 2.0:
					_alert_timer = maxf(_alert_timer, 3.0)
		CrowdSenses.Stimulus.SHOVE:
			if is_calm():
				var push: Vector3 = global_position - where
				push.y = 0.0
				velocity += push.normalized() * knockback_speed * 0.4
				if _humanoid != null:
					_humanoid.react_to_hit(push.normalized())
				EventBus.pedestrian_shoved.emit(self)
				_react(State.WATCH, where, 1.8, 0.0)


## Un coche se le viene encima: salta hacia `away`. `speed` = la del coche (m/s).
func dodge(away: Vector3, from_position: Vector3, speed: float) -> void:
	if _dodge_timer > 0.0 or _state == State.DODGE or not can_react():
		return
	_dodge_timer = DODGE_COOLDOWN
	_look_for(from_position + Vector3.UP, 2.0)
	if speed > FREEZE_SPEED and _rng.randf() < FREEZE_CHANCE:
		return  # Se queda helado.
	_dodge_direction = away
	if test_move(global_transform.translated(Vector3.UP * 0.2), away * 1.2):
		_dodge_direction = -away
	_dodge_flees = _state == State.FLEE or speed > DODGE_FLEE_SPEED
	_set_state(State.DODGE, from_position, DODGE_TIME)


## Vivo, en pie y en el mundo: puede ver, oír y hacer algo.
func can_react() -> bool:
	return _state != State.DEAD and _state != State.INACTIVE and _state != State.KNOCKED


## Sin sustos: paseando o charlando.
func is_calm() -> bool:
	return _next_state == State.INACTIVE and (_state == State.WANDER or is_chatting())


func is_surrendering() -> bool:
	return _state == State.HANDS_UP


## Está (o quiere estar) en la calzada: los conductores comprueban si les estorba.
func is_on_road() -> bool:
	if _state == State.INACTIVE:
		return false
	if _state != State.WANDER and _state != State.WATCH:
		return true
	return _is_crossing and (not _is_waiting or _wait_timer > CROSS_ASK_TIME)


## Velocidad con la que los conductores calculan por dónde va a pasar.
func get_planned_velocity() -> Vector3:
	if _state == State.WANDER and _is_waiting:
		return global_position.direction_to(_target) * cross_speed
	return Vector3.ZERO if is_dead() or _state == State.KNOCKED else velocity


func get_facing() -> Vector3:
	return -_visual_pivot.global_basis.z


func is_chatting() -> bool:
	return _state == State.WATCH and _chat_partner != null


func wants_chat() -> bool:
	return _state == State.WANDER and _next_state == State.INACTIVE and not _is_crossing and _chat_timer <= 0.0 and _alert_timer <= 0.0


func start_chat(partner: CivilianPedestrian, seconds: float) -> void:
	_set_state(State.WATCH, partner.global_position, seconds)
	_chat_partner = partner
	_chat_timer = CHAT_COOLDOWN + seconds


## Mira de reojo a quien pasa, sin detenerse.
func glance_at(point: Vector3) -> void:
	if _glance_timer > 0.0 or _look_timer > 0.0:
		return
	_glance_timer = GLANCE_COOLDOWN * _rng.randf_range(0.6, 1.6)
	_look_for(point, _rng.randf_range(0.8, 1.6))


## true la primera vez que se entera de este cuerpo.
func discover(body: Node3D) -> bool:
	if _known_bodies.has(body):
		return false
	if _known_bodies.size() >= MAX_KNOWN_BODIES:
		_known_bodies.pop_front()
	_known_bodies.append(body)
	return true


## Se aparta hacia aquí (vector horizontal) para no chocar con alguien.
func set_side_step(offset: Vector3) -> void:
	_side_step = offset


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
	_set_state(State.WANDER, world_position, 0.0)
	_health = max_health
	_flee_timer = 0.0
	_idle_timer = 0.0
	_nerve = _rng.randf()
	_lane = _rng.randf_range(0.08, 0.32)
	_alert_timer = 0.0
	_look_timer = 0.0
	_dodge_timer = 0.0
	_chat_timer = _rng.randf_range(0.0, CHAT_COOLDOWN)
	_side_step = Vector3.ZERO
	_known_bodies.clear()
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
	_set_state(State.INACTIVE, global_position, 0.0)
	velocity = Vector3.ZERO
	visible = false
	if _humanoid != null:
		_humanoid.revive()
	_collision_shape.set_deferred(&"disabled", true)
	_obstacle_ray.enabled = false
	set_physics_process(false)


# --- Reacciones --------------------------------------------------------------------

## Cambia de estado dejando limpio lo del anterior.
func _set_state(state: State, focus: Vector3, seconds: float) -> void:
	_state = state
	_focus = focus
	_state_timer = seconds
	_next_state = State.INACTIVE
	_chat_partner = null
	if _humanoid == null:
		return
	var gesture: HumanoidBody.Gesture = HumanoidBody.Gesture.NONE
	if state == State.COWER:
		gesture = HumanoidBody.Gesture.COWER
	elif state == State.HANDS_UP:
		gesture = HumanoidBody.Gesture.HANDS_UP
	_humanoid.set_gesture(gesture)


## Decide pasar a `state`; tarda un instante en hacerlo (`delay`, o -1 = lo normal). Un susto mayor
## no se interrumpe con uno menor.
func _react(state: State, where: Vector3, seconds: float, delay: float = -1.0) -> void:
	_look_for(where + Vector3.UP, maxf(seconds, 1.0))
	if _state == State.FLEE:
		if state != State.WATCH and global_position.distance_squared_to(where) < global_position.distance_squared_to(_flee_from):
			_flee_from = where
		if state != State.WATCH:
			_flee_timer = maxf(_flee_timer, seconds)
		return
	if _state == State.COWER and state != State.WATCH:
		_state_timer = maxf(_state_timer, 1.5)
		return
	if _state == State.HANDS_UP and state != State.FLEE:
		return
	if state == State.WATCH and (_state == State.COWER or _state == State.DODGE or _next_state != State.INACTIVE):
		return
	if _next_state == State.INACTIVE or _next_state == State.WATCH:
		_reaction_timer = delay
		if delay < 0.0:
			_reaction_timer = _rng.randf_range(REACTION_MIN, REACTION_MAX) + global_position.distance_to(where) * REACTION_PER_METER
	_next_state = state
	_next_seconds = seconds
	_flee_from = where


## Reacción pendiente, mirada y relojes.
func _update_attention(delta: float) -> void:
	_alert_timer = maxf(_alert_timer - delta, 0.0)
	_chat_timer = maxf(_chat_timer - delta, 0.0)
	_dodge_timer = maxf(_dodge_timer - delta, 0.0)
	_glance_timer = maxf(_glance_timer - delta, 0.0)
	if _look_timer > 0.0:
		_look_timer -= delta
		if _look_timer <= 0.0 and _humanoid != null:
			_humanoid.clear_look()
	if _next_state == State.INACTIVE or _state == State.DODGE:
		return
	_reaction_timer -= delta
	if _reaction_timer > 0.0:
		return
	if _next_state == State.FLEE:
		_start_flee(_flee_from, _next_seconds)
	else:
		_set_state(_next_state, _flee_from, _next_seconds)


func _look_for(point: Vector3, seconds: float) -> void:
	_look_timer = seconds
	if _humanoid != null:
		_humanoid.look_at_point(point)


## Quieto (WATCH, COWER, HANDS_UP) o saltando (DODGE): se vuelve hacia lo que mira y espera.
func _update_still(delta: float) -> void:
	if _state != State.DODGE:
		_turn_to(_focus - global_position, turn_smoothing * 0.5, delta)
	if _chat_partner != null:
		if _chat_partner.is_chatting():
			_look_for(_chat_partner.global_position + Vector3.UP * EYE_HEIGHT, 0.5)
		else:
			_state_timer = minf(_state_timer, 0.4)
	_state_timer -= delta
	if _state_timer > 0.0:
		return
	if _state == State.COWER or _state == State.HANDS_UP or (_state == State.DODGE and _dodge_flees):
		_start_flee(_focus, flee_duration * (0.5 if _state == State.DODGE else 1.0))
	elif _state == State.DODGE:
		_set_state(State.WATCH, _focus, 2.0)
		_graph_index = -1  # Ya no está donde estaba: retoma la banqueta más cercana.
	else:
		_resume_walk()


func _resume_walk() -> void:
	_set_state(State.WANDER, global_position, 0.0)
	if _graph_index == -1:
		_pick_target()


func _turn_to(direction: Vector3, smoothing: float, delta: float) -> void:
	if Vector2(direction.x, direction.z).length_squared() < 0.01:
		return
	_visual_pivot.rotation.y = lerp_angle(_visual_pivot.rotation.y, atan2(-direction.x, -direction.z), 1.0 - exp(-smoothing * delta))


# --- Caminar -------------------------------------------------------------------------

func _get_walk_speed() -> float:
	if _alert_timer > 0.0:
		return alert_speed
	return cross_speed if _is_crossing else walk_speed


## Algo fijo delante. A las personas las esquiva con _side_step.
func _is_path_blocked() -> bool:
	return _obstacle_ray.is_colliding() and not (_obstacle_ray.get_collider() is CharacterBody3D)


## Lado (1 = izquierda, -1 = derecha) por el que hay más sitio para rodear un obstáculo.
func _find_free_side(direction: Vector3) -> float:
	var space: PhysicsDirectSpaceState3D = get_world_3d().direct_space_state
	var from: Vector3 = _obstacle_ray.global_position
	var room: PackedFloat32Array = PackedFloat32Array([0.0, 0.0])
	for index: int in 2:
		var side: float = 1.0 if index == 0 else -1.0
		var to: Vector3 = from + direction.rotated(Vector3.UP, deg_to_rad(avoid_turn_degrees) * side) * 2.0
		var hit: Dictionary = space.intersect_ray(PhysicsRayQueryParameters3D.create(from, to, _obstacle_ray.collision_mask, [get_rid()]))
		room[index] = 2.0 if hit.is_empty() else from.distance_to(hit["position"] as Vector3)
	if is_equal_approx(room[0], room[1]):
		return -1.0
	return 1.0 if room[0] > room[1] else -1.0


## En la orilla de la calle: mira a los lados y no baja hasta tener paso.
func _update_crossing(delta: float) -> void:
	_wait_timer += delta
	_check_timer -= delta
	if _check_timer > 0.0:
		return
	_check_timer = CROSS_CHECK_INTERVAL
	var vehicle: Node3D = senses.find_oncoming(global_position, _target)
	var along: Vector3 = global_position.direction_to(_target)
	if vehicle != null:
		_look_for(vehicle.global_position + Vector3.UP, 0.6)
	else:
		var side: float = 1.0 if _wait_timer < CROSS_CHECK_INTERVAL * 2.0 else -1.0
		_look_for(global_position + Vector3.UP * EYE_HEIGHT + along.cross(Vector3.UP) * -8.0 * side + along * 4.0, 0.6)
		if _wait_timer > CROSS_CHECK_INTERVAL * 3.0:
			_is_waiting = false
	if _wait_timer > CROSS_TIMEOUT and _is_waiting and _previous_graph_index != -1:
		# No hay manera: se va por donde vino.
		var here: int = _previous_graph_index
		_previous_graph_index = _graph_index
		_graph_index = here
		_is_crossing = false
		_pick_target()


func _get_wander_direction(delta: float) -> Vector3:
	if _idle_timer > 0.0:
		_idle_timer -= delta
		return Vector3.ZERO
	var to_target: Vector3 = _target - global_position
	to_target.y = 0.0
	if to_target.length() < ARRIVE_DISTANCE:
		var was_crossing: bool = _is_crossing
		_pick_target()
		if was_crossing and _is_crossing:
			_is_waiting = false  # A media calle no se espera.
		elif _rng.randf() < idle_chance and _alert_timer <= 0.0:
			_idle_timer = _rng.randf_range(idle_time_min, idle_time_max)
		return Vector3.ZERO
	if _is_waiting:
		_update_crossing(delta)
		if _is_waiting:
			return Vector3.ZERO
	return to_target.normalized()


## Huida: un arranque en línea recta si el peligro está encima y después por la red de banquetas.
func _get_flee_route(delta: float) -> Vector3:
	_flee_timer -= delta
	if _flee_timer <= 0.0:
		if _flee_extensions > 0 and global_position.distance_to(_flee_from) < FLEE_SAFE_DISTANCE:
			_flee_extensions -= 1
			_flee_timer = 2.0
		else:
			_alert_timer = ALERT_TIME
			_resume_walk()
			return Vector3.ZERO
	_look_back_timer -= delta
	if _look_back_timer <= 0.0:
		_look_back_timer = _rng.randf_range(1.8, 3.6)
		_look_for(_flee_from + Vector3.UP, 0.7)
	_burst_timer -= delta
	if graph == null or graph.points.is_empty() or _burst_timer > 0.0:
		return _get_flee_direction()
	if _graph_index == -1:
		_graph_index = _find_flee_start()
		_target = graph.points[_graph_index]
	var to_target: Vector3 = _target - global_position
	to_target.y = 0.0
	if to_target.length() < ARRIVE_DISTANCE:
		var next: int = _find_flee_step(graph.get_neighbors(_graph_index))
		_previous_graph_index = _graph_index
		_graph_index = next
		_target = graph.points[next]
		to_target = _target - global_position
		to_target.y = 0.0
	return to_target.normalized()


## De los puntos cercanos, el que más aleja del peligro sin pasar a su lado.
func _find_flee_start() -> int:
	var closest: int = graph.find_closest(global_position)
	var candidates: PackedInt64Array = graph.get_neighbors(closest)
	candidates.append(closest)
	var to_danger: Vector3 = global_position.direction_to(_flee_from)
	var best: int = closest
	var best_score: float = -INF
	for index: int in candidates:
		var point: Vector3 = graph.points[index]
		var score: float = point.distance_to(_flee_from) - 0.6 * point.distance_to(global_position)
		if global_position.direction_to(point).dot(to_danger) > 0.3:
			score -= 12.0
		if score > best_score:
			best_score = score
			best = index
	_previous_graph_index = -1
	return best


func _find_flee_step(neighbors: PackedInt64Array) -> int:
	var best: int = _graph_index
	var best_score: float = -INF
	for index: int in neighbors:
		var score: float = graph.points[index].distance_to(_flee_from) + _rng.randf() * 3.0
		if index == _previous_graph_index:
			score -= 20.0
		if score > best_score:
			best_score = score
			best = index
	return best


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
			elif _state == State.FLEE:
				_graph_index = -1
				_burst_timer = avoid_time * 2.0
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
	_is_crossing = senses != null and senses.is_crossing(_previous_graph_index, _graph_index)
	_is_waiting = _is_crossing
	_wait_timer = 0.0
	_check_timer = 0.0
	if _previous_graph_index != -1:
		# Cada uno por su derecha: los que vienen de frente no chocan.
		var along: Vector3 = graph.points[_previous_graph_index].direction_to(_target)
		_target += Vector3(-along.z, 0.0, along.x).normalized() * _lane


func _start_flee(from_position: Vector3, seconds: float = flee_duration) -> void:
	if not can_react():
		return
	_set_state(State.FLEE, from_position, 0.0)
	_flee_from = from_position
	_flee_timer = seconds
	_flee_extensions = FLEE_EXTENSIONS
	_burst_timer = FLEE_BURST if global_position.distance_to(from_position) < FLEE_BURST_DISTANCE else 0.0
	_look_back_timer = _rng.randf_range(1.0, 2.5)
	_graph_index = -1
	_is_crossing = false
	_is_waiting = false
	_idle_timer = 0.0


func _die(fall_push: Vector3, hit_height: float) -> void:
	_set_state(State.DEAD, global_position, 0.0)
	_fall(fall_push, hit_height)
	EventBus.crime_committed.emit(EventBus.CRIME_SEVERITY_MINOR, global_position)


func _fall(fall_push: Vector3, hit_height: float) -> void:
	velocity = Vector3.ZERO
	_collision_shape.set_deferred(&"disabled", true)
	_obstacle_ray.enabled = false
	if _humanoid != null:
		_humanoid.start_ragdoll(fall_push, hit_height)


func _knock_down(fall_push: Vector3, from_position: Vector3) -> void:
	_set_state(State.KNOCKED, from_position, 0.0)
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
