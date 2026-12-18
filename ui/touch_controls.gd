extends CanvasLayer
## Controles táctiles con contexto (a pie / conduciendo), construidos en _ready().
##
## Opcionales: el juego es de PC y consola, así que la escena arranca con `visible = false`.
## Para usarlos, poner `visible = true` en el nodo TouchControls (o por código): entonces el
## clic izquierdo emula un dedo e InputManager no captura el ratón.
##
## Botones de perfil bajo: círculo translúcido con un icono vectorial (VectorIcons), sin
## texto. Solo el botón contextual lleva debajo una palabra pequeña (SUBIR, ROBAR…). El
## área táctil de cada uno nunca baja de MIN_TOUCH_RADIUS aunque el dibujo sea menor.
##
## Siempre:
## - Mitad izquierda: joystick virtual flotante (aparece donde se toca).
##     A pie → EventBus.joystick_moved(direction) (longitud 0..1).
##     Conduciendo → su eje X es la dirección (steer) de vehicle_controls_updated.
## - Mitad derecha: área invisible (MOUSE_FILTER_PASS) que sigue un dedo por su
##   índice y emite EventBus.camera_look_dragged(relative).
## - Botón SUBIR/ROBAR/BAJAR: visible cerca de un coche o conduciendo (ROBAR junto
##   a un coche de tráfico con conductor o a una patrulla abandonada); emite EventBus.action_interact_pressed.
## A pie: SALTAR, CORRER (alterna sprint), DISPARAR (GOLPEAR con el puño; mantener
##   = ráfaga con SMG; arrastrar sobre él también mueve la cámara), APUNTAR (alterna
##   la vista sobre el hombro; también se puede arrastrar) y RECARGAR (solo con arma
##   de fuego) y el selector de armas (abre la rueda de armas, como la tecla Q).
## Con la rueda de armas abierta (EventBus.weapon_wheel_toggled) los controles se
## atenúan y el gatillo se suelta.
## Conduciendo: ACELERAR, FRENO (reversa si está parado) y F. MANO (derrape).
##   En una patrulla (PoliceSedan) aparece además SIRENA (EventBus.action_siren_pressed).
##   Emiten vehicle_controls_updated(throttle, brake, steer) y vehicle_handbrake_changed.
##
## El modo cambia con EventBus.player_entered_vehicle / player_exited_vehicle.
##
## Multitouch: la GUI de Godot entrega cada InputEventScreenTouch/Drag al Control
## que recibió el toque inicial de ese índice de dedo, así que joystick, cámara y
## botones funcionan a la vez con dedos distintos. Los botones solo capturan
## toques dentro de su círculo; fuera de él el toque llega al área de cámara.
##
## Árbol creado en tiempo de ejecución (no crear a mano):
##   TouchControls (CanvasLayer)
##   └── Root (Control, IGNORE, pantalla completa)
##       ├── JoystickArea (FloatingJoystick, STOP, mitad izquierda)
##       ├── LookArea (LookArea, PASS, mitad derecha)
##       └── SafeArea (Control, IGNORE, sin la muesca ni el indicador de inicio)
##           ├── JumpButton, SprintButton            (TouchActionButton, solo a pie)
##           ├── FireButton, AimButton, ReloadButton, WeaponWheelButton (TouchActionButton, solo a pie)
##           ├── GasButton, BrakeButton, HandbrakeButton, SirenButton (TouchActionButton, solo conduciendo)
##           └── InteractButton                      (TouchActionButton, contextual)

enum ControlMode { ON_FOOT, DRIVING }

const CANVAS_LAYER_INDEX: int = 10

const JOYSTICK_RADIUS: float = 84.0
const JOYSTICK_KNOB_RADIUS: float = 32.0
const JOYSTICK_DEADZONE: float = 0.12

## Radio táctil mínimo: 44 pt de diámetro en un iPhone.
const MIN_TOUCH_RADIUS: float = 41.0

