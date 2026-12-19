extends SceneTree
## Modela los dos puentes y los coloca, con las rutas que dependen de ellos. Repetible.
##   godot --headless --path . -s res://tools/build_puentes.gd
## Va después de build_santa_monica.gd y de suelo_zona.gd; necesita datos/mapa.json al día.
##
## Puente Cabadas (1833, peatonal): mampostería, siete arcos de medio punto con dovelas de cantera, cornisa,
## contrafuertes redondos que suben hasta el pretil, piso de adoquín y bolardos en las dos entradas.
## Puente Padre Hidalgo: losa y trabes de concreto sobre marcos de cuatro columnas, y barandal de concreto.
## La colisión de la calzada, las banquetas y los pretiles es la de build_santa_monica.gd: no cambia.
##
## Coordenadas de cada puente: s = metros desde el extremo sur, u = a la derecha del eje, y = altura.

const ZONE: String = "res://world/santa_monica/zone_03_ribera_puente.tscn"
const LEVEL: String = "res://levels/santa_monica_alpha.tscn"
const MESHES: String = "res://world/santa_monica/meshes/"
const MAP: String = "res://tools/la_piedad/datos/mapa.json"
const STREETS: String = "res://assets/materials/streets/calles_%s.tres"
const CONCRETE: String = "res://assets/materials/world/concreto_puente.tres"
const PAINT: String = "res://assets/materials/streets/pintura_vial.tres"
const BOTTOM: float = -2.2
const STEPS: int = 26  # los mismos tramos que la colisión de la calzada
const RAIL: float = 0.35
const CURB: float = 0.14
const BEVEL: float = 0.45
## Cabadas: estribo + 7 arcos + 6 pilas = 65 m.
const ARCHES: int = 7
const SPAN: float = 6.4
const PIER: float = 2.5
const ABUTMENT: float = 2.6
const ARCH_STEPS: int = 16
const RING: float = 0.48
const DRUM: float = 1.12
const CROWN: float = 0.85
## Texturas de piedra: 5 m por repetición. El concreto, 3 m.
const STONE_TILE: float = 5.0
const CONCRETE_TILE: float = 3.0


## Capas de una malla: una superficie por material.
class Builder:
	var tile: float = STONE_TILE
	var tools: Dictionary[String, SurfaceTool] = {}
	var faces: PackedVector3Array = PackedVector3Array()

	func layer(key: String) -> SurfaceTool:
		if not tools.has(key):
			var tool: SurfaceTool = SurfaceTool.new()
			tool.begin(Mesh.PRIMITIVE_TRIANGLES)
			tools[key] = tool
		return tools[key]

	## Cuadrilátero que mira hacia `facing`. Colores por vértice; `smooth`, normales por vértice.
	func quad(key: String, p: Array[Vector3], uv: Array[Vector2], colors: Array[Color], facing: Vector3, solid: bool = false, smooth: Array[Vector3] = []) -> void:
		var normal: Vector3 = (p[2] - p[0]).cross(p[1] - p[3])
		if normal.length() < 0.00001:
			return
		normal = normal.normalized()
		var order: PackedInt32Array = PackedInt32Array([0, 1, 2, 0, 2, 3])
		if normal.dot(facing) < 0.0:
			normal = -normal
		# En Godot la cara visible va en el sentido de las agujas del reloj.
		if (p[1] - p[0]).cross(p[2] - p[0]).dot(normal) + (p[2] - p[0]).cross(p[3] - p[0]).dot(normal) > 0.0:
			order = PackedInt32Array([0, 2, 1, 0, 3, 2])
		var tool: SurfaceTool = layer(key)
		for triangle: int in 2:
			var a: int = order[triangle * 3]
			var b: int = order[triangle * 3 + 1]
			var c: int = order[triangle * 3 + 2]
			if (p[b] - p[a]).cross(p[c] - p[a]).length() < 0.00001:
				continue
			for index: int in [a, b, c]:
				tool.set_normal(smooth[index] if not smooth.is_empty() else normal)
				tool.set_uv(uv[index] / tile)
				tool.set_color(colors[index])
				tool.add_vertex(p[index])
				if solid:
					faces.append(p[index])

	func build(materials: Dictionary[String, Material]) -> ArrayMesh:
		var mesh: ArrayMesh = ArrayMesh.new()
		for key: String in tools:
			tools[key].index()
			tools[key].generate_tangents()
			tools[key].commit(mesh)
			mesh.surface_set_name(mesh.get_surface_count() - 1, key)
			mesh.surface_set_material(mesh.get_surface_count() - 1, materials[key])
		return mesh


var _noise: FastNoiseLite = FastNoiseLite.new()
# Puente que se está modelando.
var _start: Vector3
var _along: Vector3
var _side: Vector3
var _length: float
var _y0: float
var _y1: float
var _hump: float
var _half: float
var _edge: float
var _origin: Vector3
var _ends: Dictionary[int, float] = {}


func _init() -> void:
	_noise.seed = 1833
	_noise.frequency = 0.35
	_run.call_deferred()


