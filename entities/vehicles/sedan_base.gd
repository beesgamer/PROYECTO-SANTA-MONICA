class_name SedanBase
extends VehicleBody3D
## Sedán arcade (Sprint 2; atropellos y uso como coche robado en el Sprint 4).
##
## Orientación: el frente del coche es -Z (igual que el jugador) y el lado del
## conductor es -X. VehicleBody3D empuja hacia +Z con engine_force positivo y gira
## a la izquierda con steering positivo; por eso "adelante" usa fuerza negativa y
## la dirección se invierte respecto a la entrada (steer +1 = derecha).
##
## Entrada (solo cuando lo conduce el jugador):
##   Teclado y mando: acciones vehicle_* del InputMap (gatillos y stick analógicos).
##   Cámara: EventBus.camera_look_dragged (ratón, stick derecho o dedo).
##   Táctil opcional: EventBus.vehicle_controls_updated / vehicle_handbrake_changed.
##
## Se activa al recibir EventBus.player_entered_vehicle con `vehicle == self` y se
## desactiva con player_exited_vehicle. DoorZone emite player_near_vehicle para
## los cuerpos del grupo "player".
##
## Capas: collision_layer = PhysicsLayers.VEHICLES, mask = WORLD | VEHICLES. No choca
## con peatones: mientras lo conduce el jugador, un sensor creado en _ready()
## (PedestrianSensor) llama a take_damage_from() de los peatones que toca, con daño
## proporcional a la velocidad (atropello).
##
## Arte: todo lo visible cuelga de ArtRoot (o de art_root_override) y lo maneja
## VehicleArt: luces de freno, inclinación y ruedas, que copian a las VehicleWheel3D.
##
## Choques: solo cuentan los contactos reales (body_entered) con una velocidad de
## impacto, medida contra la superficie golpeada, mayor que crash_min_impact_speed:
## sacuden la cámara (shake()), sueltan chispas y emiten EventBus.vehicle_crashed.
## Frenar, rozar o rodar por el suelo no cuenta. Si el otro cuerpo tiene
## receive_impact() (tráfico), recibe parte de la velocidad.
##
## Frenado: con el freno pisado yendo hacia delante, además del freno de las ruedas se
## amortigua linear_velocity con impulsos (brake_assist); nunca se asigna la velocidad,
## porque eso borraría el empuje de la suspensión y el coche se hundiría. La reversa solo entra tras quedarse parado
## reverse_delay segundos. Con freno de mano no hay ayuda: permite derrapar.
## Dirección: volante rápido y cerrado a baja velocidad, estable a alta, y
## auto-centrado al soltar. Faro: VehicleHeadlight, en marcha mientras lo conducen.
##
## Pool de coches robados (lo usan TrafficCar, PoliceCar y PopulationManager): park_hidden()
## lo saca de la física y lo oculta; spawn_at() lo reaparece con una velocidad.
##
## Nodos requeridos (definidos en res://entities/vehicles/sedan_base.tscn):
##   SedanBase (VehicleBody3D)
##   ├── CollisionShape3D
##   ├── ArtRoot (Node3D) ← arte sustituible, ver res://docs/ART_PIPELINE.md
##   ├── HeadlightSpot (VehicleHeadlight), TaillightOmni (VehicleTaillight)
##   ├── VehicleHealth (VehicleHealth) ← salud, humo y explosión
##   ├── WheelFL, WheelFR (dirección), WheelRL, WheelRR (tracción) : VehicleWheel3D
##   ├── CameraPivot (Node3D) → SpringArm3D → Camera3D
##   ├── DoorZone (Area3D) → CollisionShape3D (SphereShape3D)
##   ├── ExitPoint (Marker3D)
##   ├── PedestrianSensor (Area3D) → CollisionShape3D   ← creado en _ready(), no crear a mano
##   ├── CrashSparks (CPUParticles3D)                    ← creado en _ready(), no crear a mano
##   └── DustParticles (CPUParticles3D)                 ← creado en _ready(), no crear a mano

