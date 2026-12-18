extends Node
## Entrada de teclado, ratón y mando (Autoload "InputManager").
##
## Traduce las acciones del InputMap a las señales de EventBus que ya usaban los controles
## táctiles: jugador, armas y vehículos no saben de qué dispositivo viene la orden. Lo
## continuo (moverse, correr y los pedales) lo leen ellos mismos de sus acciones.
##
##   Acción         Teclado y ratón        Mando (Xbox / PlayStation)
##   move_*         WASD o flechas         stick izquierdo
##   look_*         ratón                  stick derecho
##   sprint         Shift                  A / Cruz (mantener)
##   jump           Espacio                X / Cuadrado
##   fire           clic izquierdo         RT / R2
##   aim            clic derecho           LT / L2
##   reload         R                      B / Círculo
##   interact       E                      Y / Triángulo
##   weapon_wheel   Tab o Q                LB / L1 (la atiende WeaponWheel)
##   pause          Esc                    Start
##   vehicle_*      WASD, Espacio y H      RT, LT, stick izquierdo, RB y L3 (sirena)
##
##   (pruebas)      , y . mueven el reloj media hora; la tecla a su derecha (- en español) lo para
##
## Ratón: capturado mientras se juega. Se libera con la rueda de armas, en pausa, al
## perder el foco de la ventana y con los controles táctiles visibles. Si se soltó por el
## foco, un clic dentro del juego lo vuelve a capturar (ese clic no dispara).
##
## Al volver de un menú o al subir y bajar de un coche, el gatillo que siga apretado no
## dispara hasta soltarlo.
##
## No declarar class_name: chocaría con el nombre del Autoload.

## Píxeles de giro (ver Player.look_sensitivity_degrees) por píxel de ratón.
const MOUSE_SENSITIVITY: float = 0.5
## Píxeles de giro por segundo con el stick a fondo (0.25°/px → 170°/s).
const STICK_LOOK_SPEED: Vector2 = Vector2(680.0, 420.0)
## Curva del stick: mayor = más precisión cerca del centro.
const STICK_CURVE: float = 1.8
## Parte de la velocidad de giro que queda al apuntar.
const AIM_LOOK_SCALE: float = 0.55
## Movimiento mínimo del stick para dar por hecho que se juega con mando.
const STICK_DETECT: float = 0.35
## Atajos de depuración: se añaden al InputMap al arrancar y solo en compilaciones de prueba.
const DEBUG_KEYS: Dictionary[StringName, Key] = {
	&"debug_time_back": KEY_COMMA,
	&"debug_time_forward": KEY_PERIOD,
	&"debug_time_freeze": KEY_SLASH,
}
## Horas que salta el reloj con cada pulsación.
const DEBUG_TIME_STEP: float = 0.5

## Último dispositivo usado.
var is_using_gamepad: bool = false

var _player: Node
var _is_driving: bool = false
var _is_wheel_open: bool = false
var _is_paused: bool = false
var _is_touch_visible: bool = false
var _has_focus: bool = true
var _is_fire_held: bool = false
var _is_aim_held: bool = false
var _needs_fire_release: bool = false
## Las pulsaciones del frame en que se cierra un menú son del menú.
var _resume_frame: int = 0


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	if OS.is_debug_build():
		_add_debug_actions()
	EventBus.player_ready.connect(_on_player_ready)
	EventBus.player_entered_vehicle.connect(_on_vehicle_changed.bind(true))
	EventBus.player_exited_vehicle.connect(_on_vehicle_changed.bind(false))
	EventBus.weapon_wheel_toggled.connect(_on_weapon_wheel_toggled)
	EventBus.weapon_changed.connect(_on_weapon_changed)
	EventBus.game_paused.connect(_on_game_paused)
	EventBus.touch_controls_toggled.connect(_on_touch_controls_toggled)


func _add_debug_actions() -> void:
	for action: StringName in DEBUG_KEYS:
		if InputMap.has_action(action):
			continue
		var key: InputEventKey = InputEventKey.new()
		key.physical_keycode = DEBUG_KEYS[action]
		InputMap.add_action(action)
		InputMap.action_add_event(action, key)


func _update_debug_time() -> void:
	if Input.is_action_just_pressed(&"debug_time_back"):
		EventBus.debug_time_shift_requested.emit(-DEBUG_TIME_STEP)
	if Input.is_action_just_pressed(&"debug_time_forward"):
		EventBus.debug_time_shift_requested.emit(DEBUG_TIME_STEP)
	if Input.is_action_just_pressed(&"debug_time_freeze"):
		EventBus.debug_time_freeze_requested.emit()


func _notification(what: int) -> void:
	if what == NOTIFICATION_APPLICATION_FOCUS_OUT:
		_has_focus = false
		_update_mouse_mode()


