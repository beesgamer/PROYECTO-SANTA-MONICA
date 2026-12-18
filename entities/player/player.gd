class_name Player
extends CharacterBody3D
## Jugador en tercera persona (Sprints 1–4).
##
## Entrada: moverse y correr se leen del InputMap (move_*, sprint); cámara, salto, interactuar
## y apuntar llegan por EventBus, de InputManager (ratón, teclado, mando) o de los controles
## táctiles opcionales.
##
## Vehículos: los SedanBase emiten EventBus.player_near_vehicle. Al recibir
## action_interact_pressed el jugador sube al vehículo cercano (se oculta, apaga su
## colisión y física, y emite player_entered_vehicle para que el coche tome la
## cámara) o, si ya conduce, reaparece en el ExitPoint del coche.
## Junto a un TrafficCar (también emite player_near_vehicle), interactuar lo roba:
## TrafficCar.hijack() devuelve un SedanBase en su lugar y el jugador sube a él. Igual
## con una PoliceCar abandonada.
##
## Armas: mientras WeaponSystem.is_facing_aim() (apuntando o justo tras un golpe),
## el modelo mira hacia donde apunta la cámara (strafe estilo GTA); con
## is_aiming() la cámara se acerca por encima del hombro derecho.
## El retroceso llega por la señal WeaponSystem.recoil_kicked.
##
## Ayuda de apuntado (soft lock-on), solo con mando o táctil: al activar APUNTAR, la cámara gira con suavidad
## hacia el enemigo más cercano (grupo "hostiles", is_targetable()) a menos de
## aim_assist_range y aim_assist_cone_degrees del centro, con línea de visión. Mover la
## cámara a mano siempre manda: suelta el objetivo y solo vuelve a fijar uno que
## quede casi centrado (aim_assist_relock_degrees).
##
## Sacudida de cámara: shake(intensidad, duración). Se dispara sola al disparar
## (proporcional al retroceso) y al recibir daño a pie.
##
## Explosiones: si explota el coche que conduce, sale despedido (el daño lo aplica
## VehicleHealth); las cercanas sacuden la cámara.
##
## Arresto (Sprint 5): con EventBus.player_busted baja del coche si conduce y
## reaparece en `safe_point` (o, si no se asignó, donde empezó la partida).
##
## Nodos requeridos (ya definidos en res://entities/player/player.tscn):
##   Player (CharacterBody3D)
##   ├── CollisionShape3D (CapsuleShape3D)
##   ├── VisualPivot (Node3D)            ← gira hacia la dirección de movimiento
##   │   ├── ArtRoot (Node3D)         ← arte sustituible (docs/ART_PIPELINE.md)
##   │   └── WeaponSocket (Marker3D) → GunMesh (arma), Muzzle (boca del arma)
##   ├── CameraPivot (Node3D)            ← yaw/pitch de la cámara orbital
##   │   └── SpringArm3D
##   │       └── Camera3D
##   └── WeaponSystem (Node3D, weapon_system.gd)

const EXPLOSION_EJECT_SPEED: float = 7.0
const EXPLOSION_EJECT_LIFT: float = 5.0
const PLAYER_GROUP: StringName = &"player"
const MOVE_EPSILON_SQUARED: float = 0.0001
const HOSTILE_GROUP: StringName = &"hostiles"
## Altura (m) sobre los pies del enemigo a la que apunta la ayuda.
const ASSIST_TARGET_HEIGHT: float = 1.15
## Segundos entre búsquedas de objetivo (no se busca cada frame).
const ASSIST_SEARCH_INTERVAL: float = 0.15
## Margen para conservar un objetivo ya fijado que se sale un poco del cono o alcance.
const ASSIST_KEEP_MARGIN: float = 1.4

## Punto de reaparición tras un arresto (opcional; por defecto, la posición inicial).
@export var safe_point: Node3D