# Radio dibujado y centro de cada botón, medido desde la esquina inferior derecha.
# A pie:
const JUMP_BUTTON_RADIUS: float = 44.0
const JUMP_BUTTON_OFFSET: Vector2 = Vector2(95.0, 95.0)
const SPRINT_BUTTON_RADIUS: float = 38.0
const SPRINT_BUTTON_OFFSET: Vector2 = Vector2(95.0, 225.0)
const FIRE_BUTTON_RADIUS: float = 56.0
const FIRE_BUTTON_OFFSET: Vector2 = Vector2(235.0, 140.0)
const AIM_BUTTON_RADIUS: float = 38.0
const AIM_BUTTON_OFFSET: Vector2 = Vector2(365.0, 170.0)
const RELOAD_BUTTON_RADIUS: float = 31.0
const RELOAD_BUTTON_OFFSET: Vector2 = Vector2(345.0, 70.0)
const WEAPON_WHEEL_BUTTON_RADIUS: float = 33.0
const WEAPON_WHEEL_BUTTON_OFFSET: Vector2 = Vector2(235.0, 280.0)
# Conduciendo:
const GAS_BUTTON_RADIUS: float = 58.0
const GAS_BUTTON_OFFSET: Vector2 = Vector2(120.0, 125.0)
const BRAKE_BUTTON_RADIUS: float = 50.0
const BRAKE_BUTTON_OFFSET: Vector2 = Vector2(275.0, 100.0)
const HANDBRAKE_BUTTON_RADIUS: float = 38.0
const HANDBRAKE_BUTTON_OFFSET: Vector2 = Vector2(285.0, 235.0)
const SIREN_BUTTON_RADIUS: float = 35.0
const SIREN_BUTTON_OFFSET: Vector2 = Vector2(200.0, 330.0)
const INTERACT_BUTTON_RADIUS: float = 40.0
const INTERACT_BUTTON_OFFSET: Vector2 = Vector2(95.0, 350.0)

const INTERACT_ENTER_TEXT: String = "SUBIR"
const INTERACT_STEAL_TEXT: String = "ROBAR"
const INTERACT_EXIT_TEXT: String = "BAJAR"
## Icono de cada aviso de EventBus.interaction_prompt_changed (los demás usan USE).
const PROMPT_ICONS: Dictionary[String, VectorIcons.Icon] = {
	"COMPRAR": VectorIcons.Icon.BAG,
	"GUARDAR": VectorIcons.Icon.SAVE,
}
## Opacidad de los controles mientras la rueda de armas está abierta.
const WHEEL_OPEN_ALPHA: float = 0.25

const REST_COLOR: Color = Color(0.05, 0.06, 0.07, 0.22)
const PRESSED_COLOR: Color = Color(1.0, 1.0, 1.0, 0.55)
const TOGGLED_COLOR: Color = Color(1.0, 1.0, 1.0, 0.3)
const BORDER_COLOR: Color = Color(1.0, 1.0, 1.0, 0.45)
const KNOB_COLOR: Color = Color(1.0, 1.0, 1.0, 0.3)
const ICON_COLOR: Color = Color(0.97, 0.97, 0.96, 1.0)
const PRESSED_ICON_COLOR: Color = Color(0.1, 0.11, 0.12, 1.0)
const ICON_SHADOW_COLOR: Color = Color(0.0, 0.0, 0.0, 0.5)
const BORDER_WIDTH: float = 1.5
const CAPTION_FONT_SIZE: int = 14

var _mode: ControlMode = ControlMode.ON_FOOT
var _is_sprinting: bool = false
var _is_aiming: bool = false
var _has_firearm: bool = false
var _has_siren: bool = false
## Punto interactivo cercano que no es un vehículo (p. ej. una compra) y su texto.
var _prompt_source: Node
var _prompt_label: String = ""
var _near_vehicles: Array[Node3D] = []
var _throttle: float = 0.0
var _brake: float = 0.0
var _steer: float = 0.0