const PLAYER_GROUP: StringName = &"player"
## Velocidad (m/s) por debajo de la cual el freno pasa a ser reversa.
const REVERSE_ENGAGE_SPEED: float = 1.0
## Velocidad (m/s) a partir de la cual la cámara vuelve sola detrás del coche.
const CAMERA_RECENTER_MIN_SPEED: float = 2.0
const INPUT_EPSILON: float = 0.01
## Caja del sensor de atropellos: algo mayor que la carrocería.
const PEDESTRIAN_SENSOR_SIZE: Vector3 = Vector3(2.2, 1.4, 4.7)
const PEDESTRIAN_SENSOR_HEIGHT: float = 0.85
const DUST_PARTICLE_COUNT: int = 14
## Parte de la velocidad de impacto que el coche conserva al embestir tráfico.
## Sacudida (m) por cada m/s al atropellar.
const RUN_OVER_SHAKE_PER_MPS: float = 0.003
const PUSH_KEEP_RATIO: float = 0.45
const MAX_CONTACTS: int = 8
## Coches conducibles del nivel (PopulationManager devuelve a su sitio los destruidos).
const GROUP: StringName = &"sedans"
## Velocidad (m/s) y segundos quieto con los que un coche estacionado se duerme.
## Base (m) de la caja de colisión e inercia (kg·m²) del sedán: los demás modelos las conservan para
## que la suspensión calibrada responda igual.
const COLLISION_BOTTOM: float = 0.455
const SEDAN_INERTIA: Vector3 = Vector3(3913.93, 2023.25, 2575.18)
const PARK_SLEEP_SPEED: float = 0.25
const PARK_SLEEP_DELAY: float = 0.4
## Salto (m/s) y vuelco (rad/s) del chasis al explotar.
const WRECK_JUMP_SPEED: float = 4.5
const WRECK_ROLL_SPEED: float = 0.9
const SPARK_COUNT: int = 12
const DUST_COLOR: Color = Color(0.72, 0.66, 0.56, 0.4)

## Aspecto y medidas; null = sedán. Se asigna antes de entrar al árbol. Trae su propio manejo.
@export var model: VehicleModel
## Arte alternativo (p. ej. PoliceArtRoot). Vacío = el nodo ArtRoot.
@export var art_root_override: Node3D

@export_group("Motor")
## Fuerza de motor hacia adelante (≈7.5 m/s² con 1200 kg).
@export var engine_power: float = 5000.0
@export var reverse_power: float = 2600.0
## Multiplicador de fuerza a velocidad 0 (arranque más vivo); baja a 1 a máxima velocidad.
@export var launch_boost: float = 1.35
@export var max_forward_speed: float = 28.0
@export var max_reverse_speed: float = 8.0
@export var brake_force: float = 60.0
## Deceleración extra (m/s²) aplicada a linear_velocity al frenar hacia delante.
@export var brake_assist: float = 14.0
## Segundos parado con el freno pisado antes de engranar la reversa.
@export var reverse_delay: float = 0.2
## Freno ligero sin pedales: el coche pierde velocidad poco a poco.
@export var coast_brake: float = 1.5
## Freno de estacionamiento cuando nadie conduce.
@export var parked_brake: float = 60.0

@export_group("Dirección")
## Ángulo máximo de las ruedas (rad) parado y a alta velocidad.
@export var max_steer_low_speed: float = 0.65
@export var max_steer_high_speed: float = 0.07
## Velocidad (m/s) a la que se alcanza max_steer_high_speed.
@export var steer_falloff_speed: float = 26.0
## Rapidez (rad/s) al girar el volante, parado y a alta velocidad.
@export var steer_speed_low: float = 3.6
@export var steer_speed_high: float = 1.4
## Rapidez (rad/s) del auto-centrado al soltar o invertir la dirección.
@export var steer_return_speed: float = 7.0

@export_group("Estabilidad")
## Corrige el giro (yaw) hacia el que pide el volante para evitar trompos.
## Se desactiva con el freno de mano para permitir derrapes. 0 = desactivado.
@export var stability_assist: float = 7.0

@export_group("Freno de mano")
@export var handbrake_force: float = 20.0
## Agarre de las ruedas traseras con freno de mano (menor = más derrape).
@export var handbrake_rear_friction: float = 1.4

@export_group("Atropellos")
## Velocidad mínima (m/s) para dañar a un peatón.
@export var run_over_min_speed: float = 1.5
## Daño por cada m/s de velocidad (≈7 m/s mata a un peatón de 50 de salud).
@export var run_over_damage_per_mps: float = 7.0

@export_group("Cámara")
@export var look_sensitivity_degrees: float = 0.25
@export var camera_smoothing: float = 7.0
## Pitch en grados: positivo = cámara elevada mirando hacia abajo.
@export var min_pitch_degrees: float = -10.0
@export var max_pitch_degrees: float = 50.0
@export var initial_pitch_degrees: float = 12.0
## Segundos sin tocar la cámara antes de que vuelva detrás del coche.
@export var camera_recenter_delay: float = 1.5
## Rad/s con los que la cámara vuelve detrás del coche.
@export var camera_recenter_speed: float = 2.0

