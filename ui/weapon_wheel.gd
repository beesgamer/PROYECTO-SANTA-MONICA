class_name WeaponWheel
extends Control
## Rueda de armas radial estilo GTA V. Se dibuja por código en _draw(): no tiene nodos
## hijos. Cada sector muestra la silueta del arma (VectorIcons); el nombre y la munición
## de la iluminada (o de la equipada) van en el centro.
##
## La crea res://ui/hud.gd dentro de su Root (pantalla completa).
## Tres sectores de 120° alrededor del centro de la pantalla:
##   Arriba    → Puño (WeaponSystem.WeaponId.UNARMED)
##   Derecha   → Pistola 9mm (PISTOL)
##   Izquierda → Subfusil SMG (SMG)
##
## Interacción por toque simple (toggle, Sprint 7), igual con dedo y con ratón:
##   1. Un toque en el renglón del arma del HUD (el HUD reenvía su gui_input con
##      handle_trigger_input()) o en el selector de armas de los controles táctiles
##      (EventBus.action_weapon_wheel_pressed) abre la rueda:
##      Engine.time_scale = slow_motion_scale.
##   2. Con la rueda abierta (MOUSE_FILTER_STOP, cubre la pantalla y bloquea el
##      resto de controles), tocar un sector equipa esa arma; tocar el centro,
##      fuera del anillo o el propio renglón del arma cancela. Se cierra al
##      instante y restaura Engine.time_scale = 1.0.
## Con emulate_touch_from_mouse cada clic llega dos veces (ratón + toque emulado,
## y al revés en iOS): solo cuenta la primera pulsación de cada frame, y el
## cierre se aplica diferido para que el duplicado no atraviese la rueda.
## Teclado y mando (acción weapon_wheel: Tab, Q o LB/L1), de dos formas:
##   - mantener, señalar un sector y soltar para equiparlo;
##   - pulsar una vez y elegir: clic, o A/Enter sobre el sector iluminado. Pulsar otra vez
##     también lo equipa. Esc, B o el centro cancelan.
## El ratón (InputManager lo libera) o cualquiera de los dos sticks iluminan el sector.
##
## Emite EventBus.weapon_wheel_toggled(is_open) (los controles se atenúan y el
## gatillo se suelta) y EventBus.action_weapon_selected(slot) al elegir.

const SECTOR_COUNT: int = 3
## Ángulo (rad, 0 = derecha, positivo = hacia abajo en pantalla) del centro del sector 0.
const FIRST_SECTOR_ANGLE: float = -PI * 0.5
const SECTOR_GAP: float = 0.035
const ARC_POINTS: int = 20
const ICON_EXTENT: float = 36.0
const NAME_FONT_SIZE: int = 18
const AMMO_FONT_SIZE: int = 16
## Segundos reales manteniendo el botón a partir de los que soltarlo elige.
const HOLD_TIME_MSEC: int = 250
## Inclinación del stick que ya señala un sector.
const STICK_THRESHOLD: float = 0.5
## Margen (px) por fuera del anillo que todavía cuenta como tocar el sector.
const OUTER_TOUCH_MARGIN: float = 40.0

const BACKDROP_COLOR: Color = Color(0.02, 0.03, 0.04, 0.5)
const SECTOR_COLOR: Color = Color(0.05, 0.06, 0.07, 0.5)
const CURRENT_SECTOR_COLOR: Color = Color(0.05, 0.06, 0.07, 0.72)
const HOVER_COLOR: Color = Color(1.0, 1.0, 1.0, 0.3)
const OUTLINE_COLOR: Color = Color(1.0, 1.0, 1.0, 0.18)
const CENTER_COLOR: Color = Color(0.02, 0.03, 0.04, 0.6)
const IDLE_ICON_COLOR: Color = Color(0.66, 0.67, 0.68, 1.0)
const CURRENT_OUTLINE_COLOR: Color = Color(1.0, 1.0, 1.0, 0.85)

## Escala de tiempo mientras la rueda está abierta (1.0 = sin cámara lenta).
@export_range(0.05, 1.0) var slow_motion_scale: float = 0.25
@export var outer_radius: float = 170.0
@export var inner_radius: float = 72.0

var _is_open: bool = false
var _is_closing: bool = false
var _opened_at_msec: int = 0
var _last_press_frame: int = -1
var _hovered_sector: int = -1
var _sector_slots: Array[int] = []
var _sector_names: PackedStringArray = PackedStringArray()
var _current_slot: int = WeaponSystem.WeaponId.UNARMED
var _current_ammo_text: String = ""
var _is_driving: bool = false


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	visible = false
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)

	# Orden de los sectores: arriba, abajo a la derecha, abajo a la izquierda.
	_sector_slots = [WeaponSystem.WeaponId.UNARMED, WeaponSystem.WeaponId.PISTOL, WeaponSystem.WeaponId.SMG]
	for slot: int in _sector_slots:
		_sector_names.append(WeaponSystem.get_display_name(slot).to_upper())

	EventBus.action_weapon_wheel_pressed.connect(_on_weapon_wheel_pressed)
	EventBus.weapon_changed.connect(_on_weapon_changed)
	EventBus.ammo_updated.connect(_on_ammo_updated)
	EventBus.player_entered_vehicle.connect(_on_player_entered_vehicle)
	EventBus.player_exited_vehicle.connect(_on_player_exited_vehicle)