@export_group("Movimiento")
@export var walk_speed: float = 4.5
@export var sprint_speed: float = 8.0
## Fracción de la velocidad dentro del agua de una fuente (WaterVolume).
@export var water_speed_scale: float = 0.5
## m/s² para alcanzar la velocidad objetivo en el suelo.
@export var ground_acceleration: float = 30.0
## m/s² de control en el aire.
@export var air_acceleration: float = 8.0
## Mayor = el modelo gira más rápido hacia donde se mueve.
@export var turn_smoothing: float = 12.0

@export_group("Salto")
## Altura máxima ≈ jump_velocity² / (2 · base_gravity) ≈ 1.28 m.
@export var jump_velocity: float = 6.8
## Gravedad (m/s²) al subir. Más alta que la real para un salto corto y con peso.
@export var base_gravity: float = 18.0
## Multiplicador de gravedad al caer (velocity.y < 0): caída rápida y con impacto.
@export var fall_gravity_multiplier: float = 1.8
## Segundos tras dejar el suelo en los que todavía se puede saltar.
@export var coyote_time: float = 0.12

@export_group("Cámara")
## Grados de giro por píxel arrastrado.
@export var look_sensitivity_degrees: float = 0.25
## Mayor = la cámara alcanza antes su rotación objetivo.
@export var camera_smoothing: float = 18.0
## Pitch en grados: positivo = cámara elevada mirando hacia abajo.
@export_range(-89.0, 0.0) var min_pitch_degrees: float = -45.0
@export_range(0.0, 89.0) var max_pitch_degrees: float = 60.0
@export var initial_pitch_degrees: float = 8.0
## Desplazamiento lateral (m) de la cámara sin apuntar: el personaje queda un poco a la izquierda.
@export var shoulder_offset: float = 0.32
## Desplazamiento lateral (m) de la cámara al apuntar: vista sobre el hombro derecho.
@export var aim_shoulder_offset: float = 0.6
## Distancia de la cámara al apuntar (sin apuntar usa la del SpringArm3D de la escena).
@export var aim_spring_length: float = 1.9
## Grados de FOV que se suman al correr (sensación de velocidad).
@export var sprint_fov_boost: float = 5.0
## Rapidez de la transición entre cámara normal y de apuntado.
@export var aim_camera_smoothing: float = 10.0
## Rapidez con la que el modelo gira hacia la cámara al apuntar.
@export var aim_turn_smoothing: float = 25.0
## Grados por segundo con los que la vista vuelve a su sitio tras el retroceso.
@export var recoil_recovery_degrees: float = 6.0

@export_group("Ayuda de apuntado")
@export var aim_assist_enabled: bool = true
@export var aim_assist_range: float = 25.0
## Desvío máximo (grados) respecto al centro de la mira para fijar un enemigo.
@export_range(1.0, 60.0) var aim_assist_cone_degrees: float = 20.0
## Igual, pero después de que el jugador haya movido la cámara a mano.
@export_range(1.0, 60.0) var aim_assist_relock_degrees: float = 6.0
## Mayor = gira antes hacia el objetivo.
@export var aim_assist_strength: float = 7.0
## Segundos sin ayuda tras mover la cámara a mano.
@export var aim_assist_pause: float = 0.35

@export_group("Sacudida de cámara")
## Multiplica todas las sacudidas (0 = desactivadas).
@export_range(0.0, 2.0) var shake_scale: float = 1.0
## Metros de sacudida por radián de retroceso del arma (pistola ≈ 0.034 m).
@export var shot_shake_per_recoil: float = 1.2
@export var shot_shake_duration: float = 0.12
@export var damage_shake_intensity: float = 0.08
@export var damage_shake_duration: float = 0.25

var _joystick_direction: Vector2 = Vector2.ZERO
var _touch_sprint: bool = false
var _jump_requested: bool = false
var _in_water: bool = false
var _coyote_timer: float = 0.0
var _target_yaw: float = 0.0
var _target_pitch: float = 0.0
## SedanBase, TrafficCar o PoliceCar abandonada en cuya zona de puerta está el jugador.
var _nearby_vehicle: Node3D = null
var _current_vehicle: SedanBase = null
var _default_spring_length: float = 4.0
var _default_fov: float = 52.0
## Retroceso vertical acumulado (rad); se suma al pitch y se recupera solo.
var _recoil_pitch: float = 0.0
var _camera_shake: CameraShake
## La ayuda de apuntado no actúa con ratón: competiría con la puntería del jugador.
var _has_aim_assist_device: bool = false
var _assist_target: Node3D = null
var _assist_cone_degrees: float = 20.0
var _assist_search_timer: float = 0.0
var _assist_pause_timer: float = 0.0
var _assist_query: PhysicsRayQueryParameters3D
var _start_transform: Transform3D = Transform3D.IDENTITY

