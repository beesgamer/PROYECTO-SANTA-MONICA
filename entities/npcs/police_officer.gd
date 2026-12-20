class_name PoliceOfficer
extends CharacterBody3D
## Oficial de policía a pie (Sprint 6). Vive en un pool fijo de PopulationManager
## (2 por patrulla) y lo despliega/recoge su PoliceCar: cero instantiate() o
## queue_free() durante la partida.
##
## Estados:
##   IN_VEHICLE  → dentro de la patrulla: oculto, sin colisión y sin
##                 _physics_process (0 CPU).
##   COMBAT_FOOT → aparece junto a la puerta (deploy_at()). Mira siempre al
##                 jugador (a pie o en su coche) y mantiene una distancia táctica
##                 entre min_combat_distance y max_combat_distance: se acerca si
##                 estás lejos, retrocede si estás encima y entre medias te rodea
##                 de lado (cambia de sentido cada pocos segundos o si se atasca).
##                 Si el jugador está casi quieto, a pie o en su coche, va hacia él
##                 (sin dispararle si no ha disparado hace poco). A menos de
##                 arrest_distance, de frente y sin nada en medio, emite
##                 EventBus.officer_arrest_contact: GameManager lo arresta si dura.
##                 Cada fire_interval_min..max s comprueba con LineOfSightRay (a la
##                 altura del pecho) si tiene tiro limpio y dispara una ráfaga de
##                 burst_count balas. Cada bala es una consulta de rayo con
##                 dispersión (crece con la distancia y con la velocidad del
##                 jugador: moverse ayuda a esquivar). Si acierta: a pie,
##                 GameManager.take_damage(bullet_damage); en coche, el coche
##                 absorbe parte (vehicle_damage_scale) y recibe un impulso.
##                 El trazador es un único MeshInstance3D reutilizado.
##                 Con línea de visión emite EventBus.police_sighting (mantiene la
##                 búsqueda igual que las patrullas).
##   DEAD        → health llega a 0: cae, desactiva su colisión, emite
##                 EventBus.police_officer_down (su patrulla deja de contar con
##                 él; PopulationManager suelta un pickup) y crime_committed grave
##                 (mantiene activo el nivel de búsqueda).
##   KNOCKED     → atropellado sin morir: ragdoll, se levanta y vuelve a COMBAT_FOOT.
## restore() lo devuelve vivo y con salud completa a IN_VEHICLE (fin de la búsqueda).
## Pool (Sprint 7): un oficial está asignado a una patrulla (assign_vehicle) o
## libre (release_vehicle). PopulationManager recicla a los abatidos que llevan
## más de RECYCLE_DEAD_TIME s en el suelo (get_seconds_dead()) fuera de vista.
##
## Daño recibido: take_damage_from(amount, from_position) / take_damage(amount)
## (balas, golpes y atropellos del jugador).
## Impacto: igual que los peatones, retrocede en la dirección del golpe (si muere o lo
## atropellan, cae con física: HumanoidBody.start_ragdoll) y destella (HitFlash): blanco si sobrevive, rojo si muere.
## Capas: collision_layer = PEDESTRIANS (lo alcanzan balas, golpes y el sensor de
## atropello; las patrullas no chocan con él); collision_mask = WORLD | VEHICLES.
##
## Nodos requeridos (definidos en res://entities/npcs/police_officer.tscn):
##   PoliceOfficer (CharacterBody3D)
##   ├── CollisionShape3D (CapsuleShape3D)
##   ├── VisualPivot (Node3D)              ← gira hacia el jugador y cae al morir
##   │   ├── ArtRoot (Node3D)              ← arte sustituible (docs/ART_PIPELINE.md)
##   │   └── WeaponSocket (Marker3D) → GunMesh (MeshInstance3D), Muzzle (Marker3D)
##   ├── LineOfSightRay (RayCast3D, a la altura del pecho)
##   └── Tracer (MeshInstance3D, top_level, oculto)

enum State { IN_VEHICLE, COMBAT_FOOT, DEAD, KNOCKED }

