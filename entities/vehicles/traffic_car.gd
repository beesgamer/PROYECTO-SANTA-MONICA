class_name TrafficCar
extends AnimatableBody3D
## Coche de tráfico autónomo y ligero (Sprint 4): sin VehicleBody3D ni ruedas físicas.
##
## Recorre un circuito cerrado (Path3D) avanzando su PathFollow3D y copiando su
## transformación (AnimatableBody3D con sync_to_physics: empuja al jugador como
## un cuerpo cinemático). Las ruedas solo giran de forma visual.
##
## Sensor frontal: FrontRay apunta a un punto del circuito sensor_length metros más
## adelante (así "ve" también en las curvas). Si encuentra al jugador, otro coche o
## un peatón, frena hasta detenerse a stop_distance. Si el jugador le bloquea el
## paso más de honk_delay segundos, toca el claxon (EventBus.vehicle_honked).
## En las curvas reduce a corner_speed.
##
## Personas: CrowdSenses le dice a qué distancia tiene a alguien en la calzada, o a punto de
## bajar a ella (set_person_ahead()): frena con tiempo, cede el paso y pita si tarda en quitarse.
## A un cuerpo tendido lo rodea despacio.
##
## Robo: DoorZone emite EventBus.player_near_vehicle(self, ...). El jugador llama a
## hijack(): este coche desaparece (sale de la física y deja su ruta) y en su lugar
## aparece, parado en el mismo sitio, el SedanBase conducible que le asignó
## PopulationManager (setup()). Si lleva conductor (has_driver) lo saca por la
## izquierda con EventBus.traffic_driver_ejected y emite crime_committed (leve) y
## pedestrian_panicked. Robar un coche vacío no expulsa a nadie ni es delito.
## PopulationManager lo devuelve al circuito con respawn_at() cuando el sedán
## robado queda abandonado lejos del jugador.
##
## Pánico del conductor (hear_danger(), de CrowdSenses): con disparos o una explosión cerca acelera
## durante panic_duration segundos o, con probabilidad bail_out_chance (mayor si el peligro está
## delante) o si no puede avanzar, frena (BAILING), se baja huyendo y deja el
## coche vacío en la calle (ABANDONED) hasta que alguien lo tome o el manager lo recicle.
##
## Choques: el coche del jugador llama a receive_impact(). Sale despedido (IMPACTED) con
## _knockback_velocity y giro según el punto de impacto, y su avance por la ruta queda
## en pausa impact_pause segundos con las luces parpadeando. Después vuelve a la ruta
## con suavidad; si el golpe fue severo, el conductor huye y el coche queda abandonado.
##
## Sirena: con EventBus.siren_pulse cerca y por detrás, se orilla a la derecha y reduce.
##
## Arte: todo lo visible cuelga de ArtRoot y lo maneja VehicleArt (inclinación, ruedas y
## luces). HeadlightSpot y TaillightOmni son nodos de la escena, fuera de ArtRoot.
##
## Capas: collision_layer = PhysicsLayers.VEHICLES, sin máscara (cinemático).
##
## Nodos requeridos (definidos en res://entities/vehicles/traffic_car.tscn):
##   TrafficCar (AnimatableBody3D)
##   ├── CollisionShape3D (BoxShape3D)
##   ├── ArtRoot (Node3D) ← arte sustituible, ver res://docs/ART_PIPELINE.md
##   ├── HeadlightSpot (VehicleHeadlight), TaillightOmni (VehicleTaillight)
##   ├── VehicleHealth (VehicleHealth) ← salud, humo y explosión
##   ├── FrontRay (RayCast3D)
##   └── DoorZone (Area3D) → CollisionShape3D (SphereShape3D)

enum State { DRIVING, BAILING, ABANDONED, STOLEN, IMPACTED }