func _run() -> void:
	var map: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(MAP))
	var zone: Node3D = (load(ZONE) as PackedScene).instantiate(PackedScene.GEN_EDIT_STATE_MAIN) as Node3D
	root.add_child(zone)
	for info: Dictionary in map["puentes"]:
		var bridge: Node3D = zone.get_node(String(info["nombre"])) as Node3D
		_read(info, bridge)
		if info["nombre"] == "PuenteCabadas":
			_build_stone(bridge)
		else:
			_build_concrete(bridge)
	root.remove_child(zone)
	_save(zone, ZONE)
	_update_routes(map)
	quit()


# --- Geometría común ------------------------------------------------------------------------

## El eje y las alturas salen de los pretiles de mapa.json (los mismos con los que se hizo la colisión).
func _read(info: Dictionary, bridge: Node3D) -> void:
	var rails: Array = info["pretiles"]
	var a: Vector3 = (_vec(rails[0][0]) + _vec(rails[1][0])) * 0.5
	var b: Vector3 = (_vec(rails[0][-1]) + _vec(rails[1][-1])) * 0.5
	_y0 = a.y - CURB
	_y1 = b.y - CURB
	a.y = 0.0
	b.y = 0.0
	_start = a
	_length = a.distance_to(b)
	_along = (b - a) / _length
	_side = _along.cross(Vector3.UP)
	_half = float(info["calzada"]) * 0.5
	_edge = _half + float(info["banqueta"])
	_hump = 0.9 if info["nombre"] == "PuenteCabadas" else 0.4
	_origin = bridge.position
	# En los extremos la banqueta termina a la altura de lo que haya al otro lado: se lee de la colisión.
	_ends.clear()
	var surface: StaticBody3D = bridge.get_node("ColisionCalzada") as StaticBody3D
	for end: int in 2:
		for lateral: int in [-1, 1]:
			var s: float = -0.03 if end == 0 else _length + 0.03
			var best: float = 0.0
			for shape: Node in surface.get_children():
				var concave: ConcavePolygonShape3D = (shape as CollisionShape3D).shape as ConcavePolygonShape3D
				if concave == null:
					continue
				for vertex: Vector3 in concave.get_faces():
					var from_start: Vector3 = vertex + (shape as Node3D).position + _origin - _start
					if absf(from_start.dot(_along) - s) < 0.03 and absf(from_start.dot(_side) - lateral * (_half + BEVEL)) < 0.03:
						best = maxf(best, from_start.y - _deck(s))
			_ends[end * 2 + (1 if lateral > 0 else 0)] = best


func _deck(s: float) -> float:
	var t: float = clampf(s / _length, 0.0, 1.0)
	var k: float = t * t * (3.0 - 2.0 * t)
	return _y0 + (_y1 - _y0) * (0.5 * t + 0.5 * k) + _hump * 0.5 * (1.0 - cos(TAU * t))


func _at(s: float, u: float, y: float) -> Vector3:
	return _start + _along * s + _side * u + Vector3.UP * y - _origin


func _walk(step: int, lateral: int) -> float:
	if step == 0 or step == STEPS:
		return _ends[(0 if step == 0 else 2) + (1 if lateral > 0 else 0)]
	return CURB


func _cut(step: int) -> float:
	return _length * step / float(STEPS) + (-0.03 if step == 0 else (0.03 if step == STEPS else 0.0))


## Suciedad: verdín junto al agua, chorreras bajo la cornisa y manchas sueltas.
func _tone(s: float, u: float, y: float, base: Color = Color.WHITE) -> Color:
	var blotch: float = 1.0 + 0.16 * _noise.get_noise_3d(s, u, y)
	var wet: float = 1.0 - smoothstep(0.15, 1.5, y + 0.5 * _noise.get_noise_2d(s * 2.0, u))
	var under: float = smoothstep(1.9, 0.2, _deck(s) - y) * smoothstep(-0.1, 0.5, _noise.get_noise_2d(s * 5.0, 40.0 + u))
	var color: Color = base * blotch * (1.0 - 0.3 * under)
	color = color.lerp(Color(0.4, 0.43, 0.34) * base, wet * 0.75)
	color.a = 1.0
	return color


## Pared entre s0 y s1, de `low` a `high`, en franjas de un metro para que la suciedad tenga detalle.
func _wall(out: Builder, key: String, u: float, s0: float, s1: float, low0: float, low1: float, high0: float, high1: float, facing: Vector3, solid: bool, base: Color = Color.WHITE) -> void:
	var rows: int = maxi(1, ceili(maxf(high0 - low0, high1 - low1) / 1.1))
	for row: int in rows:
		var a: float = row / float(rows)
		var b: float = (row + 1) / float(rows)
		var y: PackedFloat32Array = PackedFloat32Array([lerpf(low0, high0, a), lerpf(low1, high1, a), lerpf(low1, high1, b), lerpf(low0, high0, b)])
		var at: PackedFloat32Array = PackedFloat32Array([s0, s1, s1, s0])
		var p: Array[Vector3] = []
		var uv: Array[Vector2] = []
		var colors: Array[Color] = []
		for index: int in 4:
			p.append(_at(at[index], u, y[index]))
			uv.append(Vector2(at[index], -y[index]))
			colors.append(_tone(at[index], u, y[index], base))
		out.quad(key, p, uv, colors, facing, solid)