## Grupo de enemigos que la ayuda de apuntado del jugador puede fijar.
const HOSTILE_GROUP: StringName = &"hostiles"
const CHEST_HEIGHT: float = 1.3
const TARGET_CHEST_HEIGHT: float = 1.0
const TRACER_TIME: float = 0.04
## La malla de la escena es ancha: se adelgaza para que no parezca un láser.
const TRACER_THINNESS: float = 0.45
const BURST_GAP: float = 0.12
## Altura (m) del golpe en el cuerpo físico: defensa de un coche o pecho.
const BUMPER_HEIGHT: float = 0.5
const CHEST_HIT_HEIGHT: float = 1.25
const RUN_OVER_CARRY: float = 0.85
const RUN_OVER_MAX_SPEED: float = 14.0
## Segundos tumbado antes de levantarse.
const KNOCKED_TIME: float = 0.7
## Media anchura y media longitud (m) de un coche: la distancia de arresto a un jugador
## que conduce se mide hasta la carrocería, no hasta el centro.
const VEHICLE_HALF_EXTENTS: Vector2 = Vector2(0.95, 2.15)
## Coseno del ángulo máximo entre el frente del oficial y el jugador para arrestar.
const ARREST_FACING_DOT: float = 0.7
## Sin disparos del jugador durante estos segundos y a menos de esta distancia, los
## oficiales bajan el arma mientras van a detenerlo.
const SURRENDER_TIME: float = 2.5
const SURRENDER_DISTANCE: float = 12.0
const AGGRESSIVE_FIRE_INTERVAL_SCALE: float = 0.6
const TARGET_SPEED_SMOOTHING: float = 8.0
const SIGHT_INTERVAL: float = 0.25
## Segundos que sigue al jugador de memoria tras perderlo de vista, y a qué distancia (m) del
## último sitio donde se le vio se para a buscar.
const TRACK_MEMORY: float = 1.0
const SEARCH_DISTANCE: float = 2.5
const ROUTE_INTERVAL: float = 0.5
const ROUTE_LOOK_AHEAD: float = 6.0
const HEARING_DISTANCE: float = 45.0
const STUCK_SPEED_RATIO: float = 0.25
const STUCK_TIME: float = 0.6
const VEHICLE_HIT_IMPULSE: float = 120.0

@export var max_health: float = 60.0
@export var run_speed: float = 3.6
@export var strafe_speed: float = 1.8
@export var acceleration: float = 18.0
@export var gravity: float = 20.0
@export var turn_smoothing: float = 14.0

@export_group("Impacto")
## Velocidad (m/s) del empujón al recibir daño y sobrevivir.
@export var knockback_speed: float = 4.0

@export_group("Combate")
@export var min_combat_distance: float = 8.0
@export var max_combat_distance: float = 16.0
@export var fire_interval_min: float = 1.4
@export var fire_interval_max: float = 2.0
@export var burst_count: int = 2
@export var bullet_damage: float = 8.0
## Fracción del daño que llega al jugador si está dentro de un coche.
@export var vehicle_damage_scale: float = 0.5
@export var max_shoot_range: float = 40.0
## Dispersión (m de desvío en el blanco): base + por metro de distancia + por m/s del jugador.
@export var spread_base: float = 0.6
@export var spread_per_meter: float = 0.035
@export var spread_per_target_speed: float = 0.12
@export var sight_range: float = 35.0
## Por debajo de esta velocidad (m/s) a pie o en coche, los oficiales van a arrestarlo.
@export var arrest_approach_speed: float = 1.5
@export var arrest_vehicle_max_speed: float = 1.0
## Distancia máxima (m) para arrestar.
@export var arrest_distance: float = 1.3

var _state: State = State.IN_VEHICLE
var _health: float = 60.0
var _player: Node3D
var _target: Node3D
var _vehicle: Node3D
var _target_velocity: Vector3 = Vector3.ZERO
var _target_speed: float = 0.0
var _last_target_position: Vector3 = Vector3.ZERO
var _fire_timer: float = 0.0
var _burst_left: int = 0
var _burst_timer: float = 0.0
var _tracer_timer: float = 0.0
var _sight_timer: float = 0.0
var _strafe_sign: float = 1.0
## Red de banquetas para rodear manzanas (null = en línea recta).
var _graph: WaypointGraph
## Dónde se vio (o se oyó disparar) al jugador por última vez y hace cuánto.
var _last_seen: Vector3 = Vector3.ZERO
var _blind_time: float = 0.0
var _route_point: Vector3 = Vector3.ZERO
var _route_timer: float = 0.0
var _search_yaw: float = 0.0
var _strafe_timer: float = 0.0
var _stuck_timer: float = 0.0
var _knocked_timer: float = 0.0
var _humanoid: HumanoidBody
var _hit_flash: HitFlash
var _is_aggressive: bool = false
var _died_msec: int = 0
var _bullet_query: PhysicsRayQueryParameters3D
var _rng: RandomNumberGenerator = RandomNumberGenerator.new()