const PLAYER_GROUP: StringName = &"player"
## Velocidad (m/s) por debajo de la cual se considera que el coche está parado.
## Altura (m) de la base de la caja de colisión.
const COLLISION_BOTTOM: float = 0.14
const STOPPED_SPEED: float = 0.5
## Medio ancho y medio largo (m) del sedán (model null).
const DEFAULT_HALF_SIZE: Vector2 = Vector2(0.9, 2.15)
## Altura (m, sobre la raíz) a la que aparece el sedán robado: la de su reposo.
const STOLEN_SEDAN_SPAWN_HEIGHT: float = 0.0
## Distancias (m) por delante en el circuito para medir cuánto gira la ruta.
const CORNER_PROBE_NEAR: float = 6.0
const CORNER_PROBE_FAR: float = 9.0
## Deceleración (m/s²) que enciende las luces de freno, y segundos que se mantienen.
const BRAKE_LIGHT_DECELERATION: float = 1.0
const BRAKE_LIGHT_HOLD: float = 0.2
const HAZARD_INTERVAL: float = 0.2
## Parte de la velocidad de impacto que se lleva el coche golpeado.
const KNOCKBACK_RATIO: float = 0.6
## Giro (rad/s) por cada m²/s de momento del golpe, y su tope.
const KNOCKBACK_SPIN_RATIO: float = 0.14
const KNOCKBACK_MAX_SPIN: float = 2.5
const KNOCKBACK_STOP_SPEED: float = 0.2
## Frenada cómoda (m/s²) ante una persona, y hueco (m) que le deja.
const PERSON_BRAKING: float = 4.0
const PERSON_GAP: float = 2.2
## Segundos parado ante alguien antes de pitarle, y ante un cuerpo antes de rodearlo.
const PERSON_HONK_TIME: float = 2.5
const BODY_WAIT_TIME: float = 2.5
const BYPASS_TIME: float = 6.0
const BYPASS_OFFSET: float = 1.8
const CAUTION_SPEED: float = 2.5
const CAUTION_TIME: float = 2.5
const CAUTION_HONK_CHANCE: float = 0.3

## Aspecto y medidas; null = sedán. Se asigna antes de entrar al árbol.
@export var model: VehicleModel
@export var cruise_speed: float = 9.0
@export var corner_speed: float = 5.0
## m/s² al acelerar y al frenar.
@export var acceleration: float = 3.5
@export var braking: float = 14.0
## Alcance del sensor frontal (m).
@export var sensor_length: float = 8.0
## Distancia (m) a la que se detiene frente a un obstáculo.
@export var stop_distance: float = 3.0
@export var honk_delay: float = 0.8
@export var honk_cooldown: float = 3.0
@export var wheel_radius: float = 0.36

@export_group("Conductor")
## Punto local (lado izquierdo, -X) donde aparece el conductor al bajar.
@export var driver_exit_offset: Vector3 = Vector3(-1.7, 0.1, -0.3)
## Probabilidad de que abandone el coche en vez de acelerar, y si tiene el peligro delante.
@export_range(0.0, 1.0) var bail_out_chance: float = 0.35
@export_range(0.0, 1.0) var bail_out_chance_ahead: float = 0.65
@export var panic_duration: float = 6.0
@export var panic_speed_multiplier: float = 1.5
## Segundos detenido en pleno pánico antes de bajarse y huir.
@export var panic_blocked_bail_time: float = 1.0

@export_group("Choques")
## Segundos sin avanzar por la ruta tras un golpe.
@export var impact_pause: float = 1.5
## Deceleración (m/s²) del derrape y del giro (rad/s²).
@export var knockback_friction: float = 8.0
@export var knockback_spin_friction: float = 2.2
## Velocidad de impacto (m/s) desde la que el conductor huye en vez de seguir.
@export var severe_impact_speed: float = 11.0
## Rapidez con la que vuelve a su carril.
@export var path_return_smoothing: float = 2.0

@export_group("Sirena")
@export var yield_distance: float = 30.0
## Metros que se orilla a la derecha y velocidad mientras cede el paso.
@export var yield_side_offset: float = 1.4
@export var yield_speed: float = 3.5

## true mientras alguien lo conduce. Pasa a false al expulsar o huir el conductor y
## vuelve a true cuando el coche reaparece en el circuito (respawn_at()).
var has_driver: bool = true

