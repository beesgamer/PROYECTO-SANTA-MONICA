class_name HudStyle
extends RefCounted
## Estilo único de la interfaz: tipografía, colores, etiquetas y zona segura.
##
## Dirección de arte (ver "Dirección de Arte y UI" en CLAUDE.md): texto suelto sobre la
## imagen, legible por su sombra nítida y un contorno fino. Nada de cajas de fondo.

const TEXT_COLOR: Color = Color(0.96, 0.96, 0.94, 1.0)
const MUTED_COLOR: Color = Color(0.96, 0.96, 0.94, 0.66)
const MONEY_COLOR: Color = Color("7BC98F")
const ACCENT_COLOR: Color = Color(0.93, 0.79, 0.45, 1.0)
const GOOD_COLOR: Color = Color("7BC98F")
const WARNING_COLOR: Color = Color(0.91, 0.69, 0.32, 1.0)
const DANGER_COLOR: Color = Color(0.85, 0.31, 0.28, 1.0)
const SHADOW_COLOR: Color = Color(0.0, 0.0, 0.0, 0.8)
const OUTLINE_COLOR: Color = Color(0.0, 0.0, 0.0, 0.6)
const SHADOW_OFFSET: Vector2i = Vector2i(1, 2)
const OUTLINE_SIZE: int = 2

## Condensadas del sistema (iOS y macOS / Android); si no hay ninguna, la de Godot.
const FONT_NAMES: PackedStringArray = [
	"Avenir Next Condensed", "Roboto Condensed", "sans-serif-condensed", "Helvetica Neue",
]
const FONT_WEIGHT: int = 600
## Parte (px) del margen seguro que ya cubren los márgenes propios de cada elemento.
const SAFE_MARGIN_OVERLAP: float = 14.0

## Márgenes simulados (izquierda, arriba, derecha, abajo) para ver la muesca en la Mac.
static var simulated_safe_margins: Vector4 = Vector4.ZERO

static var _font: Font


static func get_font() -> Font:
	if _font == null:
		var system_font: SystemFont = SystemFont.new()
		system_font.font_names = FONT_NAMES
		system_font.font_weight = FONT_WEIGHT
		_font = system_font
	return _font


## Etiqueta sin fondo, con sombra nítida y contorno fino.
static func create_label(node_name: String, font_size: int, color: Color) -> Label:
	var label: Label = Label.new()
	label.name = node_name
	label.mouse_filter = Control.MOUSE_FILTER_IGNORE
	label.add_theme_font_override(&"font", get_font())
	label.add_theme_font_size_override(&"font_size", font_size)
	label.add_theme_color_override(&"font_color", color)
	label.add_theme_color_override(&"font_shadow_color", SHADOW_COLOR)
	label.add_theme_constant_override(&"shadow_offset_x", SHADOW_OFFSET.x)
	label.add_theme_constant_override(&"shadow_offset_y", SHADOW_OFFSET.y)
	label.add_theme_color_override(&"font_outline_color", OUTLINE_COLOR)
	label.add_theme_constant_override(&"outline_size", OUTLINE_SIZE)
	return label


## Texto centrado en `at` para los controles que se dibujan con _draw().
static func draw_centered_text(canvas: CanvasItem, at: Vector2, text: String, font_size: int, color: Color) -> void:
	var font: Font = get_font()
	var width: float = font.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1.0, font_size).x
	var baseline: Vector2 = Vector2(
		at.x - width * 0.5, at.y + (font.get_ascent(font_size) - font.get_descent(font_size)) * 0.5
	)
	var shadow: Color = Color(SHADOW_COLOR, SHADOW_COLOR.a * color.a)
	canvas.draw_string(font, baseline + Vector2(SHADOW_OFFSET), text, HORIZONTAL_ALIGNMENT_LEFT, -1.0, font_size, shadow)
	canvas.draw_string(font, baseline, text, HORIZONTAL_ALIGNMENT_LEFT, -1.0, font_size, color)


## Ajusta un Control a pantalla completa para que no pise la muesca ni el indicador de
## inicio. Llamarlo al crearlo y cada vez que cambie el tamaño de la ventana.
static func apply_safe_area(control: Control) -> void:
	var margins: Vector4 = get_safe_margins(control)
	control.set_anchors_preset(Control.PRESET_FULL_RECT)
	control.offset_left = margins.x
	control.offset_top = margins.y
	control.offset_right = -margins.z
	control.offset_bottom = -margins.w


## Márgenes (izquierda, arriba, derecha, abajo) en píxeles del viewport base.
static func get_safe_margins(control: Control) -> Vector4:
	var margins: Vector4 = simulated_safe_margins
	if OS.has_feature("mobile"):
		var window_size: Vector2 = Vector2(DisplayServer.window_get_size())
		var safe: Rect2 = Rect2(DisplayServer.get_display_safe_area())
		if window_size.x > 0.0 and window_size.y > 0.0 and safe.has_area():
			var to_canvas: Vector2 = control.get_viewport_rect().size / window_size
			margins = Vector4(
				safe.position.x * to_canvas.x,
				safe.position.y * to_canvas.y,
				(window_size.x - safe.end.x) * to_canvas.x,
				(window_size.y - safe.end.y) * to_canvas.y
			)
	var overlap: Vector4 = Vector4.ONE * SAFE_MARGIN_OVERLAP
	return (margins - overlap).max(Vector4.ZERO)
