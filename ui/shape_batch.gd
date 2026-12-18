class_name ShapeBatch
extends RefCounted
## Lote de formas 2D suavizadas que se envían juntas a la GPU.
##
## Con draw_circle() y draw_polyline(antialiased) cada forma es un draw call: la interfaz
## llegaba a más de 500. Aquí se acumulan los triángulos y flush() los manda de una vez:
## un draw call por control, por muchas formas que tenga. El borde suave es una franja de
## FEATHER px que se desvanece, sin MSAA.
##
## Uso, dentro de _draw():
##   var batch: ShapeBatch = ShapeBatch.new()
##   batch.add_disc(...); batch.add_ring(...)
##   batch.flush(self)

## Medio ancho (px) de la franja suave.
const FEATHER: float = 0.6
const FULL_CIRCLE_STEP: float = 4.0
const MIN_CIRCLE_POINTS: int = 10
const MAX_CIRCLE_POINTS: int = 72

var _points: PackedVector2Array = PackedVector2Array()
var _colors: PackedColorArray = PackedColorArray()
var _indices: PackedInt32Array = PackedInt32Array()


## Dibuja lo acumulado en `canvas` y vacía el lote.
func flush(canvas: CanvasItem) -> void:
	if not _indices.is_empty():
		RenderingServer.canvas_item_add_triangle_array(canvas.get_canvas_item(), _indices, _points, _colors)
	_points.clear()
	_colors.clear()
	_indices.clear()


func add_disc(center: Vector2, radius: float, color: Color) -> void:
	var count: int = _get_circle_points(radius, TAU)
	var base: int = _add_point(center, color)
	var clear: Color = Color(color, 0.0)
	for index: int in count:
		var direction: Vector2 = Vector2.from_angle(TAU * index / count)
		_add_point(center + direction * maxf(radius - FEATHER, 0.0), color)
		_add_point(center + direction * (radius + FEATHER), clear)
	for index: int in count:
		var inner: int = base + 1 + index * 2
		var next_inner: int = base + 1 + ((index + 1) % count) * 2
		_indices.append_array([base, inner, next_inner])
		_add_quad(inner, inner + 1, next_inner + 1, next_inner)


## Arco (o aro completo) de `width` píxeles centrado en `radius`.
func add_ring(center: Vector2, radius: float, width: float, color: Color, from_angle: float = 0.0, to_angle: float = TAU) -> void:
	var count: int = _get_circle_points(radius, absf(to_angle - from_angle))
	var path: PackedVector2Array = PackedVector2Array()
	var normals: PackedVector2Array = PackedVector2Array()
	for index: int in count + 1:
		var direction: Vector2 = Vector2.from_angle(lerpf(from_angle, to_angle, float(index) / count))
		path.append(center + direction * radius)
		normals.append(direction)
	_add_band(path, normals, width, color)


## Línea recta con los lados suaves y los extremos rectos.
func add_line(from: Vector2, to: Vector2, width: float, color: Color) -> void:
	var normal: Vector2 = (to - from).orthogonal().normalized()
	_add_band(PackedVector2Array([from, to]), PackedVector2Array([normal, normal]), width, color)


## Trazo con extremos y esquinas redondeados. Con un color translúcido se notan los
## solapes: usar colores opacos.
func add_stroke(path: PackedVector2Array, width: float, color: Color) -> void:
	for index: int in path.size() - 1:
		add_line(path[index], path[index + 1], width, color)
	for point: Vector2 in path:
		add_disc(point, width * 0.5, color)


## Polígono relleno, cóncavo o convexo (sin repetir el primer punto).
func add_polygon(polygon: PackedVector2Array, color: Color) -> void:
	var triangles: PackedInt32Array = Geometry2D.triangulate_polygon(polygon)
	if triangles.is_empty():
		return
	var count: int = polygon.size()
	var base: int = _points.size()
	var outward: float = -1.0 if Geometry2D.is_polygon_clockwise(polygon) else 1.0
	for index: int in count:
		var before: Vector2 = (polygon[index] - polygon[posmod(index - 1, count)]).normalized()
		var after: Vector2 = (polygon[(index + 1) % count] - polygon[index]).normalized()
		var miter: Vector2 = (before.orthogonal() + after.orthogonal()).normalized() * outward
		_add_point(polygon[index], color)
		_add_point(polygon[index] + miter * FEATHER * 2.0, Color(color, 0.0))
	for index: int in triangles:
		_indices.append(base + index * 2)
	for index: int in count:
		var inner: int = base + index * 2
		var next_inner: int = base + ((index + 1) % count) * 2
		_add_quad(inner, inner + 1, next_inner + 1, next_inner)


## Contorno cerrado de un polígono.
func add_outline(polygon: PackedVector2Array, width: float, color: Color) -> void:
	for index: int in polygon.size():
		add_line(polygon[index], polygon[(index + 1) % polygon.size()], width, color)


## Rectángulo de bordes nítidos (alineado a píxeles).
func add_rect(rect: Rect2, color: Color) -> void:
	var base: int = _add_point(rect.position, color)
	_add_point(Vector2(rect.end.x, rect.position.y), color)
	_add_point(rect.end, color)
	_add_point(Vector2(rect.position.x, rect.end.y), color)
	_add_quad(base, base + 1, base + 2, base + 3)


## Banda a lo largo de `path`: núcleo opaco y una franja suave a cada lado.
func _add_band(path: PackedVector2Array, normals: PackedVector2Array, width: float, color: Color) -> void:
	var half: float = width * 0.5
	var core: float = maxf(half - FEATHER, 0.0)
	var clear: Color = Color(color, 0.0)
	var base: int = _points.size()
	for index: int in path.size():
		_add_point(path[index] - normals[index] * (half + FEATHER), clear)
		_add_point(path[index] - normals[index] * core, color)
		_add_point(path[index] + normals[index] * core, color)
		_add_point(path[index] + normals[index] * (half + FEATHER), clear)
	for index: int in path.size() - 1:
		var row: int = base + index * 4
		for column: int in 3:
			_add_quad(row + column, row + column + 1, row + column + 5, row + column + 4)


func _get_circle_points(radius: float, angle: float) -> int:
	return clampi(ceili(angle * radius / FULL_CIRCLE_STEP), MIN_CIRCLE_POINTS, MAX_CIRCLE_POINTS)


func _add_point(point: Vector2, color: Color) -> int:
	_points.append(point)
	_colors.append(color)
	return _points.size() - 1


func _add_quad(a: int, b: int, c: int, d: int) -> void:
	_indices.append_array([a, b, c, a, c, d])