var _state: State = State.DRIVING
var _speed: float = 0.0
var _path: Path3D
var _path_follow: PathFollow3D
var _drivable_vehicle: SedanBase
var _player_block_time: float = 0.0
var _blocked_time: float = 0.0
var _honk_timer: float = 0.0
var _player_near: bool = false
var _panic_timer: float = 0.0
var _brake_light_timer: float = 0.0
var _previous_yaw: float = 0.0
var _art: VehicleArt
var _knockback_velocity: Vector3 = Vector3.ZERO
var _knockback_spin: float = 0.0
var _impact_timer: float = 0.0
var _hazard_timer: float = 0.0
var _flees_after_impact: bool = false
## Desvío respecto a la ruta tras un choque; se reduce a cero mientras vuelve a ella.
var _path_offset: Transform3D = Transform3D.IDENTITY
var _yield_timer: float = 0.0
var _heading: Vector3 = Vector3.FORWARD
## Persona en la calzada y metros desde la defensa (-1 = nadie).
var _person: Node3D
var _person_distance: float = -1.0
var _person_block_time: float = 0.0
var _bypass_timer: float = 0.0
var _bypass_side: float = 1.0  # 1 = lo rodea por la derecha
var _caution_timer: float = 0.0

@onready var _front_ray: RayCast3D = $FrontRay
@onready var _door_zone: Area3D = $DoorZone
@onready var _art_root: Node3D = $ArtRoot
@onready var _headlight: VehicleHeadlight = $HeadlightSpot
@onready var _health: VehicleHealth = $VehicleHealth
@onready var _taillight_omni: VehicleTaillight = $TaillightOmni


func _ready() -> void:
	add_to_group(GameManager.WITNESS_GROUP)
	_front_ray.collision_mask = PhysicsLayers.HITTABLE
	_front_ray.add_exception(self)
	_art = VehicleArt.new(self, _art_root, _taillight_omni, model)
	if model != null:
		model.fit_box($CollisionShape3D as CollisionShape3D, COLLISION_BOTTOM)
		_front_ray.position.z = -model.half_length - 0.15
		_headlight.position = Vector3(0.0, model.headlight_position.y + 0.42, -model.half_length - 0.1)
		_taillight_omni.position.z = model.half_length + 0.6
		_health.hood_offset = Vector3(0.0, model.hood_height, -1.5)
	_headlight.set_lenses(_art.get_headlight_lenses())
	_headlight.lit_changed.connect(_art.set_tail_lights)
	_headlight.set_powered(true)
	_health.setup(self, _art)
	_health.critical_reached.connect(_on_critical_reached)
	_door_zone.body_entered.connect(_on_door_zone_body_entered)
	_door_zone.body_exited.connect(_on_door_zone_body_exited)
	EventBus.siren_pulse.connect(_on_siren_pulse)
	ArtUtils.set_dynamic_gi(self)


## Lo llama PopulationManager una vez, tras añadirlo al árbol.
func setup(path: Path3D, path_follow: PathFollow3D, drivable_vehicle: SedanBase, paint_color: Color) -> void:
	_path = path
	_path_follow = path_follow
	_drivable_vehicle = drivable_vehicle
	_art.set_paint(paint_color)
	if _drivable_vehicle != null:
		_drivable_vehicle.set_paint_color(paint_color)


