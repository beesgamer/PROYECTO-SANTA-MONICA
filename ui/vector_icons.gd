class_name VectorIcons
extends RefCounted
## Iconos geométricos de la interfaz, hechos de triángulos (ShapeBatch).
##
## Sin texturas ni nodos: cualquier Control los añade a su lote con VectorIcons.add().
## Cada icono está definido en un cuadro de -1 a 1 y se escala con `extent` (media
## anchura en píxeles), así que sirve para cualquier tamaño y resolución.

enum Icon {
	NONE, FIST, RETICLE, SCOPE, JUMP, RUN, RELOAD, WEAPON_WHEEL, PISTOL, SMG,
	GAS, BRAKE, HANDBRAKE, SIREN, CAR, EXIT, BAG, SAVE, USE,
}


static func add(batch: ShapeBatch, icon: Icon, center: Vector2, extent: float, color: Color) -> void:
	var pen: Pen = Pen.new(batch, center, extent, color)
	match icon:
		Icon.FIST:
			_draw_fist(pen)
		Icon.RETICLE:
			pen.arc(Vector2.ZERO, 0.62, 0.0, TAU, 0.1)
			for direction: Vector2 in [Vector2.UP, Vector2.DOWN, Vector2.LEFT, Vector2.RIGHT]:
				pen.line([direction * 0.42, direction * 0.95], 0.12)
			pen.dot(Vector2.ZERO, 0.11)
		Icon.SCOPE:
			_draw_scope(pen)
		Icon.JUMP:
			pen.line([Vector2(0.0, 0.5), Vector2(0.0, -0.55)], 0.2)
			pen.line([Vector2(-0.5, -0.15), Vector2(0.0, -0.68), Vector2(0.5, -0.15)], 0.2)
			pen.line([Vector2(-0.42, 0.82), Vector2(0.42, 0.82)], 0.12)
		Icon.RUN:
			_draw_runner(pen)
		Icon.RELOAD:
			pen.arc(Vector2.ZERO, 0.72, deg_to_rad(-50.0), deg_to_rad(220.0), 0.13)
			pen.shape([Vector2(0.12, -0.8), Vector2(0.66, -0.84), Vector2(0.28, -0.3)])
			pen.line([Vector2(0.0, -0.16), Vector2(0.0, 0.32)], 0.26)
		Icon.WEAPON_WHEEL:
			for sector: int in 3:
				var middle: float = -PI * 0.5 + TAU / 3.0 * sector
				pen.arc(Vector2.ZERO, 0.95, middle - 0.86, middle + 0.86, 0.1)
			_draw_pistol(Pen.new(batch, center + Vector2(0.02, 0.04) * extent, extent * 0.6, color))
		Icon.PISTOL:
			_draw_pistol(pen)
		Icon.SMG:
			_draw_smg(pen)
		Icon.GAS:
			_draw_pedal(pen, Vector2(0.34, 0.82), 4)
		Icon.BRAKE:
			_draw_pedal(pen, Vector2(0.74, 0.46), 2)
		Icon.HANDBRAKE:
			pen.arc(Vector2.ZERO, 0.56, 0.0, TAU, 0.1)
			pen.arc(Vector2.ZERO, 0.88, deg_to_rad(-48.0), deg_to_rad(48.0), 0.1)
			pen.arc(Vector2.ZERO, 0.88, deg_to_rad(132.0), deg_to_rad(228.0), 0.1)
			pen.line([Vector2(-0.12, 0.3), Vector2(-0.12, -0.28), Vector2(0.06, -0.28)], 0.12)
			pen.arc(Vector2(0.06, -0.12), 0.16, -PI * 0.5, PI * 0.5, 0.12)
			pen.line([Vector2(0.06, 0.04), Vector2(-0.12, 0.04)], 0.12)
		Icon.SIREN:
			pen.shape([
				Vector2(-0.46, 0.4), Vector2(-0.42, -0.02), Vector2(-0.26, -0.28), Vector2(0.0, -0.38),
				Vector2(0.26, -0.28), Vector2(0.42, -0.02), Vector2(0.46, 0.4),
			])
			pen.line([Vector2(-0.64, 0.64), Vector2(0.64, 0.64)], 0.16)
			for angle: float in [-155.0, -122.0, -90.0, -58.0, -25.0]:
				var ray: Vector2 = Vector2.from_angle(deg_to_rad(angle))
				pen.line([ray * 0.62, ray * 0.92], 0.1)
		Icon.CAR:
			_draw_car(pen)
		Icon.EXIT:
			pen.line([Vector2(0.0, -0.74), Vector2(-0.68, -0.74), Vector2(-0.68, 0.74), Vector2(0.0, 0.74)], 0.13)
			pen.line([Vector2(-0.24, 0.0), Vector2(0.74, 0.0)], 0.15)
			pen.line([Vector2(0.4, -0.36), Vector2(0.78, 0.0), Vector2(0.4, 0.36)], 0.15)
		Icon.BAG:
			pen.shape([Vector2(-0.62, -0.28), Vector2(0.62, -0.28), Vector2(0.72, 0.82), Vector2(-0.72, 0.82)])
			pen.arc(Vector2(0.0, -0.34), 0.34, PI, TAU, 0.12)
		Icon.SAVE:
			pen.line([
				Vector2(-0.7, -0.7), Vector2(0.4, -0.7), Vector2(0.72, -0.38), Vector2(0.72, 0.72),
				Vector2(-0.7, 0.72), Vector2(-0.7, -0.7),
			], 0.12)
			pen.box(Vector2(-0.36, -0.7), Vector2(0.24, -0.28))
			pen.box(Vector2(-0.4, 0.14), Vector2(0.42, 0.72))
		Icon.USE:
			pen.arc(Vector2.ZERO, 0.6, 0.0, TAU, 0.12)
			pen.dot(Vector2.ZERO, 0.24)