@onready var _collision_shape: CollisionShape3D = $CollisionShape3D
@onready var _visual_pivot: Node3D = $VisualPivot
@onready var _camera_pivot: Node3D = $CameraPivot
@onready var _spring_arm: SpringArm3D = $CameraPivot/SpringArm3D
@onready var _camera: Camera3D = $CameraPivot/SpringArm3D/Camera3D
@onready var _weapon_system: WeaponSystem = $WeaponSystem


func _ready() -> void:
	add_to_group(PLAYER_GROUP)
	_start_transform = global_transform
	_spring_arm.add_excluded_object(get_rid())  # Que el brazo no choque con el propio jugador.
	_default_spring_length = _spring_arm.spring_length
	_default_fov = _camera.fov
	_weapon_system.recoil_kicked.connect(_on_recoil_kicked)
	_camera_shake = CameraShake.new(_camera)
	_assist_query = PhysicsRayQueryParameters3D.new()
	_assist_query.collision_mask = PhysicsLayers.WORLD
	var excluded: Array[RID] = [get_rid()]
	_assist_query.exclude = excluded
	_target_yaw = _camera_pivot.rotation.y
	_target_pitch = deg_to_rad(clampf(initial_pitch_degrees, min_pitch_degrees, max_pitch_degrees))
	_camera_pivot.rotation = Vector3(-_target_pitch, _target_yaw, 0.0)

	EventBus.joystick_moved.connect(_on_joystick_moved)
	EventBus.camera_look_dragged.connect(_on_camera_look_dragged)
	EventBus.action_jump_pressed.connect(_on_action_jump_pressed)
	EventBus.player_water_changed.connect(_on_player_water_changed)
	EventBus.action_sprint_toggled.connect(_on_action_sprint_toggled)
	EventBus.action_interact_pressed.connect(_on_action_interact_pressed)
	EventBus.player_near_vehicle.connect(_on_player_near_vehicle)
	EventBus.input_device_changed.connect(_on_aim_assist_device_changed)
	EventBus.touch_controls_toggled.connect(_on_aim_assist_device_changed)
	EventBus.player_busted.connect(_on_player_busted)
	EventBus.player_damaged.connect(_on_player_damaged)
	EventBus.vehicle_exploded.connect(_on_vehicle_exploded)
	# Diferido: el resto del nivel (HUD) ya escucha cuando se aplica la partida guardada.
	_emit_ready.call_deferred()
	ArtUtils.set_dynamic_gi(self)


func _process(delta: float) -> void:
	_camera_shake.update(delta)
	_update_aim_assist(delta)
	# Cámara suavizada en el frame de render para que se vea fluida.
	_recoil_pitch = move_toward(_recoil_pitch, 0.0, deg_to_rad(recoil_recovery_degrees) * delta)
	var weight: float = 1.0 - exp(-camera_smoothing * delta)
	var camera_rotation: Vector3 = _camera_pivot.rotation
	camera_rotation.y = lerp_angle(camera_rotation.y, _target_yaw, weight)
	var pitch: float = clampf(
		_target_pitch - _recoil_pitch, deg_to_rad(min_pitch_degrees), deg_to_rad(max_pitch_degrees)
	)
	camera_rotation.x = lerpf(camera_rotation.x, -pitch, weight)
	_camera_pivot.rotation = camera_rotation

	# Cámara de apuntado: más cerca y sobre el hombro derecho.
	var is_aiming: bool = _weapon_system.is_aiming()
	var aim_weight: float = 1.0 - exp(-aim_camera_smoothing * delta)
	_spring_arm.position.x = lerpf(_spring_arm.position.x, aim_shoulder_offset if is_aiming else shoulder_offset, aim_weight)
	var running: bool = _is_sprinting() and not is_aiming and Vector2(velocity.x, velocity.z).length() > walk_speed + 0.5
	_camera.fov = lerpf(_camera.fov, _default_fov + (sprint_fov_boost if running else 0.0), 1.0 - exp(-4.0 * delta))
	_spring_arm.spring_length = lerpf(
		_spring_arm.spring_length, aim_spring_length if is_aiming else _default_spring_length, aim_weight
	)