@export_group("Derrape")
## Velocidad lateral (m/s) a partir de la cual las ruedas traseras levantan polvo.
@export var dust_min_slip_speed: float = 2.5
## Velocidad (m/s) mínima para que el freno de mano levante polvo.
@export var dust_min_handbrake_speed: float = 4.0

@export_group("Sacudida de cámara")
## Multiplica todas las sacudidas (0 = desactivadas).
@export_range(0.0, 2.0) var shake_scale: float = 1.0
## Velocidad (m/s) contra la superficie golpeada a partir de la cual es un choque.
@export var crash_min_impact_speed: float = 6.0
## Velocidad de impacto mínima para empujar a un coche de tráfico.
@export var push_min_impact_speed: float = 2.0
## Metros de sacudida por cada m/s de impacto, y su tope.
@export var crash_shake_per_mps: float = 0.02
@export var crash_shake_max: float = 0.3
@export var crash_shake_duration: float = 0.35
@export var damage_shake_intensity: float = 0.08
@export var damage_shake_duration: float = 0.25

var _is_driven: bool = false
var _touch_throttle: float = 0.0
var _touch_brake: float = 0.0
var _touch_steer: float = 0.0
var _touch_handbrake: bool = false
var _rear_default_friction: float = 0.0
var _wheelbase: float = 2.7
var _camera_offset: Vector3 = Vector3.ZERO
var _look_yaw_offset: float = 0.0
var _look_pitch: float = 0.0
var _time_since_look: float = 0.0
var _player_near: bool = false
var _pedestrian_sensor: Area3D
var _previous_velocity: Vector3 = Vector3.ZERO
var _previous_forward_speed: float = 0.0
var _art: VehicleArt
var _wheels: Array[VehicleWheel3D] = []
var _sparks: CPUParticles3D
var _reverse_timer: float = 0.0
var _parked_time: float = 0.0
var _camera_shake: CameraShake
var _dust: CPUParticles3D

@onready var _wheel_fl: VehicleWheel3D = $WheelFL
@onready var _wheel_fr: VehicleWheel3D = $WheelFR
@onready var _wheel_rl: VehicleWheel3D = $WheelRL
@onready var _wheel_rr: VehicleWheel3D = $WheelRR
@onready var _camera_pivot: Node3D = $CameraPivot
@onready var _spring_arm: SpringArm3D = $CameraPivot/SpringArm3D
@onready var _camera: Camera3D = $CameraPivot/SpringArm3D/Camera3D
@onready var _door_zone: Area3D = $DoorZone
@onready var _exit_point: Marker3D = $ExitPoint
@onready var _art_root: Node3D = $ArtRoot
@onready var _headlight: VehicleHeadlight = $HeadlightSpot
@onready var _health: VehicleHealth = $VehicleHealth
@onready var _taillight_omni: VehicleTaillight = $TaillightOmni


func _ready() -> void:
	_rear_default_friction = _wheel_rl.wheel_friction_slip
	_wheelbase = maxf(absf(_wheel_fl.position.z - _wheel_rl.position.z), 0.1)
	if model != null:  # Coches altos o largos: la cámara se aparta lo justo.
		_camera_pivot.position.y += maxf(model.height - 1.43, 0.0) * 0.6
		_spring_arm.spring_length += maxf(model.half_length - 2.15, 0.0) * 2.0
	_look_pitch = deg_to_rad(clampf(initial_pitch_degrees, min_pitch_degrees, max_pitch_degrees))

	# El pivote de cámara sigue la posición del coche pero no su balanceo.
	_camera_offset = _camera_pivot.position
	_camera_pivot.top_level = true
	_spring_arm.add_excluded_object(get_rid())
	_snap_camera()

	_wheels = [_wheel_fl, _wheel_fr, _wheel_rl, _wheel_rr]
	_art = VehicleArt.new(self, art_root_override if art_root_override != null else _art_root, _taillight_omni, model)
	if model != null:
		_fit_model()
	_headlight.set_lenses(_art.get_headlight_lenses())
	_headlight.lit_changed.connect(_art.set_tail_lights)
	_health.setup(self, _art)
	_health.critical_reached.connect(_on_critical_reached)
	_health.wrecked.connect(_on_wrecked)
	add_to_group(GROUP)
	EventBus.vehicle_exploded.connect(_on_vehicle_exploded)
	max_contacts_reported = MAX_CONTACTS
	body_entered.connect(_on_body_entered)
	_camera_shake = CameraShake.new(_camera)
	_build_pedestrian_sensor()
	_build_dust()
	_build_sparks()
	_door_zone.body_entered.connect(_on_door_zone_body_entered)
	_door_zone.body_exited.connect(_on_door_zone_body_exited)
	EventBus.player_entered_vehicle.connect(_on_player_entered_vehicle)
	EventBus.player_exited_vehicle.connect(_on_player_exited_vehicle)
	EventBus.vehicle_controls_updated.connect(_on_vehicle_controls_updated)
	EventBus.vehicle_handbrake_changed.connect(_on_vehicle_handbrake_changed)
	EventBus.camera_look_dragged.connect(_on_camera_look_dragged)
	EventBus.player_damaged.connect(_on_player_damaged)

	_set_driven(false)
	ArtUtils.set_dynamic_gi(self)