func _physics_process(delta: float) -> void:
	if _state == State.STOLEN or _path_follow == null:
		return
	if _state == State.ABANDONED:
		_art.update_lean(delta, 0.0, 0.0, 0.0)
		return

	if _state == State.IMPACTED:
		_physics_impacted(delta)
		return

	_panic_timer = maxf(_panic_timer - delta, 0.0)
	_yield_timer = maxf(_yield_timer - delta, 0.0)
	_bypass_timer = maxf(_bypass_timer - delta, 0.0)
	_caution_timer = maxf(_caution_timer - delta, 0.0)
	var target_speed: float = 0.0
	var blocker: Node3D = null
	var obstacle_distance: float = -1.0
	if _state == State.DRIVING:
		target_speed = _get_corner_target_speed()
		if _panic_timer > 0.0:
			target_speed *= panic_speed_multiplier
		if _yield_timer > 0.0:
			target_speed = minf(target_speed, yield_speed)
		if _bypass_timer > 0.0 or _caution_timer > 0.0:
			target_speed = minf(target_speed, CAUTION_SPEED)
		obstacle_distance = _scan_obstacle()
	if obstacle_distance >= 0.0:
		blocker = _front_ray.get_collider() as Node3D
		var free_ratio: float = clampf((obstacle_distance - stop_distance) / (sensor_length - stop_distance), 0.0, 1.0)
		target_speed = minf(target_speed, cruise_speed * free_ratio)
	if _state == State.DRIVING and _person_distance >= 0.0 and _bypass_timer <= 0.0:
		target_speed = minf(target_speed, sqrt(2.0 * PERSON_BRAKING * maxf(_person_distance - PERSON_GAP, 0.0)))
		_person_distance = maxf(_person_distance - _speed * delta, 0.0)  # Hasta el próximo aviso.
		if blocker == null:
			blocker = _person

	var rate: float = acceleration if target_speed > _speed else braking
	var previous_speed: float = _speed
	_speed = move_toward(_speed, target_speed, rate * delta)
	_path_follow.progress += _speed * delta
	var side_offset: float = yield_side_offset if _yield_timer > 0.0 else 0.0
	if _bypass_timer > 0.0:
		side_offset = BYPASS_OFFSET * _bypass_side
	_path_follow.h_offset = move_toward(_path_follow.h_offset, side_offset, 2.0 * delta)
	if _path_offset != Transform3D.IDENTITY:
		_path_offset = _path_offset.interpolate_with(Transform3D.IDENTITY, 1.0 - exp(-path_return_smoothing * delta))
		if _path_offset.is_equal_approx(Transform3D.IDENTITY):
			_path_offset = Transform3D.IDENTITY
	global_transform = _path_follow.global_transform * _path_offset
	_aim_front_ray()

	_art.roll_wheels(_speed * delta, wheel_radius, 0.0)

	_update_body_fx(delta, (_speed - previous_speed) / delta)
	_update_honk(delta, blocker)
	if _state == State.BAILING and _speed < STOPPED_SPEED:
		_abandon()
	elif _panic_timer > 0.0 and _blocked_time > panic_blocked_bail_time:
		_state = State.BAILING  # Atrapado: no puede huir en coche, se baja.


func _update_body_fx(delta: float, forward_acceleration: float) -> void:
	var yaw: float = global_rotation.y
	_art.update_lean(delta, forward_acceleration, _speed, wrapf(yaw - _previous_yaw, -PI, PI) / delta)
	_previous_yaw = yaw
	_brake_light_timer = maxf(_brake_light_timer - delta, 0.0)
	if forward_acceleration < -BRAKE_LIGHT_DECELERATION or _speed < STOPPED_SPEED:
		_brake_light_timer = BRAKE_LIGHT_HOLD
	_art.set_brake_lights(_brake_light_timer > 0.0)


## Distancia al obstáculo que ve el sensor, o -1 si no hay ninguno que importe.
func _scan_obstacle() -> float:
	if not _front_ray.is_colliding():
		return -1.0
	var collider: CollisionObject3D = _front_ray.get_collider() as CollisionObject3D
	if collider == null:
		return -1.0
	var relevant_layers: int = PhysicsLayers.VEHICLES | PhysicsLayers.PEDESTRIANS
	if not collider.is_in_group(PLAYER_GROUP) and (collider.collision_layer & relevant_layers) == 0:
		return -1.0  # Geometría estática: el circuito ya la evita.
	return _front_ray.global_position.distance_to(_front_ray.get_collision_point())