func _physics_process(delta: float) -> void:
	var on_floor: bool = is_on_floor()
	if on_floor:
		_coyote_timer = coyote_time
	else:
		_coyote_timer = maxf(_coyote_timer - delta, 0.0)
		var gravity: float = base_gravity
		if velocity.y < 0.0:
			gravity *= fall_gravity_multiplier
		velocity.y -= gravity * delta

	if _jump_requested and _coyote_timer > 0.0:
		velocity.y = jump_velocity
		_coyote_timer = 0.0  # Un solo salto por despegue.
	_jump_requested = false

	var input_vector: Vector2 = (_joystick_direction + _get_move_vector()).limit_length(1.0)
	# Relativo a la cámara: y negativa (arriba en pantalla) = hacia donde mira la cámara.
	var move_direction: Vector3 = Vector3(input_vector.x, 0.0, input_vector.y).rotated(
		Vector3.UP, _camera_pivot.rotation.y
	)
	var speed: float = sprint_speed if _is_sprinting() else walk_speed
	if _in_water:
		speed *= water_speed_scale
	var acceleration: float = ground_acceleration if on_floor else air_acceleration
	var horizontal_velocity: Vector3 = Vector3(velocity.x, 0.0, velocity.z).move_toward(
		move_direction * speed, acceleration * delta
	)
	velocity.x = horizontal_velocity.x
	velocity.z = horizontal_velocity.z
	move_and_slide()

	if _weapon_system.is_facing_aim():
		# Strafe: el modelo mira hacia donde apunta la cámara y se mueve de lado.
		_visual_pivot.rotation.y = lerp_angle(
			_visual_pivot.rotation.y, _camera_pivot.rotation.y, 1.0 - exp(-aim_turn_smoothing * delta)
		)
	elif move_direction.length_squared() > MOVE_EPSILON_SQUARED:
		# El modelo mira hacia -Z: el yaw que lleva -Z a move_direction.
		var facing_yaw: float = atan2(-move_direction.x, -move_direction.z)
		_visual_pivot.rotation.y = lerp_angle(
			_visual_pivot.rotation.y, facing_yaw, 1.0 - exp(-turn_smoothing * delta)
		)


func is_in_vehicle() -> bool:
	return _current_vehicle != null


## Sacude la cámara: intensity en metros, duration en segundos.
func shake(intensity: float, duration: float) -> void:
	_camera_shake.start(intensity * shake_scale, duration)


## Recoge munición (lo usan los pickups). Devuelve true si se aceptó.
func add_ammo(amount: int) -> bool:
	return _weapon_system.add_ammo(amount)


## Arma equipada y munición, para guardar la partida (SaveManager).
func get_weapon_state() -> Dictionary[String, Variant]:
	return _weapon_system.get_save_state()


func apply_weapon_state(state: Dictionary[String, Variant]) -> void:
	_weapon_system.apply_save_state(state)


## Yaw (rad) hacia donde mira el cuerpo (lo usa el minimapa).
func get_facing_yaw() -> float:
	return _visual_pivot.rotation.y


func _emit_ready() -> void:
	EventBus.player_ready.emit(self)


func _enter_vehicle(vehicle: SedanBase) -> void:
	_current_vehicle = vehicle
	_joystick_direction = Vector2.ZERO
	_jump_requested = false
	velocity = Vector3.ZERO
	visible = false
	_collision_shape.set_deferred(&"disabled", true)
	set_physics_process(false)
	set_process(false)
	_camera_shake.stop()
	EventBus.player_entered_vehicle.emit(vehicle)  # El coche activa su cámara y control.


