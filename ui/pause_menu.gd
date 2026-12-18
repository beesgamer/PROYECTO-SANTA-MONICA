class_name PauseMenu
extends Control
## Menú de pausa (Esc o Start). Lo crea res://ui/hud.gd; sigue activo con el árbol en pausa.
##
## Se maneja con ratón, teclado (flechas y Enter) o mando (cruceta o stick, A y B). Emite
## EventBus.game_paused(is_paused): InputManager libera y vuelve a capturar el ratón.
##
## Árbol creado en tiempo de ejecución (no crear a mano):
##   PauseMenu (Control, pantalla completa)
##   ├── Backdrop (ColorRect)
##   ├── MainPage (VBoxContainer) → Title (Label), ResumeButton, GraphicsButton, SoundButton, ControlsButton, QuitButton (Button)
##   └── ControlsPage (VBoxContainer) → Title (Label), Table (GridContainer), BackButton (Button)

const BACKDROP_COLOR: Color = Color(0.015, 0.018, 0.025, 0.68)
const PAGE_OFFSET_X: float = 96.0
const TITLE_FONT_SIZE: int = 44
const BUTTON_FONT_SIZE: int = 24
const TABLE_FONT_SIZE: int = 17
const IDLE_COLOR: Color = Color(0.96, 0.96, 0.94, 0.62)

## Acción | teclado y ratón | mando.
const CONTROLS: PackedStringArray = [
	"|TECLADO Y RATÓN|MANDO",
	"Moverse / conducir|W A S D|Stick izquierdo",
	"Cámara|Ratón|Stick derecho",
	"Correr|Shift|A / Cruz",
	"Saltar|Espacio|X / Cuadrado",
	"Disparar o golpear|Clic izquierdo|RT / R2",
	"Apuntar|Clic derecho|LT / L2",
	"Recargar|R|B / Círculo",
	"Rueda de armas|Tab o Q|LB / L1",
	"Subir, robar, usar|E|Y / Triángulo",
	"Acelerar y frenar|W y S|RT y LT / R2 y L2",
	"Freno de mano|Espacio|RB / R1",
	"Sirena (patrulla)|H|L3",
	"Pausa|Esc|Start",
]

var _main_page: VBoxContainer
var _controls_page: VBoxContainer
var _resume_button: Button
var _controls_button: Button
var _back_button: Button
var _graphics_button: Button
var _sound_button: Button
var _volume: int = 100


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	mouse_filter = Control.MOUSE_FILTER_STOP
	visible = false
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_build_ui()
	EventBus.action_pause_pressed.connect(_on_action_pause_pressed)
	EventBus.graphics_quality_changed.connect(_on_graphics_quality_changed)
	EventBus.sound_volume_changed.connect(_on_sound_volume_changed)
	var graphics: GraphicsSettings = GraphicsSettings.get_instance(get_tree())
	if graphics:
		_graphics_button.text = "GRÁFICOS: " + graphics.get_label()


func _exit_tree() -> void:
	if visible:
		get_tree().paused = false


func _input(event: InputEvent) -> void:
	# Esc también es ui_cancel: de esa tecla se ocupa action_pause_pressed.
	if visible and event.is_action_pressed(&"ui_cancel") and not event.is_action(&"pause"):
		get_viewport().set_input_as_handled()
		_go_back()


func _set_paused(is_paused: bool) -> void:
	if is_paused == visible:
		return
	visible = is_paused
	get_tree().paused = is_paused
	EventBus.game_paused.emit(is_paused)
	if is_paused:
		_show_page(_main_page, _resume_button)


func _go_back() -> void:
	if _controls_page.visible:
		_show_page(_main_page, _controls_button)
	else:
		_set_paused(false)


func _show_page(page: VBoxContainer, focused: Button) -> void:
	_main_page.visible = page == _main_page
	_controls_page.visible = page == _controls_page
	focused.grab_focus()