## Icono del arma (WeaponSystem.WeaponId).
static func get_weapon_icon(weapon_slot: int) -> Icon:
	match weapon_slot:
		WeaponSystem.WeaponId.PISTOL:
			return Icon.PISTOL
		WeaponSystem.WeaponId.SMG:
			return Icon.SMG
	return Icon.FIST


static func _draw_fist(pen: Pen) -> void:
	# Nudillos de frente, pulgar cruzado y muñeca.
	for finger: int in 4:
		var x: float = -0.57 + finger * 0.38
		var top: float = -0.5 if finger == 1 or finger == 2 else -0.42
		pen.line([Vector2(x, top), Vector2(x, -0.06)], 0.32)
	pen.line([Vector2(-0.56, 0.3), Vector2(0.18, 0.3)], 0.28)
	pen.shape([Vector2(0.4, 0.16), Vector2(0.73, 0.16), Vector2(0.66, 0.5), Vector2(0.4, 0.56)])
	pen.shape([Vector2(-0.46, 0.54), Vector2(0.32, 0.54), Vector2(0.5, 0.62), Vector2(0.44, 0.95), Vector2(-0.42, 0.95)])


static func _draw_scope(pen: Pen) -> void:
	pen.arc(Vector2.ZERO, 0.84, 0.0, TAU, 0.15)
	pen.line([Vector2(-0.84, 0.0), Vector2(0.84, 0.0)], 0.06)
	pen.line([Vector2(0.0, -0.84), Vector2(0.0, 0.84)], 0.06)
	for step: float in [-0.5, -0.25, 0.25, 0.5]:
		pen.line([Vector2(step, -0.09), Vector2(step, 0.09)], 0.06)
		pen.line([Vector2(-0.09, step), Vector2(0.09, step)], 0.06)


static func _draw_runner(pen: Pen) -> void:
	pen.dot(Vector2(0.34, -0.74), 0.18)
	pen.line([Vector2(0.14, -0.38), Vector2(-0.08, 0.1)], 0.3)
	pen.line([Vector2(0.18, -0.4), Vector2(0.42, -0.06), Vector2(0.74, -0.2)], 0.14)
	pen.line([Vector2(0.08, -0.42), Vector2(-0.34, -0.4), Vector2(-0.54, -0.1)], 0.14)
	pen.line([Vector2(-0.04, 0.12), Vector2(0.34, 0.32), Vector2(0.24, 0.84)], 0.17)
	pen.line([Vector2(-0.1, 0.12), Vector2(-0.24, 0.52), Vector2(-0.74, 0.58)], 0.17)


