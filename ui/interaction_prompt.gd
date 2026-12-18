class_name InteractionPrompt
extends Control
## Aviso de interactuar para teclado y mando: el botón que hay que pulsar y la acción
## ("E  SUBIR", "△  ROBAR", "E  COMPRAR"). Lo crea res://ui/hud.gd y se dibuja en _draw(),
## sin nodos hijos ni fondo.
##
## Aparece a pie junto a un vehículo (EventBus.player_near_vehicle) o a un punto de uso
## (interaction_prompt_changed). Se oculta conduciendo y con los controles táctiles, que
## tienen su propio botón.

const ENTER_TEXT: String = "SUBIR"
const STEAL_TEXT: String = "ROBAR"
const FONT_SIZE: int = 20
const GLYPH_FONT_SIZE: int = 17
const GLYPH_RADIUS: float = 14.0
const GLYPH_GAP: float = 10.0
const LINE_WIDTH: float = 1.5
## Nombres (en minúsculas) con los que se reconocen los mandos de PlayStation.
const SONY_NAMES: PackedStringArray = ["ps3", "ps4", "ps5", "dualshock", "dualsense", "sony", "playstation"]

var _near_vehicles: Array[Node3D] = []
var _prompt_source: Node
var _prompt_label: String = ""
var _text: String = ""
var _is_driving: bool = false
var _is_touch_visible: bool = false
var _is_gamepad: bool = false


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	_is_gamepad = InputManager.is_using_gamepad
	EventBus.player_near_vehicle.connect(_on_player_near_vehicle)
	EventBus.interaction_prompt_changed.connect(_on_interaction_prompt_changed)
	EventBus.player_entered_vehicle.connect(_on_vehicle_changed.bind(true))
	EventBus.player_exited_vehicle.connect(_on_vehicle_changed.bind(false))
	EventBus.touch_controls_toggled.connect(_on_touch_controls_toggled)
	EventBus.input_device_changed.connect(_on_input_device_changed)
	_refresh()


func get_text() -> String:
	return _text if visible else ""


func _refresh() -> void:
	_text = _prompt_label
	if _text.is_empty() and not _near_vehicles.is_empty():
		# El jugador interactúa con el último vehículo al que se acercó.
		var vehicle: Node3D = _near_vehicles.back()
		var traffic_car: TrafficCar = vehicle as TrafficCar
		var is_theft: bool = vehicle is PoliceCar or (traffic_car != null and traffic_car.has_driver)
		_text = STEAL_TEXT if is_theft else ENTER_TEXT
	visible = not _text.is_empty() and not _is_driving and not _is_touch_visible
	queue_redraw()


func _draw() -> void:
	var font: Font = HudStyle.get_font()
	var text_width: float = font.get_string_size(_text, HORIZONTAL_ALIGNMENT_LEFT, -1.0, FONT_SIZE).x
	var total: float = GLYPH_RADIUS * 2.0 + GLYPH_GAP + text_width
	var glyph_center: Vector2 = Vector2(-total * 0.5 + GLYPH_RADIUS, 0.0)
	var batch: ShapeBatch = ShapeBatch.new()
	var shadow: Vector2 = Vector2(HudStyle.SHADOW_OFFSET)
	var is_sony: bool = _is_gamepad and _is_sony_pad()
	if _is_gamepad:
		batch.add_ring(glyph_center + shadow, GLYPH_RADIUS, LINE_WIDTH, HudStyle.SHADOW_COLOR)
		batch.add_ring(glyph_center, GLYPH_RADIUS, LINE_WIDTH, HudStyle.TEXT_COLOR)
	else:
		batch.add_outline(_build_key(glyph_center + shadow), LINE_WIDTH, HudStyle.SHADOW_COLOR)
		batch.add_outline(_build_key(glyph_center), LINE_WIDTH, HudStyle.TEXT_COLOR)
	if is_sony:
		batch.add_outline(_build_triangle(glyph_center), LINE_WIDTH, HudStyle.TEXT_COLOR)
	batch.flush(self)
	if not is_sony:
		HudStyle.draw_centered_text(
			self, glyph_center, "Y" if _is_gamepad else "E", GLYPH_FONT_SIZE, HudStyle.TEXT_COLOR
		)
	HudStyle.draw_centered_text(
		self, Vector2(total * 0.5 - text_width * 0.5, 0.0), _text, FONT_SIZE, HudStyle.TEXT_COLOR
	)


func _build_key(center: Vector2) -> PackedVector2Array:
	var half: float = GLYPH_RADIUS - 1.0
	return PackedVector2Array([
		center + Vector2(-half, -half), center + Vector2(half, -half),
		center + Vector2(half, half), center + Vector2(-half, half),
	])


func _build_triangle(center: Vector2) -> PackedVector2Array:
	var triangle: PackedVector2Array = PackedVector2Array()
	for index: int in 3:
		triangle.append(center + Vector2.from_angle(-PI * 0.5 + TAU * index / 3.0) * GLYPH_RADIUS * 0.6)
	return triangle


func _is_sony_pad() -> bool:
	for device: int in Input.get_connected_joypads():
		var pad_name: String = Input.get_joy_name(device).to_lower()
		for sony_name: String in SONY_NAMES:
			if pad_name.contains(sony_name):
				return true
	return false


func _on_player_near_vehicle(vehicle: Node3D, is_near: bool) -> void:
	_near_vehicles.erase(vehicle)
	if is_near:
		_near_vehicles.append(vehicle)
	_refresh()


func _on_interaction_prompt_changed(source: Node, label: String) -> void:
	if label.is_empty() and source != _prompt_source:
		return  # Otro punto ya ocupa el aviso.
	_prompt_source = null if label.is_empty() else source
	_prompt_label = label
	_refresh()


func _on_vehicle_changed(_vehicle: Node3D, is_driving: bool) -> void:
	_is_driving = is_driving
	_refresh()


func _on_touch_controls_toggled(is_shown: bool) -> void:
	_is_touch_visible = is_shown
	_refresh()


func _on_input_device_changed(is_gamepad: bool) -> void:
	_is_gamepad = is_gamepad
	queue_redraw()