@onready var _collision_shape: CollisionShape3D = $CollisionShape3D
@onready var _visual_pivot: Node3D = $VisualPivot
@onready var _art_root: Node3D = $VisualPivot/ArtRoot
@onready var _muzzle: Marker3D = $VisualPivot/WeaponSocket/Muzzle
@onready var _gun_mesh: MeshInstance3D = $VisualPivot/WeaponSocket/GunMesh
@onready var _line_of_sight_ray: RayCast3D = $LineOfSightRay
@onready var _tracer: MeshInstance3D = $Tracer


func _ready() -> void:
	add_to_group(HOSTILE_GROUP)
	_rng.randomize()
	add_to_group(GameManager.WITNESS_GROUP)
	_hit_flash = HitFlash.new(_art_root)
	for body: Node in _art_root.find_children("*", "HumanoidBody", true, false):
		_humanoid = body as HumanoidBody
	# Pistola de servicio (modelo compartido; HumanoidBody la pone en las manos).
	var pistol: ArrayMesh = GunModels.get_mesh(GunModels.Model.PISTOL)
	_gun_mesh.mesh = pistol
	_muzzle.position = pistol.get_meta(GunModels.MUZZLE_META) as Vector3
	collision_layer = PhysicsLayers.PEDESTRIANS
	collision_mask = PhysicsLayers.WORLD | PhysicsLayers.VEHICLES
	_line_of_sight_ray.collision_mask = PhysicsLayers.WORLD | PhysicsLayers.VEHICLES
	_line_of_sight_ray.add_exception(self)
	_line_of_sight_ray.position = Vector3(0.0, CHEST_HEIGHT, 0.0)
	_tracer.top_level = true
	_tracer.visible = false
	_bullet_query = PhysicsRayQueryParameters3D.new()
	_bullet_query.collision_mask = PhysicsLayers.WORLD | PhysicsLayers.VEHICLES
	_update_bullet_exclusions()
	_health = max_health
	EventBus.player_entered_vehicle.connect(_on_player_entered_vehicle)
	EventBus.player_exited_vehicle.connect(_on_player_exited_vehicle)
	EventBus.police_sighting.connect(_on_police_sighting)
	EventBus.weapon_fired.connect(_on_weapon_fired)
	_store()
	ArtUtils.set_dynamic_gi(self)


## Lo llama PopulationManager una vez al crear el pool.
func setup(player: Node3D, graph: WaypointGraph = null) -> void:
	_player = player
	_graph = graph
	_set_target(player)


## Lo llama su PoliceCar: el rayo de visión y las balas ignoran la propia patrulla
## (los oficiales disparan por encima del capó en vez de quedarse sin tiro).
func assign_vehicle(vehicle: CollisionObject3D) -> void:
	if vehicle == _vehicle:
		return
	release_vehicle()
	_vehicle = vehicle
	_line_of_sight_ray.add_exception(vehicle)
	_update_bullet_exclusions()


## Deja de pertenecer a su patrulla (queda libre en el pool).
func release_vehicle() -> void:
	var previous: CollisionObject3D = _vehicle as CollisionObject3D
	if previous != null:
		_line_of_sight_ray.remove_exception(previous)
	_vehicle = null
	_update_bullet_exclusions()


## Patrulla a la que está asignado (null = libre en el pool).
func get_vehicle() -> Node3D:
	return _vehicle


## Segundos desde que cayó (0 si está vivo). Tiempo real, como el resto del pool.
func get_seconds_dead() -> float:
	if _state != State.DEAD:
		return 0.0
	return float(Time.get_ticks_msec() - _died_msec) / 1000.0