static func _draw_pistol(pen: Pen) -> void:
	pen.shape([
		Vector2(-0.82, -0.5), Vector2(0.86, -0.5), Vector2(0.9, -0.44), Vector2(0.9, -0.16), Vector2(0.12, -0.14),
		Vector2(-0.12, -0.02), Vector2(-0.36, 0.64), Vector2(-0.84, 0.64), Vector2(-0.6, -0.06), Vector2(-0.82, -0.2),
	])
	pen.line([Vector2(0.28, -0.14), Vector2(0.22, 0.16), Vector2(-0.14, 0.18)], 0.08)
	pen.line([Vector2(0.06, -0.12), Vector2(0.0, 0.04)], 0.07)


static func _draw_smg(pen: Pen) -> void:
	pen.box(Vector2(-0.42, -0.36), Vector2(0.52, -0.04))
	pen.box(Vector2(0.52, -0.28), Vector2(0.96, -0.14))
	pen.box(Vector2(0.28, -0.48), Vector2(0.38, -0.34))
	pen.line([Vector2(-0.42, -0.26), Vector2(-0.94, -0.26), Vector2(-0.94, 0.16)], 0.1)
	pen.shape([Vector2(-0.34, -0.06), Vector2(-0.08, -0.06), Vector2(-0.2, 0.46), Vector2(-0.46, 0.46)])
	pen.shape([Vector2(0.12, -0.06), Vector2(0.34, -0.06), Vector2(0.44, 0.62), Vector2(0.22, 0.62)])


## Pedal con estrías: alto el acelerador, ancho el freno.
static func _draw_pedal(pen: Pen, half: Vector2, ridges: int) -> void:
	pen.line([
		Vector2(-half.x, -half.y), Vector2(half.x, -half.y), Vector2(half.x, half.y),
		Vector2(-half.x, half.y), Vector2(-half.x, -half.y),
	], 0.12)
	for ridge: int in ridges:
		var y: float = lerpf(-half.y, half.y, (ridge + 1.0) / (ridges + 1.0))
		pen.line([Vector2(-half.x + 0.2, y), Vector2(half.x - 0.2, y)], 0.1)


static func _draw_car(pen: Pen) -> void:
	# Perfil de sedán; las ruedas quedan separadas por un hueco.
	pen.shape([
		Vector2(-0.95, 0.18), Vector2(-0.92, -0.12), Vector2(-0.56, -0.18), Vector2(-0.34, -0.5), Vector2(0.24, -0.5),
		Vector2(0.54, -0.16), Vector2(0.9, -0.06), Vector2(0.95, 0.18),
	])
	for x: float in [-0.52, 0.52]:
		pen.dot(Vector2(x, 0.36), 0.2)


# ---------------------------------------------------------------------------
# Lápiz: convierte las coordenadas del icono (-1..1) en píxeles y suaviza los bordes.
# ---------------------------------------------------------------------------
class Pen extends RefCounted:
	var _batch: ShapeBatch
	var _center: Vector2
	var _extent: float
	var _color: Color

	func _init(batch: ShapeBatch, center: Vector2, extent: float, color: Color) -> void:
		_batch = batch
		_center = center
		_extent = extent
		_color = color

	## Trazo con extremos y esquinas redondeados.
	func line(points: Array[Vector2], width: float) -> void:
		_batch.add_stroke(_to_pixels(points), width * _extent, _color)

	## Silueta rellena.
	func shape(points: Array[Vector2]) -> void:
		_batch.add_polygon(_to_pixels(points), _color)

	func box(from: Vector2, to: Vector2) -> void:
		shape([from, Vector2(to.x, from.y), to, Vector2(from.x, to.y)])

	func dot(at: Vector2, radius: float) -> void:
		_batch.add_disc(_center + at * _extent, radius * _extent, _color)

	func arc(at: Vector2, radius: float, from_angle: float, to_angle: float, width: float) -> void:
		_batch.add_ring(_center + at * _extent, radius * _extent, width * _extent, _color, from_angle, to_angle)

	func _to_pixels(points: Array[Vector2]) -> PackedVector2Array:
		var path: PackedVector2Array = PackedVector2Array()
		for point: Vector2 in points:
			path.append(_center + point * _extent)
		return path