## Pared transversal (a lo ancho del puente).
func _cross_wall(out: Builder, key: String, s: float, u0: float, u1: float, low: float, high: float, facing: Vector3, solid: bool, base: Color = Color.WHITE) -> void:
	var rows: int = maxi(1, ceili((high - low) / 1.1))
	for row: int in rows:
		var a: float = lerpf(low, high, row / float(rows))
		var b: float = lerpf(low, high, (row + 1) / float(rows))
		out.quad(key, [_at(s, u0, a), _at(s, u1, a), _at(s, u1, b), _at(s, u0, b)], [Vector2(u0, -a), Vector2(u1, -a), Vector2(u1, -b), Vector2(u0, -b)],
				[_tone(s, u0, a, base), _tone(s, u1, a, base), _tone(s, u1, b, base), _tone(s, u0, b, base)], facing, solid)


## Perfil (u, altura sobre la calzada) extruido a lo largo del puente: cornisas, pretiles y albardillas.
func _sweep(out: Builder, key: String, profile: PackedVector2Array, lateral: int, base: Color = Color.WHITE, from: float = 0.0, to: float = -1.0, closed: bool = false) -> void:
	var last: float = _length if to < 0.0 else to
	var middle: Vector2 = Vector2.ZERO
	for point: Vector2 in profile:
		middle += point / profile.size()
	for step: int in STEPS * 2:
		var s0: float = lerpf(from, last, step / float(STEPS * 2))
		var s1: float = lerpf(from, last, (step + 1) / float(STEPS * 2))
		var travel: float = 0.0
		for index: int in profile.size() - (0 if closed else 1):
			var a: Vector2 = profile[index]
			var b: Vector2 = profile[(index + 1) % profile.size()]
			var outward: Vector2 = Vector2(b.y - a.y, a.x - b.x)
			if outward.dot((a + b) * 0.5 - middle) < 0.0:
				outward = -outward
			var size: float = a.distance_to(b)
			var y0: float = _deck(s0)
			var y1: float = _deck(s1)
			out.quad(key, [_at(s0, lateral * a.x, y0 + a.y), _at(s1, lateral * a.x, y1 + a.y), _at(s1, lateral * b.x, y1 + b.y), _at(s0, lateral * b.x, y0 + b.y)],
					[Vector2(s0, travel), Vector2(s1, travel), Vector2(s1, travel + size), Vector2(s0, travel + size)],
					[_tone(s0, a.x, y0 + a.y, base), _tone(s1, a.x, y1 + a.y, base), _tone(s1, b.x, y1 + b.y, base), _tone(s0, b.x, y0 + b.y, base)],
					_side * lateral * outward.x + Vector3.UP * outward.y)
			travel += size
	for end: int in 2 if closed and profile.size() == 4 else 0:
		var s: float = from if end == 0 else last
		var p: Array[Vector3] = []
		var uv: Array[Vector2] = []
		var colors: Array[Color] = []
		for point: Vector2 in profile:
			p.append(_at(s, lateral * point.x, _deck(s) + point.y))
			uv.append(point)
			colors.append(_tone(s, point.x, _deck(s) + point.y, base))
		out.quad(key, p, uv, colors, _along * (-1.0 if end == 0 else 1.0))


## Cilindro vertical o medio cilindro (de `a0` a `a1`; 0 = hacia +u, crece hacia +s).
func _drum(out: Builder, key: String, s: float, u: float, r0: float, r1: float, low: float, high: float, a0: float, a1: float, sides: int, solid: bool, cap: bool = false, base: Color = Color.WHITE) -> void:
	var rows: int = maxi(1, ceili((high - low) / 1.1))
	for side: int in sides:
		var b0: float = lerpf(a0, a1, side / float(sides))
		var b1: float = lerpf(a0, a1, (side + 1) / float(sides))
		var d0: Vector2 = Vector2(cos(b0), sin(b0))
		var d1: Vector2 = Vector2(cos(b1), sin(b1))
		var n0: Vector3 = _side * d0.x + _along * d0.y
		var n1: Vector3 = _side * d1.x + _along * d1.y
		for row: int in rows:
			var t0: float = row / float(rows)
			var t1: float = (row + 1) / float(rows)
			var y0: float = lerpf(low, high, t0)
			var y1: float = lerpf(low, high, t1)
			var q0: float = lerpf(r0, r1, t0)
			var q1: float = lerpf(r0, r1, t1)
			out.quad(key, [_at(s + d0.y * q0, u + d0.x * q0, y0), _at(s + d1.y * q0, u + d1.x * q0, y0), _at(s + d1.y * q1, u + d1.x * q1, y1), _at(s + d0.y * q1, u + d0.x * q1, y1)],
					[Vector2(s + b0 * r0, -y0), Vector2(s + b1 * r0, -y0), Vector2(s + b1 * r0, -y1), Vector2(s + b0 * r0, -y1)],
					[_tone(s + d0.y, u + d0.x, y0, base), _tone(s + d1.y, u + d1.x, y0, base), _tone(s + d1.y, u + d1.x, y1, base), _tone(s + d0.y, u + d0.x, y1, base)],
					n0 + n1, solid, [n0, n1, n1, n0])
		if cap:
			var top: Color = _tone(s, u, high, base)
			out.quad(key, [_at(s, u, high), _at(s + d0.y * r1, u + d0.x * r1, high), _at(s + d1.y * r1, u + d1.x * r1, high), _at(s, u, high)],
					[Vector2(s, u), Vector2(s + d0.y * r1, u + d0.x * r1), Vector2(s + d1.y * r1, u + d1.x * r1), Vector2(s, u)], [top, top, top, top], Vector3.UP, solid)