## Orienta el rayo hacia el punto del circuito que está sensor_length más adelante.
func _aim_front_ray() -> void:
	var look_ahead: float = sensor_length + absf(_front_ray.position.z)
	var ahead_local: Vector3 = _sample_path(_path_follow.progress + look_ahead)
	var ahead: Vector3 = _path.global_transform * ahead_local
	ahead.y += _front_ray.position.y  # Paralelo a la calle, también en cuesta.
	var to_ahead: Vector3 = ahead - _front_ray.global_position
	_heading = Vector3(to_ahead.x, 0.0, to_ahead.z).normalized()
	_front_ray.target_position = _front_ray.global_basis.inverse() * to_ahead.limit_length(sensor_length)


func _get_corner_target_speed() -> float:
	var progress: float = _path_follow.progress
	var here: Vector3 = _sample_path(progress)
	var near: Vector3 = _sample_path(progress + CORNER_PROBE_NEAR)
	var far: Vector3 = _sample_path(progress + CORNER_PROBE_FAR)
	var current_direction: Vector3 = (near - here).normalized()
	var ahead_direction: Vector3 = (far - near).normalized()
	var turn: float = clampf(current_direction.angle_to(ahead_direction) / (PI * 0.25), 0.0, 1.0)
	return lerpf(cruise_speed, corner_speed, turn)


func _sample_path(offset: float) -> Vector3:
	var length: float = _path.curve.get_baked_length()
	return _path.curve.sample_baked(fposmod(offset, length))


func _update_honk(delta: float, blocker: Node3D) -> void:
	_honk_timer = maxf(_honk_timer - delta, 0.0)
	var is_stopped: bool = _speed < STOPPED_SPEED
	_blocked_time = _blocked_time + delta if blocker != null and is_stopped else 0.0
	if blocker != null and is_stopped and blocker.is_in_group(PLAYER_GROUP):
		_player_block_time += delta
	else:
		_player_block_time = 0.0
	var is_person: bool = is_stopped and blocker != null and blocker == _person
	_person_block_time = _person_block_time + delta if is_person else 0.0
	if _player_block_time >= honk_delay and _honk_timer <= 0.0:
		_honk()
	elif is_person and _person.has_method(&"is_dead") and bool(_person.call(&"is_dead")):
		if _person_block_time > BODY_WAIT_TIME:
			_bypass_timer = BYPASS_TIME
			_bypass_side = -1.0 if to_local(_person.global_position).x > 0.0 else 1.0
	elif _person_block_time >= PERSON_HONK_TIME and _honk_timer <= 0.0:
		_honk()


func _honk() -> void:
	_honk_timer = honk_cooldown
	EventBus.vehicle_honked.emit(self, global_position)


# --- Personas y sustos (CrowdSenses) ----------------------------------------------------

func is_driving() -> bool:
	return _state == State.DRIVING


## true si circula con calma: frena ante la gente.
func is_under_control() -> bool:
	return _state == State.DRIVING and _panic_timer <= 0.0


## Rumbo horizontal hacia el punto de la ruta que mira el sensor.
func get_heading() -> Vector3:
	return _heading


func get_half_width() -> float:
	return model.width * 0.5 if model != null else DEFAULT_HALF_SIZE.x


func get_half_length() -> float:
	return model.half_length if model != null else DEFAULT_HALF_SIZE.y


func set_person_ahead(distance: float, person: Node3D) -> void:
	_person = person
	_person_distance = maxf(distance, 0.0) if person != null else -1.0


## Disparos o una explosión cerca (`is_deadly`), o un choque, ante el que solo frena.
func hear_danger(where: Vector3, is_deadly: bool) -> void:
	if _state != State.DRIVING:
		return
	var is_ahead: bool = global_position.direction_to(where).dot(_heading) > 0.4
	if not is_deadly:
		if is_ahead and _caution_timer <= 0.0:
			_caution_timer = CAUTION_TIME
			if _honk_timer <= 0.0 and randf() < CAUTION_HONK_CHANCE:
				_honk()
		return
	# La decisión se toma con el primer disparo; los siguientes solo alargan el susto.
	if _panic_timer <= 0.0 and randf() < (bail_out_chance_ahead if is_ahead else bail_out_chance):
		_state = State.BAILING
	_panic_timer = panic_duration


# --- Choques ---------------------------------------------------------------------