func _exit_tree() -> void:
	if _is_open:
		Engine.time_scale = 1.0


func _notification(what: int) -> void:
	# Al salir de la app: cerrar sin cambiar de arma.
	if what == NOTIFICATION_APPLICATION_FOCUS_OUT and _is_open:
		_close(false)


func _input(event: InputEvent) -> void:
	var motion: InputEventMouseMotion = event as InputEventMouseMotion
	if motion != null:
		if _is_open and not _is_closing:
			var local_motion: InputEventMouseMotion = make_input_local(motion) as InputEventMouseMotion
			_set_hovered(_get_sector_at(local_motion.position))
		return
	if event.is_action_pressed(&"weapon_wheel"):
		if not _is_open:
			if not _is_driving:
				_open()
		elif not _is_closing:
			_request_close(_hovered_sector != -1)
		get_viewport().set_input_as_handled()
		return
	if not _is_open or _is_closing:
		return
	if event is InputEventJoypadMotion:
		_point_with_stick()
	elif event.is_action_released(&"weapon_wheel"):
		if Time.get_ticks_msec() - _opened_at_msec >= HOLD_TIME_MSEC:
			_request_close(_hovered_sector != -1)
	elif event.is_action_pressed(&"ui_cancel") or event.is_action_pressed(&"pause"):
		_request_close(false)
		get_viewport().set_input_as_handled()
	elif event.is_action_pressed(&"ui_accept"):
		_request_close(_hovered_sector != -1)
		get_viewport().set_input_as_handled()


## El stick más inclinado señala el sector; al soltarlo se conserva el último.
func _point_with_stick() -> void:
	var look: Vector2 = Input.get_vector(&"look_left", &"look_right", &"look_up", &"look_down")
	var move: Vector2 = Input.get_vector(&"move_left", &"move_right", &"move_forward", &"move_back")
	var stick: Vector2 = look if look.length() >= move.length() else move
	if stick.length() >= STICK_THRESHOLD:
		_set_hovered(_get_sector_at(size * 0.5 + stick.normalized() * outer_radius))


## Recibe el gui_input del renglón del arma del HUD (`source`): un toque lo abre.
func handle_trigger_input(event: InputEvent, source: Control) -> void:
	if not _is_press(event):
		return
	source.accept_event()
	_on_weapon_wheel_pressed()


## Con la rueda abierta (STOP) llegan aquí todos los toques y clics de la pantalla.
func _gui_input(event: InputEvent) -> void:
	accept_event()  # La rueda abierta no deja pasar nada al juego.
	if not _is_open or _is_closing:
		return
	if not _is_press(event) or not _consume_press():
		return
	var sector: int = _get_sector_at(_get_event_position(event))
	_set_hovered(sector)
	_request_close(sector != -1)


func is_open() -> bool:
	return _is_open


## Arma (WeaponId) del sector iluminado, o -1 si no hay ninguno.
func get_hovered_slot() -> int:
	return _sector_slots[_hovered_sector] if _hovered_sector != -1 else -1


## Sector bajo `local_position` (coordenadas de la rueda), o -1 si es el centro o
## está fuera del anillo (ambos cancelan).
func _get_sector_at(local_position: Vector2) -> int:
	var offset: Vector2 = local_position - size * 0.5
	var distance: float = offset.length()
	if distance < inner_radius or distance > outer_radius + OUTER_TOUCH_MARGIN:
		return -1
	var step: float = TAU / SECTOR_COUNT
	return posmod(roundi((offset.angle() - FIRST_SECTOR_ANGLE) / step), SECTOR_COUNT)


func _open() -> void:
	_is_open = true
	_is_closing = false
	_opened_at_msec = Time.get_ticks_msec()
	_hovered_sector = -1
	visible = true
	mouse_filter = Control.MOUSE_FILTER_STOP
	Engine.time_scale = slow_motion_scale
	EventBus.weapon_wheel_toggled.emit(true)
	queue_redraw()


## Cierra al final del frame: la versión duplicada (emulada) del toque que cierra
## todavía choca con la rueda en vez de llegar al joystick o a la cámara.
func _request_close(apply_selection: bool) -> void:
	_is_closing = true
	_close.call_deferred(apply_selection)


func _close(apply_selection: bool) -> void:
	if not _is_open:
		return
	var selected_slot: int = get_hovered_slot() if apply_selection else -1
	_is_open = false
	_is_closing = false
	_hovered_sector = -1
	visible = false
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	Engine.time_scale = 1.0
	EventBus.weapon_wheel_toggled.emit(false)
	if selected_slot != -1:
		EventBus.action_weapon_selected.emit(selected_slot)