# --- Puente Cabadas -------------------------------------------------------------------------

func _build_stone(bridge: Node3D) -> void:
	var out: Builder = Builder.new()
	var face: float = _edge + RAIL
	var top: Callable = func(s: float) -> float: return _deck(s) - 0.02
	var piers: PackedFloat32Array = PackedFloat32Array()
	var s: float = ABUTMENT
	for lateral: int in [-1, 1]:
		_wall(out, "Mamposteria", lateral * face, 0.0, ABUTMENT, BOTTOM, BOTTOM, _deck(0.0), _deck(ABUTMENT), _side * lateral, true)
		_wall(out, "Mamposteria", lateral * face, _length - ABUTMENT, _length, BOTTOM, BOTTOM, _deck(_length - ABUTMENT), _deck(_length), _side * lateral, true)
	_cross_wall(out, "Mamposteria", 0.0, -face, face, BOTTOM, _deck(0.0) - 0.3, -_along, true)
	_cross_wall(out, "Mamposteria", _length, -face, face, BOTTOM, _deck(_length) - 0.3, _along, true)
	for arch: int in ARCHES:
		var radius: float = SPAN * 0.5
		var center: float = s + radius
		var spring: float = minf(_deck(s), _deck(s + SPAN)) - CROWN - radius
		_add_arch(out, center, radius, spring, face, top)
		# Caras interiores de las pilas, con su imposta de cantera en el arranque.
		_cross_wall(out, "Mamposteria", s, -face, face, BOTTOM, spring, _along, true)
		_cross_wall(out, "Mamposteria", s + SPAN, -face, face, BOTTOM, spring, -_along, true)
		for side: int in 2:
			var edge: float = s if side == 0 else s + SPAN
			var sale: float = 0.09 if side == 0 else -0.09
			_cross_wall(out, "Silleria", edge + sale, -face, face, spring - 0.26, spring, _along * signf(sale), false)
			var shade: Color = Color(0.9, 0.88, 0.85)
			for y: float in [spring - 0.26, spring]:
				out.quad("Silleria", [_at(edge, -face, y), _at(edge, face, y), _at(edge + sale, face, y), _at(edge + sale, -face, y)], [Vector2(-face, 0.0), Vector2(face, 0.0), Vector2(face, 0.09), Vector2(-face, 0.09)], [shade, shade, shade, shade], Vector3.DOWN if y < spring else Vector3.UP)
		s += SPAN
		if arch < ARCHES - 1:
			for lateral: int in [-1, 1]:
				_wall(out, "Mamposteria", lateral * face, s, s + PIER, BOTTOM, BOTTOM, _deck(s), _deck(s + PIER), _side * lateral, true)
			piers.append(s + PIER * 0.5)
			s += PIER
	for at: float in piers:
		for lateral: int in [-1, 1]:
			_add_buttress(out, at, lateral, face)
	for lateral: int in [-1, 1]:
		# Cornisa de dos molduras, pretil de mampostería y albardilla de cantera.
		_sweep(out, "Silleria", PackedVector2Array([Vector2(face, -0.36), Vector2(face + 0.07, -0.32), Vector2(face + 0.07, -0.2), Vector2(face + 0.16, -0.12), Vector2(face + 0.16, 0.0), Vector2(face, 0.05)]), lateral)
		_sweep(out, "Mamposteria", PackedVector2Array([Vector2(face, 0.0), Vector2(face, CURB + 0.9)]), lateral)
		_sweep(out, "Silleria", PackedVector2Array([Vector2(_edge - 0.05, CURB + 0.88), Vector2(_edge - 0.05, CURB + 1.01), Vector2(face + 0.06, CURB + 1.01), Vector2(face + 0.06, CURB + 0.88)]), lateral, Color(1.06, 1.04, 1.0), 0.0, -1.0, true)
		for end: int in 2:
			var at: float = 0.0 if end == 0 else _length
			_cross_wall(out, "Mamposteria", at, lateral * _edge, lateral * face, _deck(at) - 0.5, _deck(at) + CURB + 0.9, _along * (-1.0 if end == 0 else 1.0), false)
	_add_inner_rails(out)
	_add_paving(out, "Adoquin", "Losa")
	var posts: PackedVector3Array = PackedVector3Array()
	for at: float in [2.8, _length - 2.8]:
		for u: float in [-2.9, -1.45, 0.0, 1.45, 2.9]:
			var ground: float = _deck(at) + (CURB * clampf((absf(u) - _half) / BEVEL, 0.0, 1.0))
			_drum(out, "Silleria", at, u, 0.17, 0.17, ground - 0.1, ground + 0.12, 0.0, TAU, 10, false, true)
			_drum(out, "Silleria", at, u, 0.13, 0.11, ground + 0.1, ground + 0.68, 0.0, TAU, 10, false)
			_drum(out, "Silleria", at, u, 0.15, 0.15, ground + 0.66, ground + 0.74, 0.0, TAU, 10, false, true)
			_drum(out, "Silleria", at, u, 0.13, 0.05, ground + 0.74, ground + 0.86, 0.0, TAU, 10, false, true)
			posts.append(_at(at, u, ground + 0.43))
	var materials: Dictionary[String, Material] = {}
	for key: String in ["Mamposteria", "Silleria", "Adoquin", "Losa"]:
		materials[key] = load(STREETS % key.to_lower()) as Material
	_place(bridge, out, materials, "Arcos", posts)