func _physics_process(delta: float) -> void:
	_update_body_motion(delta)
	if not _is_driven:
		_hold_parked(delta)
		return

	var throttle: float = maxf(_touch_throttle, Input.get_action_strength(&"vehicle_accelerate"))
	var brake_input: float = maxf(_touch_brake, Input.get_action_strength(&"vehicle_brake"))
	var steer_input: float = clampf(
		_touch_steer + Input.get_axis(&"vehicle_steer_left", &"vehicle_steer_right"), -1.0, 1.0
	)
	var handbrake: bool = _touch_handbrake or Input.is_action_pressed(&"vehicle_handbrake")

	if sleeping and (throttle > 0.0 or brake_input > 0.0 or absf(steer_input) > INPUT_EPSILON):
		sleeping = false

	var forward_speed: float = get_forward_speed()
	var drive_force: float = 0.0  # Positivo = adelante.
	var wheel_brake: float = 0.0

	var is_braking_forward: bool = brake_input > 0.0 and forward_speed > REVERSE_ENGAGE_SPEED
	if is_braking_forward:
		_reverse_timer = reverse_delay
	else:
		_reverse_timer = maxf(_reverse_timer - delta, 0.0)

	if brake_input > 0.0 and (is_braking_forward or _reverse_timer > 0.0):
		wheel_brake = brake_input * brake_force
		if not handbrake and _is_on_ground():
			_apply_brake_assist(brake_input, delta)
	elif brake_input > 0.0 and throttle <= 0.0:
		if -forward_speed < max_reverse_speed:
			drive_force = -brake_input * reverse_power
	elif throttle > 0.0:
		if forward_speed < max_forward_speed:
			var speed_ratio: float = clampf(forward_speed / max_forward_speed, 0.0, 1.0)
			drive_force = throttle * engine_power * lerpf(launch_boost, 1.0, speed_ratio)
		if forward_speed < -REVERSE_ENGAGE_SPEED:
			wheel_brake = brake_force  # Acelerar yendo en reversa frena primero.
	else:
		wheel_brake = coast_brake

	engine_force = -drive_force
	_wheel_fl.brake = wheel_brake
	_wheel_fr.brake = wheel_brake
	var rear_brake: float = maxf(wheel_brake, handbrake_force) if handbrake else wheel_brake
	_wheel_rl.brake = rear_brake
	_wheel_rr.brake = rear_brake
	var rear_friction: float = handbrake_rear_friction if handbrake else _rear_default_friction
	_wheel_rl.wheel_friction_slip = rear_friction
	_wheel_rr.wheel_friction_slip = rear_friction

	_art.set_brake_lights(brake_input > 0.0 or handbrake)
	_update_dust(handbrake, forward_speed)

	# Dirección: menos ángulo cuanto más rápido (curva raíz: el ángulo cae pronto
	# a velocidad media para evitar trompos), y movimiento suave del volante.
	var speed_factor: float = sqrt(clampf(absf(forward_speed) / steer_falloff_speed, 0.0, 1.0))
	var max_steer: float = lerpf(max_steer_low_speed, max_steer_high_speed, speed_factor)
	var target_steering: float = -steer_input * max_steer
	var is_turning_in: bool = absf(target_steering) > absf(steering) and target_steering * steering >= 0.0
	var rate: float = lerpf(steer_speed_low, steer_speed_high, speed_factor) if is_turning_in else steer_return_speed
	steering = move_toward(steering, target_steering, rate * delta)

	if not handbrake and stability_assist > 0.0 and _is_on_ground():
		_apply_stability_assist(forward_speed)