var _root: Control
var _safe_area: Control
var _joystick: FloatingJoystick
var _look_area: LookArea
var _jump_button: TouchActionButton
var _sprint_button: TouchActionButton
var _fire_button: TouchActionButton
var _aim_button: TouchActionButton
var _reload_button: TouchActionButton
var _weapon_wheel_button: TouchActionButton
var _gas_button: TouchActionButton
var _brake_button: TouchActionButton
var _handbrake_button: TouchActionButton
var _siren_button: TouchActionButton
var _interact_button: TouchActionButton


func _ready() -> void:
	layer = CANVAS_LAYER_INDEX
	_build_ui()
	EventBus.player_near_vehicle.connect(_on_player_near_vehicle)
	EventBus.player_entered_vehicle.connect(_on_player_entered_vehicle)
	EventBus.player_exited_vehicle.connect(_on_player_exited_vehicle)
	EventBus.action_aim_changed.connect(_set_aiming)
	EventBus.vehicle_siren_changed.connect(_on_vehicle_siren_changed)
	EventBus.weapon_changed.connect(_on_weapon_changed)
	EventBus.interaction_prompt_changed.connect(_on_interaction_prompt_changed)
	EventBus.weapon_wheel_toggled.connect(_on_weapon_wheel_toggled)
	visibility_changed.connect(_on_visibility_changed)
	_on_visibility_changed()
	_apply_mode()


func _on_visibility_changed() -> void:
	if not visible:
		_release_all_touches()
	Input.emulate_touch_from_mouse = visible
	EventBus.touch_controls_toggled.emit(visible)


func _notification(what: int) -> void:
	# Al perder el foco (llamada entrante, cambio de app) los dedos activos nunca
	# reciben su evento de soltar: se liberan aquí para que nada siga activo.
	if what == NOTIFICATION_APPLICATION_FOCUS_OUT and _joystick != null:
		_release_all_touches()


func _build_ui() -> void:
	_root = Control.new()
	_root.name = "Root"
	_root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_root)
	_root.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)

	_joystick = FloatingJoystick.new()
	_joystick.name = "JoystickArea"
	_joystick.radius = JOYSTICK_RADIUS
	_joystick.knob_radius = JOYSTICK_KNOB_RADIUS
	_joystick.deadzone = JOYSTICK_DEADZONE
	_joystick.base_color = REST_COLOR
	_joystick.outline_color = BORDER_COLOR
	_joystick.knob_color = KNOB_COLOR
	_set_anchors(_joystick, 0.0, 0.0, 0.5, 1.0)
	_joystick.moved.connect(_on_joystick_moved)
	_root.add_child(_joystick)

	_look_area = LookArea.new()
	_look_area.name = "LookArea"
	_set_anchors(_look_area, 0.5, 0.0, 1.0, 1.0)
	_look_area.look_dragged.connect(_on_look_dragged)
	_root.add_child(_look_area)

	# Los botones se añaden después del área de cámara para quedar encima de ella.
	_safe_area = Control.new()
	_safe_area.name = "SafeArea"
	_safe_area.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_root.add_child(_safe_area)
	_on_viewport_resized()
	get_viewport().size_changed.connect(_on_viewport_resized)

	_jump_button = _create_button("JumpButton", VectorIcons.Icon.JUMP, JUMP_BUTTON_RADIUS, JUMP_BUTTON_OFFSET)
	_jump_button.activated.connect(_on_jump_activated)

	_sprint_button = _create_button("SprintButton", VectorIcons.Icon.RUN, SPRINT_BUTTON_RADIUS, SPRINT_BUTTON_OFFSET)
	_sprint_button.activated.connect(_on_sprint_activated)

	_fire_button = _create_button("FireButton", VectorIcons.Icon.FIST, FIRE_BUTTON_RADIUS, FIRE_BUTTON_OFFSET)
	_fire_button.activated.connect(_on_fire_activated)
	_fire_button.released.connect(_on_fire_released)
	_fire_button.dragged.connect(_on_look_dragged)  # Apuntar y disparar con el mismo pulgar.

	_aim_button = _create_button("AimButton", VectorIcons.Icon.SCOPE, AIM_BUTTON_RADIUS, AIM_BUTTON_OFFSET)
	_aim_button.activated.connect(_on_aim_activated)
	_aim_button.dragged.connect(_on_look_dragged)

	_reload_button = _create_button("ReloadButton", VectorIcons.Icon.RELOAD, RELOAD_BUTTON_RADIUS, RELOAD_BUTTON_OFFSET)
	_reload_button.activated.connect(_on_reload_activated)

	_weapon_wheel_button = _create_button(
		"WeaponWheelButton", VectorIcons.Icon.WEAPON_WHEEL, WEAPON_WHEEL_BUTTON_RADIUS, WEAPON_WHEEL_BUTTON_OFFSET
	)
	_weapon_wheel_button.activated.connect(_on_weapon_wheel_activated)

	_gas_button = _create_button("GasButton", VectorIcons.Icon.GAS, GAS_BUTTON_RADIUS, GAS_BUTTON_OFFSET)
	_gas_button.activated.connect(_on_gas_changed.bind(true))
	_gas_button.released.connect(_on_gas_changed.bind(false))

	_brake_button = _create_button("BrakeButton", VectorIcons.Icon.BRAKE, BRAKE_BUTTON_RADIUS, BRAKE_BUTTON_OFFSET)
	_brake_button.activated.connect(_on_brake_changed.bind(true))
	_brake_button.released.connect(_on_brake_changed.bind(false))

	_handbrake_button = _create_button("HandbrakeButton", VectorIcons.Icon.HANDBRAKE, HANDBRAKE_BUTTON_RADIUS, HANDBRAKE_BUTTON_OFFSET)
	_handbrake_button.activated.connect(_on_handbrake_changed.bind(true))
	_handbrake_button.released.connect(_on_handbrake_changed.bind(false))

	_siren_button = _create_button("SirenButton", VectorIcons.Icon.SIREN, SIREN_BUTTON_RADIUS, SIREN_BUTTON_OFFSET)
	_siren_button.activated.connect(_on_siren_activated)

	_interact_button = _create_button("InteractButton", VectorIcons.Icon.CAR, INTERACT_BUTTON_RADIUS, INTERACT_BUTTON_OFFSET)
	_interact_button.activated.connect(_on_interact_activated)