## Muro sobre el arco, dovelas, intradós de sillares.
func _add_arch(out: Builder, center: float, radius: float, spring: float, face: float, top: Callable) -> void:
	for step: int in ARCH_STEPS:
		var a0: float = PI * step / ARCH_STEPS
		var a1: float = PI * (step + 1) / ARCH_STEPS
		var c0: Vector2 = Vector2(-cos(a0), sin(a0))
		var c1: Vector2 = Vector2(-cos(a1), sin(a1))
		var s0: float = center + c0.x * radius
		var s1: float = center + c1.x * radius
		var y0: float = spring + c0.y * radius
		var y1: float = spring + c1.y * radius
		var arc0: float = a0 * radius
		var arc1: float = a1 * radius
		for lateral: int in [-1, 1]:
			_wall(out, "Mamposteria", lateral * face, s0, s1, y0, y1, float(top.call(s0)), float(top.call(s1)), _side * lateral, true)
			var u: float = lateral * (face + 0.07)
			var o0: Vector2 = Vector2(center, spring) + c0 * (radius + RING)
			var o1: Vector2 = Vector2(center, spring) + c1 * (radius + RING)
			# Dovelas alternas de tono: se lee cada piedra del arco.
			var tint: Color = Color(1.08, 1.04, 0.98) if step % 2 == 0 else Color(0.9, 0.87, 0.84)
			out.quad("Silleria", [_at(s0, u, y0), _at(s1, u, y1), _at(o1.x, u, o1.y), _at(o0.x, u, o0.y)], [Vector2(0.0, arc0), Vector2(0.0, arc1), Vector2(RING, arc1), Vector2(RING, arc0)],
					[_tone(s0, u, y0, tint), _tone(s1, u, y1, tint), _tone(o1.x, u, o1.y, tint), _tone(o0.x, u, o0.y, tint)], _side * lateral)
			var inner: float = lateral * face
			var out0: Vector3 = _along * c0.x + Vector3.UP * c0.y
			out.quad("Silleria", [_at(o0.x, inner, o0.y), _at(o1.x, inner, o1.y), _at(o1.x, u, o1.y), _at(o0.x, u, o0.y)], [Vector2(0.0, arc0), Vector2(0.0, arc1), Vector2(0.07, arc1), Vector2(0.07, arc0)], [tint, tint, tint, tint], out0)
		var deep: float = face + 0.07
		var columns: int = 4
		for column: int in columns:
			var u0: float = lerpf(-deep, deep, column / float(columns))
			var u1: float = lerpf(-deep, deep, (column + 1) / float(columns))
			var n0: Vector3 = -(_along * c0.x + Vector3.UP * c0.y)
			var n1: Vector3 = -(_along * c1.x + Vector3.UP * c1.y)
			# Más oscuro hacia el centro del puente: ahí casi no llega el cielo.
			var k0: Color = Color.WHITE * lerpf(0.62, 1.0, pow(absf(u0) / deep, 2.0))
			var k1: Color = Color.WHITE * lerpf(0.62, 1.0, pow(absf(u1) / deep, 2.0))
			out.quad("Silleria", [_at(s0, u0, y0), _at(s0, u1, y0), _at(s1, u1, y1), _at(s1, u0, y1)], [Vector2(u0, arc0), Vector2(u1, arc0), Vector2(u1, arc1), Vector2(u0, arc1)],
					[_tone(s0, u0, y0, k0), _tone(s0, u1, y0, k1), _tone(s1, u1, y1, k1), _tone(s1, u0, y1, k0)], n0 + n1, true, [n0, n0, n1, n1])


## Contrafuerte redondo sobre cada pila: zócalo ancho, fuste, anillo en la cornisa y remate sobre el pretil.
func _add_buttress(out: Builder, s: float, lateral: int, face: float) -> void:
	var a0: float = -PI * 0.5 if lateral > 0 else PI * 0.5
	var a1: float = a0 + PI
	var u: float = lateral * face
	var deck: float = _deck(s)
	var crown: float = deck + CURB + 1.12
	_drum(out, "Mamposteria", s, u, DRUM + 0.2, DRUM + 0.16, BOTTOM, 1.0, a0, a1, 14, true)
	_drum(out, "Silleria", s, u, DRUM + 0.2, DRUM + 0.02, 1.0, 1.14, a0, a1, 14, false)
	_drum(out, "Mamposteria", s, u, DRUM, DRUM, 1.0, crown - 0.14, a0, a1, 14, true)
	_drum(out, "Silleria", s, u, DRUM + 0.02, DRUM + 0.17, deck - 0.36, deck - 0.2, a0, a1, 14, false)
	_drum(out, "Silleria", s, u, DRUM + 0.17, DRUM + 0.17, deck - 0.2, deck, a0, a1, 14, false, true)
	_drum(out, "Silleria", s, u, DRUM + 0.09, DRUM + 0.09, crown - 0.14, crown, a0, a1, 14, true, true, Color(1.06, 1.04, 1.0))
	# Dado que une el remate con el pretil, visto desde el piso del puente.
	var inner: float = lateral * (_edge - 0.05)
	var s0: float = s - DRUM - 0.09
	var s1: float = s + DRUM + 0.09
	_cross_wall(out, "Silleria", s0, inner, u, crown - 0.16, crown, -_along, false)
	_cross_wall(out, "Silleria", s1, inner, u, crown - 0.16, crown, _along, false)
	_wall(out, "Silleria", inner, s0, s1, crown - 0.16, crown - 0.16, crown, crown, -_side * lateral, false)
	var light: Color = Color(1.05, 1.03, 1.0)
	out.quad("Silleria", [_at(s0, inner, crown), _at(s1, inner, crown), _at(s1, u, crown), _at(s0, u, crown)], [Vector2(s0, inner), Vector2(s1, inner), Vector2(s1, u), Vector2(s0, u)], [light, light, light, light], Vector3.UP, true)