## Estacionado en cuesta, el freno de las ruedas deja que resbale unos cm por segundo. Al
## quedar quieto se duerme: no se mueve, pero un golpe lo despierta.
func _hold_parked(delta: float) -> void:
	if sleeping or not _is_on_ground() or linear_velocity.length() > PARK_SLEEP_SPEED:
		_parked_time = 0.0
		return
	_parked_time += delta
	if _parked_time >= PARK_SLEEP_DELAY:
		_parked_time = 0.0
		sleeping = true


func _process(delta: float) -> void:
	_camera_shake.update(delta)
	_time_since_look += delta
	if _time_since_look > camera_recenter_delay and absf(get_forward_speed()) > CAMERA_RECENTER_MIN_SPEED:
		_look_yaw_offset = move_toward(_look_yaw_offset, 0.0, camera_recenter_speed * delta)

	_camera_pivot.global_position = global_transform * _camera_offset
	var weight: float = 1.0 - exp(-camera_smoothing * delta)
	var pivot_rotation: Vector3 = _camera_pivot.rotation
	pivot_rotation.y = lerp_angle(pivot_rotation.y, get_heading_yaw() + _look_yaw_offset, weight)
	pivot_rotation.x = lerpf(pivot_rotation.x, -_look_pitch, weight)
	pivot_rotation.z = 0.0
	_camera_pivot.rotation = pivot_rotation


## Inclina la carrocería y coloca las ruedas visuales. También corre aparcado: así
## vuelve a enderezarse. Guarda la velocidad previa al paso de física para los choques.
func _update_body_motion(delta: float) -> void:
	var forward_speed: float = get_forward_speed()
	var acceleration: float = (forward_speed - _previous_forward_speed) / delta
	_art.update_lean(delta, acceleration, forward_speed, angular_velocity.y)
	_art.sync_physical_wheels(_wheels)
	_previous_velocity = linear_velocity
	_previous_forward_speed = forward_speed


func _update_dust(handbrake: bool, forward_speed: float) -> void:
	var slip_speed: float = absf(linear_velocity.dot(global_basis.x))
	var is_sliding: bool = slip_speed > dust_min_slip_speed
	is_sliding = is_sliding or (handbrake and absf(forward_speed) > dust_min_handbrake_speed)
	_dust.emitting = is_sliding and _is_on_ground()


## Frenado asistido: resta velocidad horizontal sin pasarse de 0. Es un impulso y no
## una asignación a linear_velocity, que anularía la fuerza de la suspensión.
func _apply_brake_assist(brake_input: float, delta: float) -> void:
	var horizontal: Vector3 = Vector3(linear_velocity.x, 0.0, linear_velocity.z)
	var slowed: Vector3 = horizontal.move_toward(Vector3.ZERO, brake_assist * brake_input * delta)
	apply_central_impulse((slowed - horizontal) * mass)


func _apply_stability_assist(forward_speed: float) -> void:
	# Giro esperado según el modelo de bicicleta (steering positivo = izquierda = yaw positivo).
	var expected_yaw_rate: float = forward_speed * tan(steering) / _wheelbase
	var yaw_error: float = angular_velocity.y - expected_yaw_rate
	apply_torque(Vector3.UP * (-yaw_error * stability_assist * mass))


func _is_on_ground() -> bool:
	return _wheel_rl.is_in_contact() or _wheel_rr.is_in_contact()


## Velocidad a lo largo del frente del coche (positiva = hacia adelante).
func get_forward_speed() -> float:
	return linear_velocity.dot(-global_basis.z)


## Yaw (rad) que lleva -Z al frente del coche, ignorando su inclinación.
func get_heading_yaw() -> float:
	var forward: Vector3 = -global_basis.z
	return atan2(-forward.x, -forward.z)


## Posición global donde aparece el jugador al bajarse.
func get_exit_position() -> Vector3:
	return _exit_point.global_position


## Sacude la cámara del coche: intensity en metros, duration en segundos.
func shake(intensity: float, duration: float) -> void:
	_camera_shake.start(intensity * shake_scale, duration)


func is_driven() -> bool:
	return _is_driven


## Balas del jugador (WeaponSystem).
func take_damage_from(amount: float, _from_position: Vector3) -> void:
	_health.apply_bullet(amount, true)


## Balas que no son del jugador (policía).
func take_damage(amount: float) -> void:
	_health.apply_bullet(amount, false)


func get_vehicle_health() -> VehicleHealth:
	return _health


