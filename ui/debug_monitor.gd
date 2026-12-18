extends CanvasLayer
## Monitor de rendimiento: FPS, memoria estática y de vídeo (MB) y draw calls. F3 lo muestra
## u oculta (el ratón está capturado mientras se juega).
##
## 100% autocontenido: se adjunta a un CanvasLayer VACÍO y construye su propia UI
## en _ready(). En la esquina superior derecha quedan un botón "DBG" y, debajo,
## el panel de estadísticas. El panel se actualiza cada UPDATE_INTERVAL segundos;
## cuando está oculto se detiene el procesamiento y no consume CPU.
##
## Solo el botón captura toques; los contenedores y el panel usan
## MOUSE_FILTER_IGNORE para no bloquear la entrada táctil del juego.

const UPDATE_INTERVAL: float = 0.25
const BYTES_PER_MB: float = 1048576.0
const CANVAS_LAYER_INDEX: int = 100
const BUTTON_MIN_SIZE: Vector2 = Vector2(44.0, 44.0)  # Área táctil mínima recomendada.
const FONT_SIZE: int = 14
const BUTTON_ALPHA: float = 0.45

## Si está activo, el monitor se elimina en builds de exportación release.
@export var only_in_debug_builds: bool = true
## Si el panel de estadísticas empieza visible.
@export var start_visible: bool = true
## Distancia en píxeles al borde superior e izquierdo (además de la zona segura).
@export var screen_margin: int = 16

var _elapsed: float = 0.0
var _clock_text: String = ""
var _safe_area: Control
var _root: VBoxContainer
var _toggle_button: Button
var _stats_panel: MarginContainer
var _stats_label: Label


func _ready() -> void:
	if only_in_debug_builds and not OS.is_debug_build():
		queue_free()
		return

	layer = CANVAS_LAYER_INDEX
	process_mode = Node.PROCESS_MODE_ALWAYS  # Sigue midiendo con el juego en pausa.
	EventBus.time_of_day_changed.connect(_on_time_of_day_changed)
	_build_ui()
	_set_stats_visible(start_visible)


func _input(event: InputEvent) -> void:
	if event.is_action_pressed(&"debug_monitor"):
		_toggle_button.button_pressed = not _toggle_button.button_pressed


func _process(delta: float) -> void:
	_elapsed += delta
	if _elapsed < UPDATE_INTERVAL:
		return
	_elapsed = 0.0
	_refresh_stats()


func _build_ui() -> void:
	# El dinero y las estrellas ocupan la derecha; este monitor va arriba a la izquierda.
	_safe_area = Control.new()
	_safe_area.name = "SafeArea"
	_safe_area.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_safe_area)
	_root = VBoxContainer.new()
	_root.name = "Root"
	_root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_root.alignment = BoxContainer.ALIGNMENT_BEGIN

	_toggle_button = Button.new()
	_toggle_button.name = "ToggleButton"
	_toggle_button.text = "DBG"
	_toggle_button.toggle_mode = true
	_toggle_button.focus_mode = Control.FOCUS_NONE  # No roba el foco de la UI del juego.
	_toggle_button.mouse_filter = Control.MOUSE_FILTER_STOP  # Único nodo que recibe toques.
	_toggle_button.custom_minimum_size = BUTTON_MIN_SIZE
	_toggle_button.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	_toggle_button.flat = true
	_toggle_button.modulate.a = BUTTON_ALPHA
	_toggle_button.add_theme_font_size_override("font_size", FONT_SIZE)
	_toggle_button.set_pressed_no_signal(start_visible)
	_toggle_button.toggled.connect(_on_toggle_button_toggled)

	_stats_panel = MarginContainer.new()
	_stats_panel.name = "StatsPanel"
	_stats_panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_stats_panel.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN

	_stats_label = HudStyle.create_label("StatsLabel", FONT_SIZE, HudStyle.MUTED_COLOR)

	_stats_panel.add_child(_stats_label)
	_root.add_child(_toggle_button)
	_root.add_child(_stats_panel)
	_safe_area.add_child(_root)

	_root.position = Vector2(screen_margin, screen_margin)
	_on_viewport_resized()
	get_viewport().size_changed.connect(_on_viewport_resized)


func _on_viewport_resized() -> void:
	HudStyle.apply_safe_area(_safe_area)


func _refresh_stats() -> void:
	var fps: int = roundi(Performance.get_monitor(Performance.TIME_FPS))
	var static_memory_mb: float = Performance.get_monitor(Performance.MEMORY_STATIC) / BYTES_PER_MB
	var video_memory_mb: float = Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / BYTES_PER_MB
	var draw_calls: int = int(Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME))
	_stats_label.text = "FPS %d\nRAM %.1f MB\nVRAM %.0f MB\nDC %d" % [fps, static_memory_mb, video_memory_mb, draw_calls]
	var graphics: GraphicsSettings = GraphicsSettings.get_instance(get_tree())
	if graphics:
		_stats_label.text += "\nGPU %.1f ms\n%s %d%%" % [graphics.gpu_ms, graphics.get_label(), roundi(graphics.current_scale * 100.0)]
	if not _clock_text.is_empty():
		_stats_label.text += "\n" + _clock_text


func _set_stats_visible(should_show: bool) -> void:
	_stats_panel.visible = should_show
	set_process(should_show)
	if should_show:
		_elapsed = 0.0
		_refresh_stats()


func _on_toggle_button_toggled(is_pressed: bool) -> void:
	_set_stats_visible(is_pressed)


func _on_time_of_day_changed(hour: int, minute: int) -> void:
	_clock_text = "%02d:%02d" % [hour, minute]