func _physics_process(delta: float) -> void:
	_update_tracer(delta)
	_hit_flash.update(delta)
	if _state == State.DEAD:
		if _tracer_timer <= 0.0 and not _hit_flash.is_active():
			set_physics_process(false)  # El cuerpo lo lleva HumanoidBody.
		return
	if _state == State.KNOCKED:
		_update_knocked(delta)
		return
	_track_target(delta)
	if _target == null:
		return

	_blind_time += delta
	if _blind_time > TRACK_MEMORY:
		_search(delta)
		return
	_last_seen = _target.global_position
	var to_target: Vector3 = _last_seen - global_position
	to_target.y = 0.0
	var distance: float = to_target.length()
	var toward: Vector3 = to_target / distance if distance > 0.01 else -_visual_pivot.global_basis.z
	_update_movement(delta, toward, distance)

	var facing_yaw: float = atan2(-toward.x, -toward.z)
	_visual_pivot.rotation.y = lerp_angle(_visual_pivot.rotation.y, facing_yaw, 1.0 - exp(-turn_smoothing * delta))

	_update_sight(delta, distance)
	_update_shooting(delta, distance)
	_check_arrest(toward)


# --- API para PoliceCar y PopulationManager ------------------------------------

## Baja de la patrulla en `world_position` mirando hacia `facing` (global).
func deploy_at(world_position: Vector3, facing: Vector3) -> void:
	if _state == State.DEAD:
		return
	_state = State.COMBAT_FOOT
	global_position = world_position
	velocity = Vector3.ZERO
	_visual_pivot.position = Vector3.ZERO
	_visual_pivot.rotation = Vector3(0.0, atan2(-facing.x, -facing.z), 0.0)
	_fire_timer = _rng.randf_range(0.6, fire_interval_min)  # Primer disparo algo antes.
	_burst_left = 0
	_strafe_sign = 1.0 if _rng.randf() < 0.5 else -1.0
	_strafe_timer = _rng.randf_range(2.0, 4.0)
	_stuck_timer = 0.0
	_sight_timer = 0.0
	_blind_time = 0.0
	if _target != null:
		_last_target_position = _target.global_position
		_last_seen = _last_target_position
	_collision_shape.set_deferred(&"disabled", false)
	_line_of_sight_ray.enabled = true
	visible = true
	set_physics_process(true)


## Vuelve a la patrulla (IN_VEHICLE). Si está muerto se queda tumbado salvo que
## restore() lo reviva.
func return_to_vehicle() -> void:
	if _state == State.DEAD:
		return
	_store()


## Lo devuelve al pool vivo, con salud completa, oculto y sin colisión (dentro
## de la patrulla): el reseteo que se hace antes de reasignarlo.
func restore() -> void:
	_health = max_health
	_died_msec = 0
	_store()


func take_damage_from(amount: float, from_position: Vector3) -> void:
	if amount <= 0.0 or (_state != State.COMBAT_FOOT and _state != State.KNOCKED):
		return
	_health = maxf(_health - amount, 0.0)
	var is_fatal: bool = _health <= 0.0
	_hit_flash.start(is_fatal)
	var push: Vector3 = global_position - from_position
	push.y = 0.0
	push = push.normalized()
	var vehicle: Node3D = _find_hitting_vehicle(from_position)
	if is_fatal:
		_die(_get_fall_push(vehicle, push, amount), BUMPER_HEIGHT if vehicle != null else CHEST_HIT_HEIGHT)
	elif _state == State.KNOCKED:
		return
	else:
		if vehicle != null:
			_state = State.KNOCKED
			_knocked_timer = KNOCKED_TIME
			_burst_left = 0
			_fall(_get_fall_push(vehicle, push, amount), BUMPER_HEIGHT)
		else:
			velocity += push * knockback_speed
			if _humanoid != null:
				_humanoid.react_to_hit(push)
		# Agredir a un policía mantiene la búsqueda (reinicia la evasión).
		EventBus.crime_committed.emit(EventBus.CRIME_SEVERITY_MINOR, global_position)


func take_damage(amount: float) -> void:
	take_damage_from(amount, global_position - _visual_pivot.global_basis.z)


func get_state() -> State:
	return _state


func get_health() -> float:
	return _health


func is_alive() -> bool:
	return _state != State.DEAD


func is_deployed() -> bool:
	return _state == State.COMBAT_FOOT or _state == State.KNOCKED


## Interfaz del grupo HOSTILE_GROUP: true si la ayuda de apuntado puede fijarlo.
func is_targetable() -> bool:
	return _state == State.COMBAT_FOOT


## Testigo (GameManager.WITNESS_GROUP): de servicio en la calle.
func can_witness() -> bool:
	return _state == State.COMBAT_FOOT


## Con 2 estrellas dispara más a menudo y ráfagas más largas.
func set_aggressive(is_aggressive: bool) -> void:
	_is_aggressive = is_aggressive