func _on_viewport_resized() -> void:
	HudStyle.apply_safe_area(_safe_area)


func _create_button(
	node_name: String, icon: VectorIcons.Icon, radius: float, offset_from_corner: Vector2
) -> TouchActionButton:
	var button: TouchActionButton = TouchActionButton.new()
	button.name = node_name
	button.icon = icon
	button.radius = radius
	button.touch_radius = maxf(radius, MIN_TOUCH_RADIUS)
	_set_anchors(button, 1.0, 1.0, 1.0, 1.0)
	button.offset_left = -offset_from_corner.x - button.touch_radius
	button.offset_right = -offset_from_corner.x + button.touch_radius
	button.offset_top = -offset_from_corner.y - button.touch_radius
	button.offset_bottom = -offset_from_corner.y + button.touch_radius
	_safe_area.add_child(button)
	return button


func _set_anchors(control: Control, left: float, top: float, right: float, bottom: float) -> void:
	control.anchor_left = left
	control.anchor_top = top
	control.anchor_right = right
	control.anchor_bottom = bottom


func _set_mode(new_mode: ControlMode) -> void:
	if new_mode == _mode:
		return
	# Se sueltan los dedos en el modo anterior: así el joystick y los pedales
	# envían su valor 0 al consumidor correcto (jugador o coche) antes del cambio.
	_release_all_touches()
	_mode = new_mode
	_apply_mode()


func _apply_mode() -> void:
	var on_foot: bool = _mode == ControlMode.ON_FOOT
	_jump_button.visible = on_foot
	_sprint_button.visible = on_foot
	_fire_button.visible = on_foot
	_aim_button.visible = on_foot and _has_firearm
	_reload_button.visible = on_foot and _has_firearm
	_weapon_wheel_button.visible = on_foot
	_gas_button.visible = not on_foot
	_brake_button.visible = not on_foot
	_handbrake_button.visible = not on_foot
	_siren_button.visible = not on_foot and _has_siren
	_update_interact_button()