func _build_ui() -> void:
	var backdrop: ColorRect = ColorRect.new()
	backdrop.name = "Backdrop"
	backdrop.color = BACKDROP_COLOR
	backdrop.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(backdrop)
	backdrop.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)

	_main_page = _create_page("MainPage", "PAUSA")
	_resume_button = _create_button(_main_page, "ResumeButton", "REANUDAR", _set_paused.bind(false))
	_graphics_button = _create_button(_main_page, "GraphicsButton", "GRÁFICOS: AUTO", _on_graphics_pressed)
	_sound_button = _create_button(_main_page, "SoundButton", "SONIDO: 100 %", _on_sound_pressed)
	_controls_button = _create_button(_main_page, "ControlsButton", "CONTROLES", _on_controls_pressed)
	_create_button(_main_page, "QuitButton", "SALIR DEL JUEGO", _on_quit_pressed)

	_controls_page = _create_page("ControlsPage", "CONTROLES")
	var table: GridContainer = GridContainer.new()
	table.name = "Table"
	table.columns = 3
	table.mouse_filter = Control.MOUSE_FILTER_IGNORE
	table.add_theme_constant_override(&"h_separation", 48)
	table.add_theme_constant_override(&"v_separation", 4)
	_controls_page.add_child(table)
	for row: int in CONTROLS.size():
		for column: int in 3:
			var color: Color = HudStyle.TEXT_COLOR if column == 0 else HudStyle.MUTED_COLOR
			if row == 0:
				color = HudStyle.ACCENT_COLOR
			var label: Label = HudStyle.create_label("Cell%d_%d" % [row, column], TABLE_FONT_SIZE, color)
			label.text = CONTROLS[row].get_slice("|", column)
			table.add_child(label)
	_back_button = _create_button(_controls_page, "BackButton", "VOLVER", _go_back)


func _create_page(node_name: String, title: String) -> VBoxContainer:
	var page: VBoxContainer = VBoxContainer.new()
	page.name = node_name
	page.mouse_filter = Control.MOUSE_FILTER_IGNORE
	page.add_theme_constant_override(&"separation", 8)
	add_child(page)
	page.set_anchors_and_offsets_preset(Control.PRESET_CENTER_LEFT)
	page.offset_left = PAGE_OFFSET_X
	page.grow_vertical = Control.GROW_DIRECTION_BOTH
	var title_label: Label = HudStyle.create_label("Title", TITLE_FONT_SIZE, HudStyle.TEXT_COLOR)
	title_label.text = title
	page.add_child(title_label)
	return page


## Botón de solo texto: se ilumina al enfocarlo o al pasar el ratón, sin caja.
func _create_button(page: VBoxContainer, node_name: String, text: String, action: Callable) -> Button:
	var button: Button = Button.new()
	button.name = node_name
	button.text = text
	button.alignment = HORIZONTAL_ALIGNMENT_LEFT
	button.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	button.add_theme_font_override(&"font", HudStyle.get_font())
	button.add_theme_font_size_override(&"font_size", BUTTON_FONT_SIZE)
	button.add_theme_constant_override(&"outline_size", HudStyle.OUTLINE_SIZE)
	button.add_theme_color_override(&"font_outline_color", HudStyle.OUTLINE_COLOR)
	button.add_theme_color_override(&"font_color", IDLE_COLOR)
	for state: StringName in [&"font_focus_color", &"font_hover_color", &"font_pressed_color", &"font_hover_pressed_color"]:
		button.add_theme_color_override(state, HudStyle.ACCENT_COLOR)
	for style: StringName in [&"normal", &"hover", &"pressed", &"focus", &"hover_pressed"]:
		button.add_theme_stylebox_override(style, StyleBoxEmpty.new())
	button.mouse_entered.connect(button.grab_focus)
	button.pressed.connect(action)
	page.add_child(button)
	return button


func _on_action_pause_pressed() -> void:
	if visible:
		_go_back()
	else:
		_set_paused(true)


func _on_controls_pressed() -> void:
	_show_page(_controls_page, _back_button)


func _on_quit_pressed() -> void:
	# SaveManager guarda la partida con este aviso, como al cerrar la ventana.
	get_tree().root.propagate_notification(NOTIFICATION_WM_CLOSE_REQUEST)
	get_tree().quit()


## Recorre AUTO → ULTRA → ALTA → MEDIA → BAJA (GraphicsSettings, nodo del nivel).
func _on_graphics_pressed() -> void:
	var graphics: GraphicsSettings = GraphicsSettings.get_instance(get_tree())
	var current: int = int(graphics.quality) if graphics else 0
	EventBus.graphics_quality_requested.emit((current + 1) % GraphicsSettings.LABELS.size())


## Recorre 100 → 70 → 40 → APAGADO (SoundDirector).
func _on_sound_pressed() -> void:
	var step: int = SoundDirector.VOLUME_STEPS.find(_volume)
	EventBus.sound_volume_requested.emit(SoundDirector.VOLUME_STEPS[(step + 1) % SoundDirector.VOLUME_STEPS.size()])


func _on_sound_volume_changed(percent: int) -> void:
	_volume = percent
	_sound_button.text = "SONIDO: APAGADO" if percent <= 0 else "SONIDO: %d %%" % percent


func _on_graphics_quality_changed(_quality: int, label: String) -> void:
	_graphics_button.text = "GRÁFICOS: " + label