## Pinta la carrocería (material compartido por color: MaterialLibrary).
func _fit_model() -> void:
	model.fit_box($CollisionShape3D as CollisionShape3D, COLLISION_BOTTOM)
	_apply_handling()
	_headlight.position = Vector3(0.0, model.headlight_position.y + 0.53, -model.half_length - 0.1)
	_taillight_omni.position.z = model.half_length + 0.6
	_health.hood_offset = Vector3(0.0, model.hood_height, -1.5)
	set_paint_color(model.get_color(0))


## Manejo del modelo: factores sobre los valores del sedán. Fuerzas y frenos crecen con la masa para
## que la aceleración la decida el factor y no el peso.
func _apply_handling() -> void:
	var weight: float = model.mass / mass
	mass = model.mass
	inertia = SEDAN_INERTIA * weight
	engine_power *= weight * model.acceleration
	reverse_power *= weight * model.acceleration
	max_forward_speed *= model.top_speed
	brake_force *= weight * model.braking
	coast_brake *= weight
	parked_brake *= weight
	handbrake_force *= weight
	brake_assist *= model.braking
	max_steer_low_speed *= model.steering
	max_steer_high_speed *= model.steering
	steer_speed_low *= model.steering_speed
	steer_speed_high *= model.steering_speed
	handbrake_rear_friction *= model.rear_grip
	_rear_default_friction *= model.rear_grip
	_wheel_rl.wheel_friction_slip = _rear_default_friction
	_wheel_rr.wheel_friction_slip = _rear_default_friction
	_wheel_fl.wheel_friction_slip *= model.front_grip
	_wheel_fr.wheel_friction_slip *= model.front_grip


## Cuánto patinan las llantas, de 0 a 1 (rechinido de SoundDirector).
func get_skid() -> float:
	if not _is_driven or not _is_on_ground():
		return 0.0
	var slip: float = smoothstep(1.8, 6.0, absf(linear_velocity.dot(global_basis.x)))
	var is_locked: bool = _touch_handbrake or Input.is_action_pressed(&"vehicle_handbrake")
	if is_locked:
		slip = maxf(slip, smoothstep(3.0, 9.0, absf(get_forward_speed())) * 0.8)
	return slip


func set_paint_color(color: Color) -> void:
	_art.set_paint(color)


## Saca el coche de la física y lo oculta (pool de coches robados).
func park_hidden() -> void:
	if _is_driven:
		return
	if _player_near:
		_player_near = false
		EventBus.player_near_vehicle.emit(self, false)
	linear_velocity = Vector3.ZERO
	angular_velocity = Vector3.ZERO
	_health.restore()
	_art.reset()
	visible = false
	process_mode = Node.PROCESS_MODE_DISABLED


## Devuelve el coche a la física en `spawn_transform` con `initial_velocity`.
func spawn_at(spawn_transform: Transform3D, initial_velocity: Vector3) -> void:
	process_mode = Node.PROCESS_MODE_INHERIT
	visible = true
	_health.restore()
	global_transform = spawn_transform
	linear_velocity = initial_velocity
	_previous_velocity = initial_velocity
	_previous_forward_speed = initial_velocity.dot(-spawn_transform.basis.z)
	angular_velocity = Vector3.ZERO
	sleeping = false
	_snap_camera()


func is_parked_hidden() -> bool:
	return process_mode == Node.PROCESS_MODE_DISABLED


func _build_pedestrian_sensor() -> void:
	_pedestrian_sensor = Area3D.new()
	_pedestrian_sensor.name = "PedestrianSensor"
	_pedestrian_sensor.collision_layer = 0
	_pedestrian_sensor.collision_mask = PhysicsLayers.PEDESTRIANS
	_pedestrian_sensor.monitorable = false
	_pedestrian_sensor.monitoring = false
	_pedestrian_sensor.position = Vector3(0.0, PEDESTRIAN_SENSOR_HEIGHT, 0.0)
	var shape: CollisionShape3D = CollisionShape3D.new()
	var box: BoxShape3D = BoxShape3D.new()
	box.size = PEDESTRIAN_SENSOR_SIZE
	if model != null:
		box.size.z = model.half_length * 2.0 + 0.4
	shape.shape = box
	_pedestrian_sensor.add_child(shape)
	add_child(_pedestrian_sensor)
	_pedestrian_sensor.body_entered.connect(_on_pedestrian_sensor_body_entered)