## Cara interior del pretil.
func _add_inner_rails(out: Builder) -> void:
	for lateral: int in [-1, 1]:
		for step: int in STEPS * 2:
			var s0: float = _length * step / float(STEPS * 2)
			var s1: float = _length * (step + 1) / float(STEPS * 2)
			_wall(out, "Mamposteria", lateral * _edge, s0, s1, _deck(s0), _deck(s1), _deck(s0) + CURB + 0.9, _deck(s1) + CURB + 0.9, -_side * lateral, false)


## Calzada, guarnición biselada y banquetas, con los mismos cortes que la colisión.
func _add_paving(out: Builder, road: String, walk: String) -> void:
	for step: int in STEPS:
		var s0: float = _cut(step)
		var s1: float = _cut(step + 1)
		var y0: float = _deck(s0)
		var y1: float = _deck(s1)
		if not road.is_empty():
			# Más claro por el centro, donde pisa la gente.
			for half: int in 4:
				var u0: float = lerpf(-_half, _half, half / 4.0)
				var u1: float = lerpf(-_half, _half, (half + 1) / 4.0)
				var k0: Color = Color.WHITE * lerpf(1.22, 0.86, absf(u0) / _half)
				var k1: Color = Color.WHITE * lerpf(1.22, 0.86, absf(u1) / _half)
				out.quad(road, [_at(s0, u0, y0), _at(s0, u1, y0), _at(s1, u1, y1), _at(s1, u0, y1)], [Vector2(u0, s0), Vector2(u1, s0), Vector2(u1, s1), Vector2(u0, s1)], [k0, k1, k1, k0], Vector3.UP)
		for lateral: int in [-1, 1]:
			var z0: float = y0 + _walk(step, lateral)
			var z1: float = y1 + _walk(step + 1, lateral)
			var m: float = lateral * _half
			var b: float = lateral * (_half + BEVEL)
			var e: float = lateral * _edge
			var curb: Color = Color(0.92, 0.92, 0.9)
			var dirty: Color = Color(0.72, 0.72, 0.7)
			out.quad(walk, [_at(s0, m, y0), _at(s1, m, y1), _at(s1, b, z1), _at(s0, b, z0)], [Vector2(s0, m), Vector2(s1, m), Vector2(s1, b), Vector2(s0, b)], [dirty, dirty, curb, curb], Vector3.UP)
			out.quad(walk, [_at(s0, b, z0), _at(s1, b, z1), _at(s1, e, z1), _at(s0, e, z0)], [Vector2(s0, b), Vector2(s1, b), Vector2(s1, e), Vector2(s0, e)], [curb, curb, dirty, dirty], Vector3.UP)


# --- Puente Padre Hidalgo -------------------------------------------------------------------