func _update_interact_button() -> void:
	if _mode == ControlMode.DRIVING:
		_interact_button.label_text = INTERACT_EXIT_TEXT
		_interact_button.icon = VectorIcons.Icon.EXIT
		_interact_button.visible = true
	elif not _prompt_label.is_empty():
		_interact_button.label_text = _prompt_label
		_interact_button.icon = PROMPT_ICONS.get(_prompt_label, VectorIcons.Icon.USE)
		_interact_button.visible = true
	else:
		_interact_button.visible = not _near_vehicles.is_empty()
		_interact_button.icon = VectorIcons.Icon.CAR
		# El jugador interactúa con el último vehículo al que se acercó.
		var traffic_car: TrafficCar = null
		if not _near_vehicles.is_empty():
			traffic_car = _near_vehicles.back() as TrafficCar
		var is_theft: bool = traffic_car != null and traffic_car.has_driver
		if not _near_vehicles.is_empty() and _near_vehicles.back() is PoliceCar:
			is_theft = true
		_interact_button.label_text = INTERACT_STEAL_TEXT if is_theft else INTERACT_ENTER_TEXT
	_interact_button.queue_redraw()


func _release_all_touches() -> void:
	_joystick.reset()
	_look_area.reset()
	for button: TouchActionButton in [
		_jump_button, _sprint_button, _fire_button, _aim_button, _reload_button, _weapon_wheel_button,
		_gas_button, _brake_button, _handbrake_button, _siren_button, _interact_button,
	]:
		button.reset()


func _emit_vehicle_controls() -> void:
	EventBus.vehicle_controls_updated.emit(_throttle, _brake, _steer)


func _on_joystick_moved(direction: Vector2) -> void:
	if _mode == ControlMode.DRIVING:
		_steer = direction.x
		_emit_vehicle_controls()
	else:
		EventBus.joystick_moved.emit(direction)


func _on_look_dragged(relative: Vector2) -> void:
	EventBus.camera_look_dragged.emit(relative)


func _on_jump_activated() -> void:
	EventBus.action_jump_pressed.emit()


func _on_sprint_activated() -> void:
	_is_sprinting = not _is_sprinting
	_sprint_button.is_toggled = _is_sprinting
	_sprint_button.queue_redraw()
	EventBus.action_sprint_toggled.emit(_is_sprinting)


func _on_fire_activated() -> void:
	EventBus.action_fire_pressed.emit()


func _on_fire_released() -> void:
	EventBus.action_fire_released.emit()


func _on_aim_activated() -> void:
	EventBus.action_aim_changed.emit(not _is_aiming)


## Refleja el estado de apuntado, venga del botón o del clic derecho (Mac).
func _set_aiming(is_aiming: bool) -> void:
	_is_aiming = is_aiming
	_aim_button.is_toggled = is_aiming
	_aim_button.queue_redraw()


func _on_reload_activated() -> void:
	EventBus.action_reload_pressed.emit()


func _on_weapon_wheel_activated() -> void:
	EventBus.action_weapon_wheel_pressed.emit()


func _on_gas_changed(is_pressed: bool) -> void:
	_throttle = 1.0 if is_pressed else 0.0
	_emit_vehicle_controls()


func _on_brake_changed(is_pressed: bool) -> void:
	_brake = 1.0 if is_pressed else 0.0
	_emit_vehicle_controls()


func _on_handbrake_changed(is_pressed: bool) -> void:
	EventBus.vehicle_handbrake_changed.emit(is_pressed)


func _on_siren_activated() -> void:
	EventBus.action_siren_pressed.emit()


func _on_vehicle_siren_changed(_vehicle: Node3D, is_active: bool) -> void:
	_siren_button.is_toggled = is_active
	_siren_button.queue_redraw()


func _on_interact_activated() -> void:
	EventBus.action_interact_pressed.emit()


func _on_interaction_prompt_changed(source: Node, label: String) -> void:
	if label.is_empty() and source != _prompt_source:
		return  # Otro punto ya ocupa el botón.
	_prompt_source = null if label.is_empty() else source
	_prompt_label = label
	_update_interact_button()