func _build_dust() -> void:
	_dust = CPUParticles3D.new()
	_dust.name = "DustParticles"
	_dust.emitting = false
	_dust.amount = DUST_PARTICLE_COUNT
	_dust.lifetime = 0.7
	_dust.local_coords = false  # La nube se queda en la calle cuando el coche avanza.
	_dust.mesh = MaterialLibrary.get_dust_mesh()
	# Cada bocanada con su giro y creciendo al subir.
	_dust.angle_min = -180.0
	_dust.angle_max = 180.0
	_dust.scale_amount_curve = MaterialLibrary.get_growth_curve()
	_dust.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_dust.visibility_range_end = 60.0
	_dust.position = Vector3(0.0, 0.2, _wheel_rl.position.z)
	_dust.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
	_dust.emission_box_extents = Vector3(absf(_wheel_rl.position.x), 0.05, 0.2)
	_dust.direction = Vector3.UP
	_dust.spread = 50.0
	_dust.gravity = Vector3(0.0, 0.4, 0.0)
	_dust.initial_velocity_min = 0.4
	_dust.initial_velocity_max = 1.2
	_dust.scale_amount_min = 0.7
	_dust.scale_amount_max = 1.5
	_dust.color = DUST_COLOR
	var fade: Gradient = Gradient.new()
	fade.set_color(0, Color(1.0, 1.0, 1.0, 1.0))
	fade.set_color(1, Color(1.0, 1.0, 1.0, 0.0))
	_dust.color_ramp = fade
	add_child(_dust)


func _build_sparks() -> void:
	_sparks = CPUParticles3D.new()
	_sparks.name = "CrashSparks"
	_sparks.top_level = true
	_sparks.emitting = false
	_sparks.one_shot = true
	_sparks.explosiveness = 1.0
	_sparks.amount = SPARK_COUNT
	_sparks.lifetime = 0.35
	_sparks.local_coords = false
	_sparks.mesh = MaterialLibrary.get_spark_mesh()
	_sparks.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_sparks.direction = Vector3.UP
	_sparks.spread = 80.0
	_sparks.gravity = Vector3(0.0, -12.0, 0.0)
	_sparks.initial_velocity_min = 2.0
	_sparks.initial_velocity_max = 6.0
	add_child(_sparks)


func _set_driven(is_driven: bool) -> void:
	_is_driven = is_driven
	_touch_throttle = 0.0
	_touch_brake = 0.0
	_touch_steer = 0.0
	_touch_handbrake = false
	_reverse_timer = 0.0
	_headlight.set_main(is_driven)
	_headlight.set_powered(is_driven)
	set_deferred(&"contact_monitor", is_driven)
	set_process(is_driven)
	_pedestrian_sensor.set_deferred(&"monitoring", is_driven)
	_wheel_rl.wheel_friction_slip = _rear_default_friction
	_wheel_rr.wheel_friction_slip = _rear_default_friction

	if is_driven:
		sleeping = false
		_look_yaw_offset = 0.0
		_snap_camera()
		_camera.make_current()
	else:
		engine_force = 0.0
		steering = 0.0
		_art.set_brake_lights(false)
		_dust.emitting = false
		_camera_shake.stop()
		for wheel: VehicleWheel3D in [_wheel_fl, _wheel_fr, _wheel_rl, _wheel_rr]:
			wheel.brake = parked_brake


func _snap_camera() -> void:
	_camera_pivot.global_position = global_transform * _camera_offset
	_camera_pivot.rotation = Vector3(-_look_pitch, get_heading_yaw() + _look_yaw_offset, 0.0)


func _apply_look(relative: Vector2) -> void:
	var sensitivity: float = deg_to_rad(look_sensitivity_degrees)
	_look_yaw_offset = wrapf(_look_yaw_offset - relative.x * sensitivity, -PI, PI)
	_look_pitch = clampf(
		_look_pitch + relative.y * sensitivity,
		deg_to_rad(min_pitch_degrees),
		deg_to_rad(max_pitch_degrees)
	)
	_time_since_look = 0.0


func _on_door_zone_body_entered(body: Node3D) -> void:
	if body.is_in_group(PLAYER_GROUP) and not _health.is_disabled():
		_player_near = true
		EventBus.player_near_vehicle.emit(self, true)


func _on_door_zone_body_exited(body: Node3D) -> void:
	if body.is_in_group(PLAYER_GROUP):
		_player_near = false
		EventBus.player_near_vehicle.emit(self, false)