## Golpe del coche del jugador. impact_velocity (m/s) apunta hacia donde lo empuja.
func receive_impact(impact_velocity: Vector3, contact_point: Vector3) -> void:
	if _state == State.STOLEN:
		return
	_knockback_velocity = get_velocity() + impact_velocity * KNOCKBACK_RATIO
	_knockback_velocity.y = 0.0
	# Torque: un golpe lejos del centro lo hace girar.
	var lever: Vector3 = contact_point - global_position
	_knockback_spin = clampf(
		lever.cross(impact_velocity).y * KNOCKBACK_SPIN_RATIO, -KNOCKBACK_MAX_SPIN, KNOCKBACK_MAX_SPIN
	)
	_flees_after_impact = has_driver and (_flees_after_impact or impact_velocity.length() >= severe_impact_speed)
	_impact_timer = impact_pause
	_hazard_timer = 0.0
	_speed = 0.0
	if _state != State.IMPACTED:
		_state = State.IMPACTED
		# Con sync_to_physics no se puede usar move_and_collide().
		sync_to_physics = false
		collision_mask = PhysicsLayers.WORLD | PhysicsLayers.VEHICLES
	if has_driver and not _flees_after_impact:
		_honk()


## Velocidad global actual, también mientras derrapa por un golpe.
func get_velocity() -> Vector3:
	return _knockback_velocity if _state == State.IMPACTED else -global_basis.z * _speed


func _physics_impacted(delta: float) -> void:
	_impact_timer -= delta
	rotate_y(_knockback_spin * delta)
	var collision: KinematicCollision3D = move_and_collide(_knockback_velocity * delta)
	if collision != null:
		_knockback_velocity = _knockback_velocity.slide(collision.get_normal()) * 0.6
		_knockback_velocity.y = 0.0
		_knockback_spin *= 0.5
	_knockback_velocity = _knockback_velocity.move_toward(Vector3.ZERO, knockback_friction * delta)
	_knockback_spin = move_toward(_knockback_spin, 0.0, knockback_spin_friction * delta)
	_art.update_lean(delta, 0.0, 0.0, 0.0)
	_update_honk(delta, null)

	_hazard_timer -= delta
	if _hazard_timer <= 0.0:
		_hazard_timer = HAZARD_INTERVAL
		_art.set_hazards(not _art.is_braking())
	if _impact_timer <= 0.0 and _knockback_velocity.length() < KNOCKBACK_STOP_SPEED:
		_finish_impact()


func _finish_impact() -> void:
	var flees: bool = _flees_after_impact
	_reset_impact()
	if flees or not has_driver:
		_abandon()
		return
	# Retoma la ruta desde el punto más cercano; _path_offset lo lleva allí poco a poco.
	_state = State.DRIVING
	_path_follow.progress = _path.curve.get_closest_offset(_path.to_local(global_position))
	_path_offset = _path_follow.global_transform.affine_inverse() * global_transform
	_previous_yaw = global_rotation.y


func _reset_impact() -> void:
	_impact_timer = 0.0
	_flees_after_impact = false
	_knockback_velocity = Vector3.ZERO
	_knockback_spin = 0.0
	_art.set_hazards(false)
	_headlight.refresh_lenses()
	collision_mask = 0
	sync_to_physics = true


## Testigo (GameManager.WITNESS_GROUP): el conductor, si sigue dentro.
func can_witness() -> bool:
	return has_driver and _state != State.STOLEN


## Roba el coche: devuelve el SedanBase que ocupa su lugar (null si no se puede).
func hijack() -> SedanBase:
	if _state == State.STOLEN or _health.is_disabled() or _drivable_vehicle == null or not _drivable_vehicle.is_parked_hidden():
		return null
	var spawn_transform: Transform3D = global_transform.translated(Vector3.UP * STOLEN_SEDAN_SPAWN_HEIGHT)
	var location: Vector3 = global_position
	_set_stolen()  # Primero sale de la física: el sedán aparece en el mismo sitio.
	_drivable_vehicle.spawn_at(spawn_transform, Vector3.ZERO)  # Frena en seco.
	_drivable_vehicle.get_vehicle_health().copy_from(_health)
	if has_driver:
		_eject_driver()
		EventBus.crime_committed.emit(EventBus.CRIME_SEVERITY_MINOR, location)
		EventBus.pedestrian_panicked.emit(location)
	return _drivable_vehicle