func _on_player_near_vehicle(vehicle: Node3D, is_near: bool) -> void:
	if is_near and not _near_vehicles.has(vehicle):
		_near_vehicles.append(vehicle)
	elif not is_near:
		_near_vehicles.erase(vehicle)
	_update_interact_button()


func _on_player_entered_vehicle(vehicle: Node3D) -> void:
	_has_siren = vehicle is PoliceSedan
	_set_aiming(false)  # WeaponSystem también deja de apuntar al subir.
	_set_mode(ControlMode.DRIVING)


func _on_weapon_changed(weapon_slot: int, _weapon_name: String, _clip_ammo: int, _reserve_ammo: int) -> void:
	_has_firearm = weapon_slot != WeaponSystem.WeaponId.UNARMED
	if not _has_firearm:
		_set_aiming(false)
	_fire_button.icon = VectorIcons.Icon.RETICLE if _has_firearm else VectorIcons.Icon.FIST
	_fire_button.queue_redraw()
	_apply_mode()


func _on_weapon_wheel_toggled(is_open: bool) -> void:
	_root.modulate.a = WHEEL_OPEN_ALPHA if is_open else 1.0
	if is_open:
		_fire_button.reset()  # Elegir arma no debe dejar el gatillo apretado.


func _on_player_exited_vehicle(_vehicle: Node3D) -> void:
	_set_mode(ControlMode.ON_FOOT)


# ---------------------------------------------------------------------------
# Joystick flotante: aparece donde baja el dedo y sigue solo a ese índice.
# (No se llama VirtualJoystick: Godot 4.7 ya tiene una clase nativa con ese nombre.)
# ---------------------------------------------------------------------------
class FloatingJoystick extends Control:
	signal moved(direction: Vector2)

	var radius: float = 90.0
	var knob_radius: float = 38.0
	var deadzone: float = 0.12
	var base_color: Color = Color.WHITE
	var outline_color: Color = Color.WHITE
	var knob_color: Color = Color.WHITE

	var _touch_index: int = -1
	var _center: Vector2 = Vector2.ZERO
	var _knob_offset: Vector2 = Vector2.ZERO

	func _init() -> void:
		mouse_filter = Control.MOUSE_FILTER_STOP

	func _gui_input(event: InputEvent) -> void:
		var touch: InputEventScreenTouch = event as InputEventScreenTouch
		if touch != null:
			if touch.pressed and _touch_index == -1:
				_touch_index = touch.index
				_center = _clamp_center(touch.position)
				_update_knob(touch.position)
				accept_event()
			elif not touch.pressed and touch.index == _touch_index:
				reset()
				accept_event()
			return

		var drag: InputEventScreenDrag = event as InputEventScreenDrag
		if drag != null and drag.index == _touch_index:
			_update_knob(drag.position)
			accept_event()

	func reset() -> void:
		if _touch_index == -1:
			return
		_touch_index = -1
		_knob_offset = Vector2.ZERO
		moved.emit(Vector2.ZERO)
		queue_redraw()

	func _update_knob(touch_position: Vector2) -> void:
		_knob_offset = (touch_position - _center).limit_length(radius)
		var raw: Vector2 = _knob_offset / radius
		var strength: float = raw.length()
		var direction: Vector2 = Vector2.ZERO
		if strength > deadzone:
			# Reescala para que la salida vaya de 0 (borde de la zona muerta) a 1.
			direction = raw / strength * inverse_lerp(deadzone, 1.0, strength)
		moved.emit(direction)
		queue_redraw()

	func _clamp_center(touch_position: Vector2) -> Vector2:
		var margin: Vector2 = Vector2(radius, radius)
		return touch_position.clamp(margin, (size - margin).max(margin))

	func _draw() -> void:
		if _touch_index == -1:
			return
		var batch: ShapeBatch = ShapeBatch.new()
		batch.add_disc(_center, radius, base_color)
		batch.add_ring(_center, radius, BORDER_WIDTH, outline_color)
		batch.add_disc(_center + _knob_offset, knob_radius, knob_color)
		batch.add_ring(_center + _knob_offset, knob_radius, BORDER_WIDTH, outline_color)
		batch.flush(self)