func _input(event: InputEvent) -> void:
	_detect_device(event)
	var button: InputEventMouseButton = event as InputEventMouseButton
	if button != null and button.pressed and not _has_focus:
		_has_focus = true  # Clic para volver al juego: captura el ratón y no dispara.
		_needs_fire_release = true
		_update_mouse_mode()
		return
	var motion: InputEventMouseMotion = event as InputEventMouseMotion
	if motion != null and is_gameplay_active() and not _is_touch_visible:
		_emit_look(motion.screen_relative * MOUSE_SENSITIVITY)


func _process(delta: float) -> void:
	if _player == null:
		return
	if Engine.get_process_frames() > _resume_frame and Input.is_action_just_pressed(&"pause") and not _is_wheel_open:
		EventBus.action_pause_pressed.emit()
		return
	_update_triggers()
	if not is_gameplay_active() or Engine.get_process_frames() <= _resume_frame:
		return

	if OS.is_debug_build():
		_update_debug_time()
	var stick: Vector2 = Input.get_vector(&"look_left", &"look_right", &"look_up", &"look_down")
	if stick != Vector2.ZERO:
		_emit_look(stick * pow(stick.length(), STICK_CURVE - 1.0) * STICK_LOOK_SPEED * delta)

	if Input.is_action_just_pressed(&"interact"):
		EventBus.action_interact_pressed.emit()
	elif _is_driving:
		if Input.is_action_just_pressed(&"vehicle_siren"):
			EventBus.action_siren_pressed.emit()
	else:
		if Input.is_action_just_pressed(&"jump"):
			EventBus.action_jump_pressed.emit()
		if Input.is_action_just_pressed(&"reload"):
			EventBus.action_reload_pressed.emit()


## true si la entrada va al juego y no a un menú.
func is_gameplay_active() -> bool:
	return _player != null and not _is_paused and not _is_wheel_open and _has_focus


## Los gatillos del mando son ejes: se leen cada frame y solo se avisa de los cambios.
func _update_triggers() -> void:
	var is_allowed: bool = is_gameplay_active() and not _is_driving
	var fire: bool = Input.is_action_pressed(&"fire")
	var aim: bool = Input.is_action_pressed(&"aim")
	if not is_allowed:
		_needs_fire_release = true
	_needs_fire_release = _needs_fire_release and fire
	# Con los controles táctiles el clic izquierdo emula un dedo, no el gatillo.
	if _is_touch_visible and not is_using_gamepad:
		fire = false
	_set_fire(fire and is_allowed and not _needs_fire_release)
	_set_aim(aim and is_allowed)


func _set_fire(is_held: bool) -> void:
	if is_held == _is_fire_held:
		return
	_is_fire_held = is_held
	if is_held:
		EventBus.action_fire_pressed.emit()
	else:
		EventBus.action_fire_released.emit()


func _set_aim(is_held: bool) -> void:
	if is_held == _is_aim_held:
		return
	_is_aim_held = is_held
	EventBus.action_aim_changed.emit(is_held)


func _emit_look(relative: Vector2) -> void:
	EventBus.camera_look_dragged.emit(relative * (AIM_LOOK_SCALE if _is_aim_held else 1.0))


func _detect_device(event: InputEvent) -> void:
	var is_gamepad: bool = event is InputEventJoypadButton
	var stick: InputEventJoypadMotion = event as InputEventJoypadMotion
	if stick != null:
		if absf(stick.axis_value) < STICK_DETECT:
			return
		is_gamepad = true
	elif not is_gamepad and not (event is InputEventKey or event is InputEventMouse):
		return
	if is_gamepad != is_using_gamepad:
		is_using_gamepad = is_gamepad
		EventBus.input_device_changed.emit(is_gamepad)


func _update_mouse_mode() -> void:
	var should_capture: bool = is_gameplay_active() and not _is_touch_visible
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED if should_capture else Input.MOUSE_MODE_VISIBLE


func _on_player_ready(player: Node3D) -> void:
	_player = player
	_is_driving = false
	_needs_fire_release = true
	player.tree_exiting.connect(_on_player_exiting, CONNECT_ONE_SHOT)
	_update_mouse_mode()


func _on_player_exiting() -> void:
	_player = null
	_set_fire(false)
	_set_aim(false)
	_update_mouse_mode()


func _on_vehicle_changed(_vehicle: Node3D, is_driving: bool) -> void:
	_is_driving = is_driving
	_needs_fire_release = true


func _on_weapon_wheel_toggled(is_open: bool) -> void:
	_is_wheel_open = is_open
	_resume_frame = Engine.get_process_frames()
	_needs_fire_release = true
	_update_mouse_mode()


func _on_weapon_changed(_weapon_slot: int, _weapon_name: String, _clip_ammo: int, _reserve_ammo: int) -> void:
	# Con el arma nueva, si se sigue apuntando hay que volver a avisar.
	if _is_aim_held:
		EventBus.action_aim_changed.emit(true)


func _on_game_paused(is_paused: bool) -> void:
	_is_paused = is_paused
	_resume_frame = Engine.get_process_frames()
	_needs_fire_release = true
	_update_mouse_mode()


func _on_touch_controls_toggled(is_visible: bool) -> void:
	_is_touch_visible = is_visible
	_update_mouse_mode()