func is_dead() -> bool:
	return _state == State.DEAD


func is_in_vehicle() -> bool:
	return _state == State.IN_VEHICLE


# --- Movimiento táctico --------------------------------------------------------

func _update_movement(delta: float, toward: Vector3, distance: float) -> void:
	var direction: Vector3 = Vector3.ZERO
	var speed: float = run_speed
	var near_limit: float = min_combat_distance
	var far_limit: float = max_combat_distance
	if _is_target_arrestable():
		near_limit = 0.0
		far_limit = 0.0
		distance = maxf(_get_reach_distance() - arrest_distance * 0.75, 0.0)
		if distance <= 0.0:
			direction = Vector3.ZERO
			speed = 0.0
			near_limit = -1.0
	if distance > far_limit:
		direction = toward
	elif distance < near_limit:
		direction = -toward
	elif near_limit >= 0.0:
		# Dentro de la banda táctica: rodea al jugador de lado.
		_strafe_timer -= delta
		if _strafe_timer <= 0.0:
			_strafe_timer = _rng.randf_range(2.0, 4.0)
			_strafe_sign = -_strafe_sign
		direction = toward.cross(Vector3.UP) * _strafe_sign
		speed = strafe_speed
	# No corre mientras dispara: se planta para la ráfaga.
	if _burst_left > 0:
		direction = Vector3.ZERO

	_move(delta, direction, speed)


## Nadie ve al jugador: va adonde se le vio por última vez y allí mira alrededor.
func _search(delta: float) -> void:
	_burst_left = 0
	var offset: Vector3 = _last_seen - global_position
	offset.y = 0.0
	var direction: Vector3 = Vector3.ZERO
	if offset.length() > SEARCH_DISTANCE:
		_route_timer -= delta
		if _route_timer <= 0.0:
			_route_timer = ROUTE_INTERVAL
			_route_point = _last_seen
			if _graph != null and offset.length() > ROUTE_LOOK_AHEAD * 1.5:
				_route_point = _graph.get_steering_point(global_position, _last_seen, ROUTE_LOOK_AHEAD)
		direction = _route_point - global_position
		direction.y = 0.0
		direction = direction.normalized()
		_search_yaw = atan2(-direction.x, -direction.z)
	else:
		_strafe_timer -= delta
		if _strafe_timer <= 0.0:
			_strafe_timer = _rng.randf_range(0.9, 1.8)
			_search_yaw += _rng.randf_range(0.8, 2.2) * _strafe_sign
	_move(delta, direction, run_speed)
	_visual_pivot.rotation.y = lerp_angle(_visual_pivot.rotation.y, _search_yaw, 1.0 - exp(-turn_smoothing * 0.5 * delta))
	_update_sight(delta, global_position.distance_to(_target.global_position))


func _move(delta: float, direction: Vector3, speed: float) -> void:
	var horizontal: Vector3 = Vector3(velocity.x, 0.0, velocity.z).move_toward(direction * speed, acceleration * delta)
	velocity.x = horizontal.x
	velocity.z = horizontal.z
	velocity.y = -0.5 if is_on_floor() else velocity.y - gravity * delta
	move_and_slide()

	# Atascado contra algo: cambia el sentido del rodeo.
	if direction != Vector3.ZERO:
		var real_velocity: Vector3 = get_real_velocity()
		real_velocity.y = 0.0
		if real_velocity.length() < speed * STUCK_SPEED_RATIO:
			_stuck_timer += delta
			if _stuck_timer >= STUCK_TIME:
				_stuck_timer = 0.0
				_strafe_sign = -_strafe_sign
				_strafe_timer = _rng.randf_range(2.0, 4.0)
		else:
			_stuck_timer = 0.0


# --- Arresto -------------------------------------------------------------------

## Jugador casi quieto: a pie, o dentro de un coche detenido.
func _is_target_arrestable() -> bool:
	return _target_speed < (arrest_approach_speed if _target == _player else arrest_vehicle_max_speed)


## Metros hasta el jugador o hasta la carrocería de su coche.
func _get_reach_distance() -> float:
	if _target == _player:
		var offset: Vector3 = _target.global_position - global_position
		return Vector2(offset.x, offset.z).length()
	var local: Vector3 = _target.to_local(global_position)
	var outside: Vector2 = Vector2(absf(local.x), absf(local.z)) - VEHICLE_HALF_EXTENTS
	return outside.max(Vector2.ZERO).length()