func _set_hovered(sector: int) -> void:
	if sector != _hovered_sector:
		_hovered_sector = sector
		queue_redraw()


## true para el inicio de un toque o de un clic izquierdo.
func _is_press(event: InputEvent) -> bool:
	var touch: InputEventScreenTouch = event as InputEventScreenTouch
	if touch != null:
		return touch.pressed
	var button: InputEventMouseButton = event as InputEventMouseButton
	return button != null and button.pressed and button.button_index == MOUSE_BUTTON_LEFT


## Solo la primera pulsación de cada frame cuenta (descarta el duplicado emulado).
func _consume_press() -> bool:
	var frame: int = Engine.get_process_frames()
	if frame == _last_press_frame:
		return false
	_last_press_frame = frame
	return true


func _get_event_position(event: InputEvent) -> Vector2:
	var touch: InputEventScreenTouch = event as InputEventScreenTouch
	if touch != null:
		return touch.position
	var button: InputEventMouseButton = event as InputEventMouseButton
	return button.position if button != null else Vector2.ZERO


func _draw() -> void:
	var center: Vector2 = size * 0.5
	var step: float = TAU / SECTOR_COUNT
	var batch: ShapeBatch = ShapeBatch.new()
	batch.add_rect(Rect2(Vector2.ZERO, size), BACKDROP_COLOR)
	batch.add_disc(center, inner_radius, CENTER_COLOR)

	for sector: int in SECTOR_COUNT:
		var mid_angle: float = FIRST_SECTOR_ANGLE + step * sector
		var is_hovered: bool = sector == _hovered_sector
		var is_current: bool = _sector_slots[sector] == _current_slot
		var color: Color = SECTOR_COLOR
		if is_current:
			color = CURRENT_SECTOR_COLOR
		if is_hovered:
			color = HOVER_COLOR
		var ring: PackedVector2Array = _build_ring_sector(
			center, mid_angle - step * 0.5 + SECTOR_GAP, mid_angle + step * 0.5 - SECTOR_GAP
		)
		batch.add_polygon(ring, color)
		batch.add_outline(ring, 1.5, CURRENT_OUTLINE_COLOR if is_current else OUTLINE_COLOR)

		var icon_center: Vector2 = center + Vector2.from_angle(mid_angle) * (outer_radius + inner_radius) * 0.5
		var icon_color: Color = HudStyle.TEXT_COLOR if is_hovered or is_current else IDLE_ICON_COLOR
		VectorIcons.add(batch, VectorIcons.get_weapon_icon(_sector_slots[sector]), icon_center, ICON_EXTENT, icon_color)
	batch.flush(self)

	var shown_slot: int = get_hovered_slot() if _hovered_sector != -1 else _current_slot
	var shown_name: String = _sector_names[_sector_slots.find(shown_slot)]
	var has_ammo_text: bool = shown_slot == _current_slot and not _current_ammo_text.is_empty()
	var name_offset: Vector2 = Vector2(0.0, -10.0 if has_ammo_text else 0.0)
	HudStyle.draw_centered_text(self, center + name_offset, shown_name, NAME_FONT_SIZE, HudStyle.TEXT_COLOR)
	if has_ammo_text:
		HudStyle.draw_centered_text(self, center + Vector2(0.0, 13.0), _current_ammo_text, AMMO_FONT_SIZE, HudStyle.MUTED_COLOR)


func _build_ring_sector(center: Vector2, from_angle: float, to_angle: float) -> PackedVector2Array:
	var points: PackedVector2Array = PackedVector2Array()
	for index: int in ARC_POINTS + 1:
		var angle: float = lerpf(from_angle, to_angle, float(index) / ARC_POINTS)
		points.append(center + Vector2.from_angle(angle) * outer_radius)
	for index: int in range(ARC_POINTS, -1, -1):
		var angle: float = lerpf(from_angle, to_angle, float(index) / ARC_POINTS)
		points.append(center + Vector2.from_angle(angle) * inner_radius)
	return points


## Toque en el selector de armas o en el renglón del arma. Consume la pulsación del frame
## para que su duplicado emulado no cierre la rueda recién abierta.
func _on_weapon_wheel_pressed() -> void:
	if not _consume_press():
		return
	if not _is_open and not _is_driving:
		_open()


func _on_weapon_changed(weapon_slot: int, _weapon_name: String, clip_ammo: int, reserve_ammo: int) -> void:
	_current_slot = weapon_slot
	_on_ammo_updated(clip_ammo, reserve_ammo)


func _on_ammo_updated(clip_ammo: int, reserve_ammo: int) -> void:
	_current_ammo_text = "" if _current_slot == WeaponSystem.WeaponId.UNARMED else "%d / %d" % [clip_ammo, reserve_ammo]
	if is_open():
		queue_redraw()


func _on_player_entered_vehicle(_vehicle: Node3D) -> void:
	_is_driving = true
	if is_open():
		_close(false)


func _on_player_exited_vehicle(_vehicle: Node3D) -> void:
	_is_driving = false