func _exit_vehicle() -> void:
	var vehicle: SedanBase = _current_vehicle
	_current_vehicle = null
	global_position = vehicle.get_exit_position()
	velocity = Vector3.ZERO
	_jump_requested = false
	_coyote_timer = 0.0

	# Continuidad visual: el jugador y su cámara miran hacia donde apunta el coche.
	var heading: float = vehicle.get_heading_yaw()
	_target_yaw = heading
	_camera_pivot.rotation.y = heading
	_visual_pivot.rotation.y = heading

	visible = true
	_collision_shape.set_deferred(&"disabled", false)
	set_physics_process(true)
	set_process(true)
	_camera.make_current()
	EventBus.player_exited_vehicle.emit(vehicle)


# --- Ayuda de apuntado ----------------------------------------------------------

func _update_aim_assist(delta: float) -> void:
	if not aim_assist_enabled or not _has_aim_assist_device or not _weapon_system.is_aim_held():
		_assist_target = null
		_assist_cone_degrees = aim_assist_cone_degrees
		_assist_search_timer = 0.0
		_assist_pause_timer = 0.0
		return
	if _assist_pause_timer > 0.0:
		_assist_pause_timer -= delta
		return
	_assist_search_timer -= delta
	if _assist_search_timer <= 0.0:
		_assist_search_timer = ASSIST_SEARCH_INTERVAL
		if _assist_target != null and not bool(_assist_target.call(&"is_targetable")):
			_assist_cone_degrees = aim_assist_cone_degrees  # Cayó: busca otro en todo el cono.
			_assist_target = null
		if _assist_target == null or not _can_assist(_assist_target, ASSIST_KEEP_MARGIN):
			_assist_target = _find_assist_target()
	if _assist_target == null:
		return

	# La cámara va desplazada al hombro: se corrige el giro para que sea la mira, y no
	# el centro del pivote, la que quede sobre el objetivo.
	var to_target: Vector3 = _get_assist_point(_assist_target) - _camera_pivot.global_position
	var distance: float = maxf(Vector2(to_target.x, to_target.z).length(), 1.0)
	var shoulder_angle: float = asin(clampf(_spring_arm.position.x / distance, -1.0, 1.0))
	var desired_yaw: float = atan2(-to_target.x, -to_target.z) + shoulder_angle
	var desired_pitch: float = clampf(
		-atan2(to_target.y, distance), deg_to_rad(min_pitch_degrees), deg_to_rad(max_pitch_degrees)
	)
	var weight: float = 1.0 - exp(-aim_assist_strength * delta)
	_target_yaw = wrapf(lerp_angle(_target_yaw, desired_yaw, weight), -PI, PI)
	_target_pitch = lerpf(_target_pitch, desired_pitch, weight)


## El enemigo más cercano que cumple alcance, cono y línea de visión (o null).
func _find_assist_target() -> Node3D:
	var best: Node3D = null
	var best_distance: float = INF
	for node: Node in get_tree().get_nodes_in_group(HOSTILE_GROUP):
		var hostile: Node3D = node as Node3D
		if hostile == null or not bool(hostile.call(&"is_targetable")):
			continue
		var distance: float = global_position.distance_squared_to(hostile.global_position)
		if distance < best_distance and _can_assist(hostile, 1.0):
			best_distance = distance
			best = hostile
	return best


func _can_assist(hostile: Node3D, margin: float) -> bool:
	if global_position.distance_to(hostile.global_position) > aim_assist_range * margin:
		return false
	var point: Vector3 = _get_assist_point(hostile)
	var to_target: Vector3 = point - _camera.global_position
	if (-_camera.global_basis.z).angle_to(to_target) > deg_to_rad(_assist_cone_degrees * margin):
		return false
	_assist_query.from = _camera_pivot.global_position
	_assist_query.to = point
	return get_world_3d().direct_space_state.intersect_ray(_assist_query).is_empty()


func _get_assist_point(hostile: Node3D) -> Vector3:
	return hostile.global_position + Vector3.UP * ASSIST_TARGET_HEIGHT