## Arresto justo: pegado al jugador, mirándolo y sin nada en medio. En coche, además,
## tiene que estar detenido.
func _check_arrest(toward: Vector3) -> void:
	if _target != _player and _target_speed >= arrest_vehicle_max_speed:
		return
	if _get_reach_distance() > arrest_distance:
		return
	if (-_visual_pivot.global_basis.z).dot(toward) >= ARREST_FACING_DOT and _has_clear_shot():
		EventBus.officer_arrest_contact.emit()


## true si el jugador parece rendirse: quieto, cerca y sin disparar hace un rato.
func _is_target_surrendering(distance: float) -> bool:
	return (
		distance < SURRENDER_DISTANCE and _is_target_arrestable()
		and GameManager.get_seconds_since_player_shot() > SURRENDER_TIME
	)


# --- Disparo -------------------------------------------------------------------

func _update_shooting(delta: float, distance: float) -> void:
	if _is_target_surrendering(distance):
		_burst_left = 0
		return
	if _burst_left > 0:
		_burst_timer -= delta
		if _burst_timer <= 0.0:
			_burst_left -= 1
			_burst_timer = BURST_GAP
			_fire_bullet(distance)
		return
	_fire_timer -= delta
	if _fire_timer > 0.0:
		return
	_fire_timer = _rng.randf_range(fire_interval_min, fire_interval_max)
	if _is_aggressive:
		_fire_timer *= AGGRESSIVE_FIRE_INTERVAL_SCALE
	if distance <= max_shoot_range and _has_clear_shot():
		_burst_left = burst_count + (1 if _is_aggressive else 0)
		_burst_timer = 0.0


## LineOfSightRay desde el pecho hacia el pecho del jugador (o su coche): tiro
## limpio si lo primero que toca es el objetivo.
func _has_clear_shot() -> bool:
	var aim_point: Vector3 = _target.global_position + Vector3.UP * TARGET_CHEST_HEIGHT
	_line_of_sight_ray.target_position = _line_of_sight_ray.to_local(aim_point)
	_line_of_sight_ray.force_raycast_update()
	if not _line_of_sight_ray.is_colliding():
		return false
	var collider: Object = _line_of_sight_ray.get_collider()
	return collider == _target or collider == _player


func _fire_bullet(distance: float) -> void:
	var origin: Vector3 = _muzzle.global_position
	var aim_point: Vector3 = _target.global_position + Vector3.UP * TARGET_CHEST_HEIGHT
	var spread: float = spread_base + distance * spread_per_meter + _target_speed * spread_per_target_speed
	var offset: Vector3 = Vector3(_rng.randf_range(-1.0, 1.0), _rng.randf_range(-0.6, 0.6), _rng.randf_range(-1.0, 1.0))
	var direction: Vector3 = (aim_point + offset.limit_length(1.0) * spread - origin).normalized()
	_bullet_query.from = origin
	_bullet_query.to = origin + direction * max_shoot_range
	var hit: Dictionary = get_world_3d().direct_space_state.intersect_ray(_bullet_query)
	var end_point: Vector3 = _bullet_query.to
	if not hit.is_empty():
		end_point = hit["position"] as Vector3
		var collider: Object = hit["collider"]
		EventBus.bullet_hit.emit(collider as Node3D, end_point, hit["normal"] as Vector3)
		if collider == _target or collider == _player:
			_apply_hit(collider, end_point, direction)
	_show_tracer(origin, end_point)
	EventBus.weapon_fired.emit(self, &"police_pistol", origin, direction)


func _apply_hit(collider: Object, hit_point: Vector3, direction: Vector3) -> void:
	if collider == _player:
		GameManager.take_damage(bullet_damage)
		return
	# Dentro del coche: la carrocería absorbe parte del daño y recibe un impulso.
	GameManager.take_damage(bullet_damage * vehicle_damage_scale)
	if collider.has_method(&"take_damage"):
		collider.call(&"take_damage", bullet_damage)
	var body: RigidBody3D = collider as RigidBody3D
	if body != null:
		body.apply_impulse(direction * VEHICLE_HIT_IMPULSE, hit_point - body.global_position)