func _build_concrete(bridge: Node3D) -> void:
	var out: Builder = Builder.new()
	out.tile = CONCRETE_TILE
	var key: String = "Concreto"
	var face: float = _edge + RAIL
	var shade: Color = Color(0.7, 0.7, 0.7)
	_add_paving(out, "", key)
	for lateral: int in [-1, 1]:
		# Canto de la losa con goterón y guarda del barandal.
		_sweep(out, key, PackedVector2Array([Vector2(face - 0.3, -0.42), Vector2(face, -0.42), Vector2(face + 0.06, -0.36), Vector2(face + 0.06, CURB + 0.24), Vector2(_edge - 0.02, CURB + 0.24), Vector2(_edge - 0.02, 0.0)]), lateral)
		_sweep(out, key, PackedVector2Array([Vector2(_edge + 0.02, CURB + 0.86), Vector2(_edge + 0.02, CURB + 1.04), Vector2(face - 0.02, CURB + 1.04), Vector2(face - 0.02, CURB + 0.86)]), lateral, Color(1.08, 1.08, 1.06), 0.0, -1.0, true)
		_sweep(out, key, PackedVector2Array([Vector2(_edge + 0.1, CURB + 0.48), Vector2(_edge + 0.1, CURB + 0.62), Vector2(face - 0.1, CURB + 0.62), Vector2(face - 0.1, CURB + 0.48)]), lateral, Color.WHITE, 0.0, -1.0, true)
		var count: int = 40
		for post: int in count + 1:
			var s: float = clampf(_length * post / float(count), 0.14, _length - 0.14)
			_block(out, key, s - 0.12, s + 0.12, lateral * (_edge + 0.03), lateral * (face - 0.03), _deck(s) + CURB + 0.2, _deck(s) + CURB + 0.9)
	# Doble línea amarilla: es de doble sentido y no se rebasa sobre el puente.
	var yellow: Color = Color(0.85, 0.68, 0.2)
	for step: int in STEPS:
		var s0: float = _cut(step)
		var s1: float = _cut(step + 1)
		for u: float in [-0.14, 0.14]:
			out.quad("Pintura", [_at(s0, u - 0.06, _deck(s0) + 0.02), _at(s0, u + 0.06, _deck(s0) + 0.02), _at(s1, u + 0.06, _deck(s1) + 0.02), _at(s1, u - 0.06, _deck(s1) + 0.02)], [Vector2(u, s0), Vector2(u, s0), Vector2(u, s1), Vector2(u, s1)], [yellow, yellow, yellow, yellow], Vector3.UP)
	# Losa por debajo y cinco trabes.
	for step: int in STEPS:
		var s0: float = _cut(step)
		var s1: float = _cut(step + 1)
		out.quad(key, [_at(s0, -face, _deck(s0) - 0.42), _at(s0, face, _deck(s0) - 0.42), _at(s1, face, _deck(s1) - 0.42), _at(s1, -face, _deck(s1) - 0.42)], [Vector2(s0, -face), Vector2(s0, face), Vector2(s1, face), Vector2(s1, -face)], [shade, shade, shade, shade], Vector3.DOWN, true)
		for beam: int in 5:
			var u: float = lerpf(-face + 0.75, face - 0.75, beam / 4.0)
			for lateral: int in [-1, 1]:
				var tint: Color = Color(0.92, 0.92, 0.92) if absi(beam - 2) == 2 and signi(beam - 2) == lateral else shade
				_wall(out, key, u + lateral * 0.21, s0, s1, _deck(s0) - 1.3, _deck(s1) - 1.3, _deck(s0) - 0.4, _deck(s1) - 0.4, _side * lateral, true, tint)
			out.quad(key, [_at(s0, u - 0.21, _deck(s0) - 1.3), _at(s0, u + 0.21, _deck(s0) - 1.3), _at(s1, u + 0.21, _deck(s1) - 1.3), _at(s1, u - 0.21, _deck(s1) - 1.3)], [Vector2(s0, 0.0), Vector2(s0, 0.42), Vector2(s1, 0.42), Vector2(s1, 0.0)], [shade, shade, shade, shade], Vector3.DOWN, true)
	# Marcos: cabezal y cuatro columnas redondas, cada 13 m.
	for bent: int in range(1, 6):
		var s: float = _length * bent / 6.0
		var under: float = _deck(s) - 1.28
		_block(out, key, s - 0.55, s + 0.55, -face + 0.35, face - 0.35, under - 0.75, under, true)
		for column: int in 4:
			var u: float = lerpf(-face + 1.1, face - 1.1, column / 3.0)
			_drum(out, key, s, u, 0.42, 0.42, BOTTOM, under - 0.74, 0.0, TAU, 14, true)
			_drum(out, key, s, u, 0.72, 0.72, BOTTOM, 0.22, 0.0, TAU, 14, true, true)
		# Junta de dilatación: franja oscura que cruza el asfalto.
		for part: int in 4:
			var u0: float = lerpf(-_half, _half, part / 4.0)
			var u1: float = lerpf(-_half, _half, (part + 1) / 4.0)
			var dark: Color = Color(0.2, 0.2, 0.2)
			out.quad(key, [_at(s - 0.09, u0, _deck(s - 0.09) + 0.016), _at(s - 0.09, u1, _deck(s - 0.09) + 0.016), _at(s + 0.09, u1, _deck(s + 0.09) + 0.016), _at(s + 0.09, u0, _deck(s + 0.09) + 0.016)], [Vector2(0.0, u0), Vector2(0.0, u1), Vector2(0.18, u1), Vector2(0.18, u0)], [dark, dark, dark, dark], Vector3.UP)
	for s: float in [0.6, _length - 0.6]:
		_block(out, key, s - 0.6, s + 0.6, -face + 0.04, face - 0.04, BOTTOM, _deck(s) - 0.43, true)
	_place(bridge, out, {"Concreto": load(CONCRETE) as Material, "Pintura": load(PAINT) as Material}, "Pilas", PackedVector3Array())


func _block(out: Builder, key: String, s0: float, s1: float, u0: float, u1: float, low: float, high: float, solid: bool = false) -> void:
	var a: float = minf(u0, u1)
	var b: float = maxf(u0, u1)
	_wall(out, key, a, s0, s1, low, low, high, high, -_side, solid)
	_wall(out, key, b, s0, s1, low, low, high, high, _side, solid)
	_cross_wall(out, key, s0, a, b, low, high, -_along, solid)
	_cross_wall(out, key, s1, a, b, low, high, _along, solid)
	for y: float in [low, high]:
		var color: Color = _tone(s0, a, y)
		out.quad(key, [_at(s0, a, y), _at(s1, a, y), _at(s1, b, y), _at(s0, b, y)], [Vector2(s0, a), Vector2(s1, a), Vector2(s1, b), Vector2(s0, b)], [color, color, color, color], Vector3.DOWN if y == low else Vector3.UP, solid)


# --- Escenas --------------------------------------------------------------------------------