## Balas del jugador (WeaponSystem).
func take_damage_from(amount: float, _from_position: Vector3) -> void:
	_health.apply_bullet(amount, true)


## Balas que no son del jugador (policía).
func take_damage(amount: float) -> void:
	_health.apply_bullet(amount, false)


func get_vehicle_health() -> VehicleHealth:
	return _health


func is_stolen() -> bool:
	return _state == State.STOLEN


## true si el conductor huyó y el coche está vacío en la calle.
func is_abandoned() -> bool:
	return _state == State.ABANDONED


func get_drivable_vehicle() -> SedanBase:
	return _drivable_vehicle


func get_speed() -> float:
	return _speed


## Segundos que lleva detenido por un obstáculo (para que el manager lo recicle).
func get_blocked_time() -> float:
	return _blocked_time


func get_progress() -> float:
	return _path_follow.progress


## Vuelve al circuito en `progress` (metros desde el inicio de la ruta).
func respawn_at(progress: float) -> void:
	_state = State.DRIVING
	has_driver = true
	_panic_timer = 0.0
	_yield_timer = 0.0
	_bypass_timer = 0.0
	_caution_timer = 0.0
	set_person_ahead(-1.0, null)
	_reset_impact()
	_path_offset = Transform3D.IDENTITY
	_path_follow.h_offset = 0.0
	_brake_light_timer = 0.0
	_health.restore()
	_art.reset()
	_headlight.set_powered(true)
	process_mode = Node.PROCESS_MODE_INHERIT
	visible = true
	_speed = cruise_speed * 0.5
	_player_block_time = 0.0
	_blocked_time = 0.0
	_path_follow.progress = progress
	global_transform = _path_follow.global_transform
	_previous_yaw = global_rotation.y
	_aim_front_ray()


func _set_stolen() -> void:
	if _player_near:
		_player_near = false
		EventBus.player_near_vehicle.emit(self, false)
	if _state == State.IMPACTED:
		_reset_impact()
	_state = State.STOLEN
	_speed = 0.0
	visible = false
	process_mode = Node.PROCESS_MODE_DISABLED


## El conductor baja por la izquierda: PopulationManager pone un peatón huyendo.
func _eject_driver() -> void:
	has_driver = false
	EventBus.traffic_driver_ejected.emit(global_transform * driver_exit_offset, global_position)


func _abandon() -> void:
	_state = State.ABANDONED
	_speed = 0.0
	_blocked_time = 0.0
	_panic_timer = 0.0
	_art.set_brake_lights(false)
	_headlight.set_powered(false)
	if has_driver:
		_eject_driver()
	if _player_near:
		EventBus.player_near_vehicle.emit(self, true)  # El botón pasa de ROBAR a SUBIR.


## A punto de explotar: se detiene, el conductor sale corriendo y nadie puede subir.
func _on_critical_reached(_is_player_fault: bool) -> void:
	if _player_near:
		_player_near = false
		EventBus.player_near_vehicle.emit(self, false)
	if _state == State.IMPACTED:
		_reset_impact()
	_abandon()


func _on_siren_pulse(origin: Vector3, direction: Vector3) -> void:
	if _state != State.DRIVING:
		return
	var to_car: Vector3 = global_position - origin
	if to_car.length() <= yield_distance and to_car.normalized().dot(direction) > 0.5:
		_yield_timer = 1.5


func _on_door_zone_body_entered(body: Node3D) -> void:
	if body.is_in_group(PLAYER_GROUP) and _state != State.STOLEN and not _health.is_disabled():
		_player_near = true
		EventBus.player_near_vehicle.emit(self, true)


func _on_door_zone_body_exited(body: Node3D) -> void:
	if body.is_in_group(PLAYER_GROUP) and _player_near:
		_player_near = false
		EventBus.player_near_vehicle.emit(self, false)