func _show_tracer(from: Vector3, to: Vector3) -> void:
	var length: float = from.distance_to(to)
	if length < 0.05:
		return
	var basis: Basis = Basis.looking_at(to - from, Vector3.UP if absf((to - from).normalized().y) < 0.99 else Vector3.RIGHT)
	_tracer.global_transform = Transform3D(basis * Basis.from_scale(Vector3(TRACER_THINNESS, TRACER_THINNESS, length)), (from + to) * 0.5)
	_tracer.visible = true
	_tracer_timer = TRACER_TIME


func _update_tracer(delta: float) -> void:
	if _tracer_timer > 0.0:
		_tracer_timer -= delta
		if _tracer_timer <= 0.0:
			_tracer.visible = false


# --- Objetivo y visión ---------------------------------------------------------

func _set_target(target: Node3D) -> void:
	_target = target
	if _target != null:
		_last_target_position = _target.global_position
	_target_velocity = Vector3.ZERO
	_target_speed = 0.0


func _update_bullet_exclusions() -> void:
	var excluded: Array[RID] = [get_rid()]
	var vehicle_body: CollisionObject3D = _vehicle as CollisionObject3D
	if vehicle_body != null:
		excluded.append(vehicle_body.get_rid())
	_bullet_query.exclude = excluded


func _track_target(delta: float) -> void:
	if _target == null or delta <= 0.0:
		return
	var position_now: Vector3 = _target.global_position
	var instant_velocity: Vector3 = (position_now - _last_target_position) / delta
	_last_target_position = position_now
	_target_velocity = _target_velocity.lerp(instant_velocity, 1.0 - exp(-TARGET_SPEED_SMOOTHING * delta))
	_target_speed = Vector2(_target_velocity.x, _target_velocity.z).length()


func _update_sight(delta: float, distance: float) -> void:
	_sight_timer -= delta
	if _sight_timer > 0.0:
		return
	_sight_timer = SIGHT_INTERVAL
	if distance <= sight_range and _has_clear_shot():
		EventBus.police_sighting.emit(distance, _target_speed)


## Cualquier policía que lo vea (él mismo, un compañero o una patrulla) lo canta por radio.
func _on_police_sighting(_distance: float, _target_speed_seen: float) -> void:
	_blind_time = 0.0


func _on_weapon_fired(shooter: Node3D, _weapon_id: StringName, origin: Vector3, _direction: Vector3) -> void:
	if shooter == _player and _state == State.COMBAT_FOOT and global_position.distance_to(origin) < HEARING_DISTANCE:
		_last_seen = origin


# --- Estados -------------------------------------------------------------------

func _store() -> void:
	_state = State.IN_VEHICLE
	velocity = Vector3.ZERO
	_burst_left = 0
	_tracer_timer = 0.0
	_tracer.visible = false
	_hit_flash.clear()
	if _humanoid != null:
		_humanoid.revive()
	_visual_pivot.position = Vector3.ZERO
	_visual_pivot.rotation = Vector3.ZERO
	_collision_shape.set_deferred(&"disabled", true)
	_line_of_sight_ray.enabled = false
	visible = false
	set_physics_process(false)


func _die(fall_push: Vector3, hit_height: float) -> void:
	_state = State.DEAD
	_died_msec = Time.get_ticks_msec()
	_burst_left = 0
	_fall(fall_push, hit_height)
	EventBus.police_officer_down.emit(self, global_position)
	EventBus.crime_committed.emit(EventBus.CRIME_SEVERITY_SERIOUS, global_position)


func _fall(fall_push: Vector3, hit_height: float) -> void:
	velocity = Vector3.ZERO
	_collision_shape.set_deferred(&"disabled", true)
	_line_of_sight_ray.enabled = false
	if _humanoid != null:
		_humanoid.start_ragdoll(fall_push, hit_height)


## Espera tumbado, se levanta y vuelve al combate.
func _update_knocked(delta: float) -> void:
	if _humanoid != null and _humanoid.is_fallen():
		if _humanoid.is_lying():
			_knocked_timer -= delta
			if _knocked_timer <= 0.0:
				_humanoid.get_up(_visual_pivot)
		return
	_collision_shape.set_deferred(&"disabled", false)
	_line_of_sight_ray.enabled = true
	_state = State.COMBAT_FOOT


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


func _on_player_entered_vehicle(vehicle: Node3D) -> void:
	_set_target(vehicle)


func _on_player_exited_vehicle(_vehicle_left: Node3D) -> void:
	_set_target(_player)