# ---------------------------------------------------------------------------
# Área de cámara: invisible, sigue un único dedo por su índice.
# ---------------------------------------------------------------------------
class LookArea extends Control:
	signal look_dragged(relative: Vector2)

	var _touch_index: int = -1

	func _init() -> void:
		mouse_filter = Control.MOUSE_FILTER_PASS

	func _gui_input(event: InputEvent) -> void:
		var touch: InputEventScreenTouch = event as InputEventScreenTouch
		if touch != null:
			if touch.pressed and _touch_index == -1:
				_touch_index = touch.index
			elif not touch.pressed and touch.index == _touch_index:
				_touch_index = -1
			return

		var drag: InputEventScreenDrag = event as InputEventScreenDrag
		if drag != null and drag.index == _touch_index:
			look_dragged.emit(drag.relative)

	func reset() -> void:
		_touch_index = -1


# ---------------------------------------------------------------------------
# Botón táctil circular con soporte multitouch (Button solo atiende al ratón
# emulado del primer dedo, por eso no se usa aquí). `activated` al tocar,
# `released` al soltar (o al resetear mientras estaba pulsado) y `dragged` al
# arrastrar el dedo que lo mantiene pulsado.
# ---------------------------------------------------------------------------
class TouchActionButton extends Control:
	signal activated
	signal released
	signal dragged(relative: Vector2)

	const ICON_RATIO: float = 0.5
	const CAPTION_GAP: float = 11.0

	var icon: VectorIcons.Icon = VectorIcons.Icon.NONE
	## Palabra pequeña bajo el círculo (solo el botón contextual).
	var label_text: String = ""
	## Radio dibujado y radio que responde al dedo.
	var radius: float = 50.0
	var touch_radius: float = 50.0
	var is_toggled: bool = false

	var _touch_index: int = -1

	func _init() -> void:
		mouse_filter = Control.MOUSE_FILTER_STOP

	func _has_point(point: Vector2) -> bool:
		# Solo el círculo captura toques; las esquinas dejan pasar a la cámara.
		return point.distance_to(size * 0.5) <= touch_radius

	func _gui_input(event: InputEvent) -> void:
		var drag: InputEventScreenDrag = event as InputEventScreenDrag
		if drag != null:
			if drag.index == _touch_index:
				dragged.emit(drag.relative)
				accept_event()
			return

		var touch: InputEventScreenTouch = event as InputEventScreenTouch
		if touch == null:
			return
		if touch.pressed and _touch_index == -1:
			_touch_index = touch.index
			activated.emit()
			queue_redraw()
			accept_event()
		elif not touch.pressed and touch.index == _touch_index:
			reset()
			accept_event()

	func reset() -> void:
		if _touch_index == -1:
			return
		_touch_index = -1
		released.emit()
		queue_redraw()

	func _draw() -> void:
		var center: Vector2 = size * 0.5
		var is_pressed: bool = _touch_index != -1
		var color: Color = REST_COLOR
		if is_pressed:
			color = PRESSED_COLOR
		elif is_toggled:
			color = TOGGLED_COLOR
		var batch: ShapeBatch = ShapeBatch.new()
		batch.add_disc(center, radius, color)
		batch.add_ring(center, radius, BORDER_WIDTH, BORDER_COLOR)
		var extent: float = radius * ICON_RATIO
		if is_pressed:
			VectorIcons.add(batch, icon, center, extent, PRESSED_ICON_COLOR)
		else:
			VectorIcons.add(batch, icon, center + Vector2.ONE, extent, ICON_SHADOW_COLOR)
			VectorIcons.add(batch, icon, center, extent, ICON_COLOR)
		batch.flush(self)
		if not label_text.is_empty():
			var caption: Vector2 = center + Vector2(0.0, radius + CAPTION_GAP)
			HudStyle.draw_centered_text(self, caption, label_text, CAPTION_FONT_SIZE, ICON_COLOR)