func _place(bridge: Node3D, out: Builder, materials: Dictionary[String, Material], support: String, posts: PackedVector3Array) -> void:
	var art: Node3D = bridge.get_node("ArtRoot") as Node3D
	var file: String = MESHES + String(bridge.name).to_lower()
	for old: String in ["Pretiles", support, "Estructura"] + (["Calzada"] if materials.has("Adoquin") else []):
		var node: Node = art.get_node_or_null(old)
		if node != null:
			art.remove_child(node)
			node.free()
	var mesh: ArrayMesh = out.build(materials)
	ResourceSaver.save(mesh, file + "_estructura.res", ResourceSaver.FLAG_COMPRESS)
	var instance: MeshInstance3D = MeshInstance3D.new()
	instance.name = "Estructura"
	instance.mesh = load(file + "_estructura.res") as Mesh
	art.add_child(instance)
	instance.owner = bridge.owner
	var shape: ConcavePolygonShape3D = ConcavePolygonShape3D.new()
	shape.set_faces(out.faces)
	ResourceSaver.save(shape, file + "_estructura_col.res", ResourceSaver.FLAG_COMPRESS)
	var body: StaticBody3D = bridge.get_node("Collision") as StaticBody3D
	var collision: CollisionShape3D = body.get_node(support) as CollisionShape3D
	collision.shape = load(file + "_estructura_col.res") as Shape3D
	for child: Node in body.get_children():
		if String(child.name).begins_with("Bolardo"):
			body.remove_child(child)
			child.free()
	var cylinder: CylinderShape3D = CylinderShape3D.new()
	cylinder.radius = 0.17
	cylinder.height = 1.0
	for index: int in posts.size():
		var post: CollisionShape3D = CollisionShape3D.new()
		post.name = "Bolardo%02d" % (index + 1)
		post.shape = cylinder
		post.position = posts[index]
		body.add_child(post)
		post.owner = bridge.owner
	var triangles: int = 0
	for surface: int in mesh.get_surface_count():
		triangles += floori(mesh.surface_get_array_index_len(surface) / 3.0)
	print(bridge.name, ": ", triangles, " triángulos, ", floori(out.faces.size() / 3.0), " de colisión, ", posts.size(), " bolardos")


## Circuito del tráfico, red de calles y texto de la misión. Cambia solo esas líneas del nivel: si se guarda
## empaquetándolo desde un script, pierde los uid (la escena principal del proyecto se busca por el suyo).
func _update_routes(map: Dictionary) -> void:
	var text: String = FileAccess.get_file_as_string(LEVEL)
	var curve: PackedStringArray = PackedStringArray()
	var circuit: Array = map["circuito"]
	for index: int in circuit.size() + 1:
		curve.append("0, 0, 0, 0, 0, 0, " + _numbers(circuit[index % circuit.size()]))
	var curve_at: int = text.find("[sub_resource type=\"Curve3D\"")
	text = _set_line(text, curve_at, "\"points\": ", "PackedVector3Array(%s)," % ", ".join(curve))
	text = _set_line(text, curve_at, "\"tilts\": ", "PackedFloat32Array(%s)" % ", ".join(_zeros(curve.size())))
	text = _set_line(text, curve_at, "point_count = ", str(curve.size()))
	var points: PackedStringArray = PackedStringArray()
	for point: Array in map["red_calles"]["puntos"]:
		points.append(_numbers(point))
	var links: PackedStringArray = PackedStringArray()
	for link: float in map["red_calles"]["enlaces"]:
		links.append(str(int(link)))
	var paths: PackedStringArray = PackedStringArray()
	for point: Array in map["pasos_peatonales"]:
		paths.append(_numbers(point))
	var roads_at: int = text.find("[node name=\"RoadGraph\"")
	text = _set_line(text, roads_at, "points = ", "PackedVector3Array(%s)" % ", ".join(points))
	text = _set_line(text, roads_at, "links = ", "PackedInt32Array(%s)" % ", ".join(links))
	text = _set_line(text, roads_at, "footpaths = ", "PackedVector3Array(%s)" % ", ".join(paths))
	text = _set_line(text, text.find("[node name=\"MissionManager\""), "dropoff_objective = ", "\"Cruza el Lerma: a pie por el Puente Cabadas o en coche por Padre Hidalgo\"")
	var file: FileAccess = FileAccess.open(LEVEL, FileAccess.WRITE)
	file.store_string(text)
	print(LEVEL, ": circuito de ", curve.size(), " puntos, red de ", points.size())


## Cambia el valor de una propiedad del bloque que empieza en `section` (o la añade al final del bloque).
func _set_line(text: String, section: int, key: String, value: String) -> String:
	var end: int = text.find("\n\n", section)
	var from: int = text.find("\n" + key, section)
	if from < 0 or from > end:
		return text.insert(end, "\n" + key + value)
	var line_end: int = text.find("\n", from + 1)
	return text.substr(0, from + 1) + key + value + text.substr(line_end)


func _numbers(values: Array) -> String:
	return "%s, %s, %s" % [str(values[0]), str(values[1]), str(values[2])]


func _zeros(count: int) -> PackedStringArray:
	var zeros: PackedStringArray = PackedStringArray()
	zeros.resize(count)
	zeros.fill("0")
	return zeros


func _save(node: Node, path: String) -> void:
	var packed: PackedScene = PackedScene.new()
	packed.pack(node)
	print(path, " guardado: ", error_string(ResourceSaver.save(packed, path)))
	node.free()


func _vec(values: Array) -> Vector3:
	return Vector3(float(values[0]), float(values[1]), float(values[2]))