## Contacto nuevo: decide si fue un choque por la velocidad contra la superficie.
func _on_body_entered(body: Node) -> void:
	# Un cuerpo atropellado son 14 huesos físicos: cada uno contaba como un choque contra un muro.
	if not _is_driven or body is PhysicalBone3D:
		return
	var other: Node3D = body as Node3D
	if other == null:
		return
	var relative: Vector3 = _previous_velocity - _get_body_velocity(other)
	var normal: Vector3 = -relative.normalized()
	var point: Vector3 = global_position.lerp(other.global_position, 0.5)
	var state: PhysicsDirectBodyState3D = PhysicsServer3D.body_get_direct_state(get_rid())
	for index: int in state.get_contact_count():
		if state.get_contact_collider_object(index) == body:
			normal = state.get_contact_local_normal(index)
			point = state.get_contact_collider_position(index)
			break
	var impact_speed: float = -relative.dot(normal)
	if impact_speed >= push_min_impact_speed and other.has_method(&"receive_impact"):
		var push: Vector3 = Vector3(-normal.x, 0.0, -normal.z) * impact_speed
		other.call(&"receive_impact", push, point)
		apply_central_impulse(push * PUSH_KEEP_RATIO * mass)  # No frena como contra un muro.
	if impact_speed < crash_min_impact_speed:
		return
	_health.apply_crash(impact_speed, false)
	var other_health: VehicleHealth = VehicleHealth.of(other)
	if other_health != null:
		other_health.apply_crash(impact_speed, true)
	shake(minf(impact_speed * crash_shake_per_mps, crash_shake_max), crash_shake_duration)
	_sparks.global_position = point
	_sparks.restart()
	EventBus.vehicle_crashed.emit(self, point, impact_speed)


func _get_body_velocity(body: Node3D) -> Vector3:
	var rigid: RigidBody3D = body as RigidBody3D
	if rigid != null:
		return rigid.linear_velocity
	var character: CharacterBody3D = body as CharacterBody3D
	if character != null:
		return character.velocity
	var traffic_car: TrafficCar = body as TrafficCar
	return traffic_car.get_velocity() if traffic_car != null else Vector3.ZERO


## A punto de explotar: nadie puede subir; quien conduce todavía puede bajar.
func _on_critical_reached(_is_player_fault: bool) -> void:
	if _player_near:
		_player_near = false
		EventBus.player_near_vehicle.emit(self, false)
	if _is_driven:
		EventBus.subtitle_requested.emit("¡El coche va a explotar! ¡Bájate!", _health.critical_time)


## El chasis salta y se ladea. La luz y los mandos los apaga _set_driven(false) cuando
## el jugador sale despedido.
func _on_wrecked() -> void:
	sleeping = false
	apply_central_impulse(Vector3.UP * WRECK_JUMP_SPEED * mass)
	angular_velocity += global_basis.z * randf_range(-WRECK_ROLL_SPEED, WRECK_ROLL_SPEED)


func _on_vehicle_exploded(vehicle: Node3D, center: Vector3) -> void:
	if _is_driven and vehicle != self:
		shake(CameraShake.get_explosion_intensity(center.distance_to(global_position)), CameraShake.EXPLOSION_DURATION)


func _on_pedestrian_sensor_body_entered(body: Node3D) -> void:
	var speed: float = linear_velocity.length()
	if speed < run_over_min_speed or not body.has_method(&"take_damage_from"):
		return
	body.call(&"take_damage_from", speed * run_over_damage_per_mps, global_position)
	_health.apply_run_over(speed)
	shake(minf(speed * RUN_OVER_SHAKE_PER_MPS, crash_shake_max * 0.4), crash_shake_duration * 0.6)


func _on_player_entered_vehicle(vehicle: Node3D) -> void:
	if vehicle == self:
		_set_driven(true)


func _on_player_exited_vehicle(vehicle: Node3D) -> void:
	if vehicle == self:
		_set_driven(false)


func _on_player_damaged(_amount: float) -> void:
	if _is_driven:
		shake(damage_shake_intensity, damage_shake_duration)


func _on_vehicle_controls_updated(throttle: float, brake_amount: float, steer: float) -> void:
	if not _is_driven:
		return
	_touch_throttle = clampf(throttle, 0.0, 1.0)
	_touch_brake = clampf(brake_amount, 0.0, 1.0)
	_touch_steer = clampf(steer, -1.0, 1.0)


func _on_vehicle_handbrake_changed(is_engaged: bool) -> void:
	if _is_driven:
		_touch_handbrake = is_engaged


func _on_camera_look_dragged(relative: Vector2) -> void:
	if _is_driven:
		_apply_look(relative)