func _apply_look(relative: Vector2) -> void:
	# Mover la cámara a mano suelta el objetivo de la ayuda de apuntado.
	_assist_target = null
	_assist_pause_timer = aim_assist_pause
	_assist_cone_degrees = aim_assist_relock_degrees
	var sensitivity: float = deg_to_rad(look_sensitivity_degrees)
	_target_yaw = wrapf(_target_yaw - relative.x * sensitivity, -PI, PI)
	_target_pitch = clampf(
		_target_pitch + relative.y * sensitivity,
		deg_to_rad(min_pitch_degrees),
		deg_to_rad(max_pitch_degrees)
	)


func _get_move_vector() -> Vector2:
	return Input.get_vector(&"move_left", &"move_right", &"move_forward", &"move_back")


func _is_sprinting() -> bool:
	return _touch_sprint or Input.is_action_pressed(&"sprint")


func _on_joystick_moved(direction: Vector2) -> void:
	_joystick_direction = direction


func _on_camera_look_dragged(relative: Vector2) -> void:
	if not is_in_vehicle():
		_apply_look(relative)


func _on_player_water_changed(in_water: bool, _surface_y: float) -> void:
	_in_water = in_water


func _on_action_jump_pressed() -> void:
	if not is_in_vehicle():
		_jump_requested = true


func _on_action_sprint_toggled(is_sprinting: bool) -> void:
	_touch_sprint = is_sprinting


func _on_action_interact_pressed() -> void:
	if is_in_vehicle():
		_exit_vehicle()
	elif _nearby_vehicle is SedanBase:
		_enter_vehicle(_nearby_vehicle as SedanBase)
	elif _nearby_vehicle is TrafficCar:
		_enter_hijacked((_nearby_vehicle as TrafficCar).hijack())
	elif _nearby_vehicle is PoliceCar:
		_enter_hijacked((_nearby_vehicle as PoliceCar).hijack())


func _enter_hijacked(stolen: SedanBase) -> void:
	if stolen == null:
		return
	_nearby_vehicle = null
	_enter_vehicle(stolen)


func _on_recoil_kicked(pitch_radians: float, yaw_radians: float) -> void:
	# El retroceso levanta la vista (resta pitch) y se recupera en _process; el
	# desvío lateral es pequeño y permanente, como al disparar de verdad.
	_recoil_pitch += pitch_radians
	shake(pitch_radians * shot_shake_per_recoil, shot_shake_duration)
	_target_yaw = wrapf(_target_yaw + yaw_radians, -PI, PI)


func _on_aim_assist_device_changed(is_active: bool) -> void:
	_has_aim_assist_device = is_active
	_assist_target = null


func _on_player_damaged(_amount: float) -> void:
	if not is_in_vehicle():
		shake(damage_shake_intensity, damage_shake_duration)


func _on_vehicle_exploded(vehicle: Node3D, center: Vector3) -> void:
	if vehicle == _current_vehicle:
		_exit_vehicle()
		var away: Vector3 = global_position - center
		away.y = 0.0
		velocity = away.normalized() * EXPLOSION_EJECT_SPEED + Vector3.UP * EXPLOSION_EJECT_LIFT
	if not is_in_vehicle():
		shake(CameraShake.get_explosion_intensity(center.distance_to(global_position)), CameraShake.EXPLOSION_DURATION)


func _on_player_busted(_reason: String, _fine: int) -> void:
	if is_in_vehicle():
		_exit_vehicle()
	var respawn: Transform3D = safe_point.global_transform if safe_point != null else _start_transform
	global_position = respawn.origin
	velocity = Vector3.ZERO
	_recoil_pitch = 0.0
	var forward: Vector3 = -respawn.basis.z
	var heading: float = atan2(-forward.x, -forward.z)
	_target_yaw = heading
	_camera_pivot.rotation.y = heading
	_visual_pivot.rotation.y = heading


func _on_player_near_vehicle(vehicle: Node3D, is_near: bool) -> void:
	if not (vehicle is SedanBase or vehicle is TrafficCar or vehicle is PoliceCar):
		return
	if is_near:
		_nearby_vehicle = vehicle
	elif _nearby_vehicle == vehicle:
		_nearby_vehicle = null
