extends SceneTree
## OJO: solo genera ya el neumático y el rin. El resto del sedán sale de tools/build_sedan.py
## (Blender) + tools/importar_sedan.gd.
##
## Carrocería de sedán por secciones y ruedas (sin assets externos), en el marco local de
## BodyMesh: BodyMesh a 0.55 m del suelo, frente hacia -Z, ruedas en x = ±0.85, z = ±1.35,
## radio 0.36. Escribe en assets/models/vehicles/:
##   sedan_shell.res      carrocería pintada, cerrada (una superficie: VehicleArt la pinta)
##   sedan_greenhouse.res cristales (vehicle_glass.tres)
##   sedan_roof.res       techo y pilares pintados (nodo PaintRoof)
##   sedan_trim.res       parrilla, defensas, espejos y molduras (dark_trim.tres)
##   sedan_doors.res      paneles de puerta (LowerMesh de las patrullas)
##   sedan_tire.res       neumático (vehicle_tire.tres), eje en X, centrado en el origen
##   sedan_rim.res        rin de cinco rayos con maza (vehicle_rim.tres); cara exterior hacia +X
##   godot --headless --path . -s res://tools/build_vehicle_meshes.gd
##
## Orientación: en Godot la cara visible es la de normal -cross(b - a, c - a). Cada triángulo
## pasa por _tri() con una dirección "hacia fuera" y se ordena según ella, así ninguna cara
## queda del revés (la trasera hueca que se veía venía de ahí). Se comprueba al final.

const OUT: String = "res://assets/models/vehicles/"
const Y0: float = 0.55          # altura de BodyMesh sobre el suelo
const WHEEL_Z: float = 1.35
const WHEEL_Y: float = 0.36 - Y0
const ARCH: float = 0.43
const FRONT: float = -2.15
const BACK: float = 2.15
const TIRE_RADIUS: float = 0.36
const TIRE_WIDTH: float = 0.24
const RIM_RADIUS: float = 0.235
const SEGMENTS: int = 28
## Grupo de suavizado "ninguno": tapas y cajas con aristas vivas.
const FLAT: int = 0xFFFFFFFF

var _wrong: int = 0
var _total: int = 0


func _init() -> void:
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(OUT))
	_save(_tire(), load("res://assets/materials/vehicle_tire.tres") as Material, "sedan_tire")
	_save(_rim(), load("res://assets/materials/vehicle_rim.tres") as Material, "sedan_rim")
	print("carrocería de sedán en %s (%d triángulos, %d del revés)" % [OUT, _total, _wrong])
	quit()


func _save(st: SurfaceTool, material: Material, file: String) -> void:
	st.generate_normals()
	st.generate_tangents()
	var arrays: Array = st.commit_to_arrays()
	_check(arrays, file)
	var mesh: ArrayMesh = ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	if material != null:
		mesh.surface_set_material(0, material)
	mesh.resource_name = file
	ResourceSaver.save(mesh, OUT + file + ".res", ResourceSaver.FLAG_COMPRESS)


## Cuenta triángulos cuya cara visible no coincide con la normal generada (debe dar 0).
func _check(arrays: Array, file: String) -> void:
	var v: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	var n: PackedVector3Array = arrays[Mesh.ARRAY_NORMAL]
	var idx: PackedInt32Array = arrays[Mesh.ARRAY_INDEX] if arrays[Mesh.ARRAY_INDEX] != null else PackedInt32Array()
	var count: int = idx.size() / 3 if not idx.is_empty() else v.size() / 3
	var bad: int = 0
	for t: int in count:
		var i0: int = idx[t * 3] if not idx.is_empty() else t * 3
		var i1: int = idx[t * 3 + 1] if not idx.is_empty() else t * 3 + 1
		var i2: int = idx[t * 3 + 2] if not idx.is_empty() else t * 3 + 2
		var face: Vector3 = -(v[i1] - v[i0]).cross(v[i2] - v[i0])
		if face.length_squared() > 1e-12 and face.dot(n[i0] + n[i1] + n[i2]) < 0.0:
			bad += 1
	_total += count
	_wrong += bad
	if bad > 0:
		push_warning("%s: %d triángulos con la normal contraria a su cara" % [file, bad])


func _new() -> SurfaceTool:
	var st: SurfaceTool = SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	return st


## Triángulo visible desde el lado `outward`.
func _tri(st: SurfaceTool, a: Vector3, b: Vector3, c: Vector3, outward: Vector3) -> void:
	var cross: Vector3 = (b - a).cross(c - a)
	if cross.length_squared() < 1e-14:
		return
	var points: Array[Vector3] = [a, b, c]
	if cross.dot(outward) > 0.0:
		points = [a, c, b]
	for p: Vector3 in points:
		st.set_uv(Vector2(p.z + p.x * 0.3, p.y) * 0.5)
		st.add_vertex(p)


func _quad(st: SurfaceTool, p0: Vector3, p1: Vector3, p2: Vector3, p3: Vector3, outward: Vector3) -> void:
	_tri(st, p0, p1, p2, outward)
	_tri(st, p0, p2, p3, outward)


func _stations(from: float, to: float, step: float) -> PackedFloat32Array:
	var list: PackedFloat32Array = PackedFloat32Array()
	var z: float = from
	while z < to - step * 0.5:
		list.append(z)
		z += step
	list.append(to)
	return list


## Une anillos consecutivos; `center` da, para cada punto, el punto interior respecto al cual
## se mide "hacia fuera".
func _loft(st: SurfaceTool, rings: Array[PackedVector3Array], closed: bool, centers: PackedVector3Array) -> void:
	for r: int in rings.size() - 1:
		var a: PackedVector3Array = rings[r]
		var b: PackedVector3Array = rings[r + 1]
		var n: int = a.size()
		var mid: Vector3 = (centers[r] + centers[r + 1]) * 0.5
		for i: int in (n if closed else n - 1):
			var j: int = (i + 1) % n
			var c: Vector3 = (a[i] + a[j] + b[j] + b[i]) * 0.25
			_quad(st, a[i], a[j], b[j], b[i], c - mid)


func _cap(st: SurfaceTool, ring: PackedVector3Array, outward: Vector3) -> void:
	st.set_smooth_group(FLAT)
	var c: Vector3 = Vector3.ZERO
	for p: Vector3 in ring:
		c += p
	c /= ring.size()
	for i: int in ring.size():
		_tri(st, c, ring[i], ring[(i + 1) % ring.size()], outward)
	st.set_smooth_group(0)


func _box(st: SurfaceTool, center: Vector3, size: Vector3) -> void:
	st.set_smooth_group(FLAT)
	var h: Vector3 = size * 0.5
	for axis: int in 3:
		for sign_: float in [-1.0, 1.0]:
			var n: Vector3 = Vector3.ZERO
			n[axis] = sign_
			var u: Vector3 = Vector3.ZERO
			u[(axis + 1) % 3] = h[(axis + 1) % 3]
			var v: Vector3 = Vector3.ZERO
			v[(axis + 2) % 3] = h[(axis + 2) % 3]
			var c: Vector3 = center + n * h[axis]
			_quad(st, c - u - v, c + u - v, c + u + v, c - u + v, n)
	st.set_smooth_group(0)


# --- Perfil de la carrocería baja ------------------------------------------------------

func _top(z: float) -> float:
	# Cofre que sube al parabrisas, cintura y cajuela.
	if z < -0.78:
		var t: float = clampf((z - FRONT) / (-0.78 - FRONT), 0.0, 1.0)
		return lerpf(0.18, 0.4, 1.0 - pow(1.0 - t, 2.2))
	if z < 1.2:
		return 0.4 + 0.02 * smoothstep(-0.78, 1.2, z)
	var r: float = clampf((z - 1.2) / (BACK - 1.2), 0.0, 1.0)
	return lerpf(0.42, 0.32, pow(r, 3.0))


func _bottom(z: float) -> float:
	var y: float = -0.27 + 0.08 * smoothstep(-1.8, FRONT, z) + 0.06 * smoothstep(1.85, BACK, z)
	for wz: float in [-WHEEL_Z, WHEEL_Z]:
		var dz: float = absf(z - wz)
		if dz < ARCH:
			y = maxf(y, WHEEL_Y + sqrt(ARCH * ARCH - dz * dz))
	return minf(y, _top(z) - 0.08)


func _half_width(z: float) -> float:
	# Las ruedas (x = ±0.85, 0.24 de ancho) quedan dentro de las salpicaderas.
	var w: float = 0.98
	w -= 0.07 * pow(smoothstep(-1.75, FRONT, z), 1.6)
	w -= 0.06 * pow(smoothstep(1.85, BACK, z), 1.6)
	return w


## Sección cerrada de la carrocería baja en z (de abajo a la izquierda, por arriba, a la derecha).
func _section(z: float) -> PackedVector3Array:
	var w: float = _half_width(z)
	var yb: float = _bottom(z)
	var yt: float = _top(z)
	var ys: float = yt - 0.035
	var mid: float = lerpf(yb, ys, 0.45)
	var pts: PackedVector2Array = [
		Vector2(-w * 0.9, yb), Vector2(-w, yb + 0.06), Vector2(-w - 0.01, mid), Vector2(-w, ys - 0.03),
		Vector2(-w * 0.95, ys), Vector2(-w * 0.75, yt - 0.005), Vector2(0.0, yt),
		Vector2(w * 0.75, yt - 0.005), Vector2(w * 0.95, ys), Vector2(w, ys - 0.03), Vector2(w + 0.01, mid),
		Vector2(w, yb + 0.06), Vector2(w * 0.9, yb)]
	var ring: PackedVector3Array = PackedVector3Array()
	for p: Vector2 in pts:
		ring.append(Vector3(p.x, p.y, z))
	return ring


func _shell() -> SurfaceTool:
	var st: SurfaceTool = _new()
	var rings: Array[PackedVector3Array] = []
	var centers: PackedVector3Array = PackedVector3Array()
	for z: float in _stations(FRONT, BACK, 0.05):
		rings.append(_section(z))
		centers.append(Vector3(0.0, (_bottom(z) + _top(z)) * 0.5, z))
	_loft(st, rings, true, centers)
	# Frente y trasera cerradas: la defensa trasera y la cajuela ya no dejan ver el interior.
	_cap(st, rings[0], Vector3.FORWARD)
	_cap(st, rings[-1], Vector3.BACK)
	return st


# --- Cabina ----------------------------------------------------------------------------

func _roof_height(z: float) -> float:
	if z < -0.05:
		var t: float = clampf((z + 0.8) / 0.75, 0.0, 1.0)
		return lerpf(0.4, 0.86, sin(t * PI * 0.5) * 0.35 + t * 0.65)
	if z < 0.62:
		return 0.865
	var r: float = clampf((z - 0.62) / (1.22 - 0.62), 0.0, 1.0)
	return lerpf(0.865, 0.43, r * r * 0.4 + r * 0.6)


func _cabin_ring(z: float, grow: float) -> PackedVector3Array:
	var yb: float = 0.39
	var yt: float = _roof_height(z) + grow
	var wb: float = 0.9 + grow
	var wt: float = lerpf(0.9, 0.7, clampf((yt - yb) / 0.46, 0.0, 1.0)) + grow
	return PackedVector3Array([
		Vector3(-wb, yb, z), Vector3(-wt, yt - 0.05, z), Vector3(-wt * 0.8, yt, z),
		Vector3(wt * 0.8, yt, z), Vector3(wt, yt - 0.05, z), Vector3(wb, yb, z)])


func _cabin_part(st: SurfaceTool, span: Vector2, points: Array[int], grow: float) -> void:
	var rings: Array[PackedVector3Array] = []
	var centers: PackedVector3Array = PackedVector3Array()
	for z: float in _stations(span.x, span.y, 0.05):
		var full: PackedVector3Array = _cabin_ring(z, grow)
		var ring: PackedVector3Array = PackedVector3Array()
		for i: int in points:
			ring.append(full[i])
		rings.append(ring)
		centers.append(Vector3(0.0, 0.2, z))
	_loft(st, rings, false, centers)


func _greenhouse() -> SurfaceTool:
	var st: SurfaceTool = _new()
	_cabin_part(st, Vector2(-0.8, 1.22), [0, 1, 2, 3, 4, 5], 0.0)
	# Medallón: tapa trasera entre el techo caído y la cajuela.
	var back: PackedVector3Array = _cabin_ring(1.22, 0.0)
	_cap(st, back, Vector3.BACK)
	return st


func _roof() -> SurfaceTool:
	# Techo (sobre el cristal) y pilares B y C como bandas pintadas, 8 mm por fuera.
	var st: SurfaceTool = _new()
	_cabin_part(st, Vector2(-0.12, 0.66), [1, 2, 3, 4], 0.008)
	_cabin_part(st, Vector2(0.2, 0.3), [0, 1, 2], 0.008)
	_cabin_part(st, Vector2(0.2, 0.3), [3, 4, 5], 0.008)
	_cabin_part(st, Vector2(0.95, 1.22), [0, 1], 0.008)
	_cabin_part(st, Vector2(0.95, 1.22), [4, 5], 0.008)
	# Pilares A: tiras a lo largo del borde del parabrisas.
	for side: float in [-1.0, 1.0]:
		var prev: PackedVector3Array = PackedVector3Array()
		for z: float in _stations(-0.8, -0.05, 0.05):
			var full: PackedVector3Array = _cabin_ring(z, 0.008)
			var low: Vector3 = full[0] if side < 0.0 else full[5]
			var high: Vector3 = full[1] if side < 0.0 else full[4]
			var edge: Vector3 = high.lerp(low, 0.15)
			var strip: PackedVector3Array = PackedVector3Array([edge, edge + Vector3(-side * 0.09, 0.02, 0.0)])
			if not prev.is_empty():
				_quad(st, prev[0], prev[1], strip[1], strip[0], Vector3(side * 0.6, 0.6, -0.5))
			prev = strip
	return st


func _trim() -> SurfaceTool:
	var st: SurfaceTool = _new()
	_box(st, Vector3(0, 0.05, FRONT - 0.01), Vector3(0.9, 0.12, 0.04))          # parrilla
	_box(st, Vector3(0, -0.13, FRONT + 0.02), Vector3(1.5, 0.08, 0.08))         # toma baja
	_box(st, Vector3(0, -0.15, BACK + 0.0), Vector3(1.6, 0.1, 0.07))            # defensa trasera
	_box(st, Vector3(0, 0.02, BACK + 0.012), Vector3(0.52, 0.13, 0.02))         # placa
	for side: float in [-1.0, 1.0]:
		_box(st, Vector3(side * 1.0, 0.47, -0.66), Vector3(0.14, 0.09, 0.07))   # espejos
		_box(st, Vector3(side * 0.94, 0.44, -0.69), Vector3(0.06, 0.03, 0.03))  # brazo del espejo
		_box(st, Vector3(side * 0.975, -0.23, 0.0), Vector3(0.03, 0.06, 1.7))   # estribo
		_box(st, Vector3(side * 0.985, 0.37, 0.25), Vector3(0.02, 0.025, 1.85))  # moldura de cintura
	return st


func _doors() -> SurfaceTool:
	# Paneles de puerta entre los pasos de rueda, 6 mm por fuera de la carrocería.
	var st: SurfaceTool = _new()
	for side: float in [-1.0, 1.0]:
		var prev: PackedVector3Array = PackedVector3Array()
		for z: float in _stations(-WHEEL_Z + ARCH + 0.02, WHEEL_Z - ARCH - 0.02, 0.1):
			var s: PackedVector3Array = _section(z)
			var lo: Vector3 = s[1] if side < 0.0 else s[11]
			var mi: Vector3 = s[2] if side < 0.0 else s[10]
			var top: Vector3 = s[3] if side < 0.0 else s[9]
			var hi: Vector3 = Vector3(mi.x, lerpf(mi.y, top.y, 0.85), z)
			var off: Vector3 = Vector3(side * 0.006, 0.0, 0.0)
			var ring: PackedVector3Array = PackedVector3Array([lo + off, mi + off, hi + off])
			if not prev.is_empty():
				for i: int in 2:
					_quad(st, prev[i], prev[i + 1], ring[i + 1], ring[i], Vector3(side, 0.0, 0.0))
			prev = ring
	return st


# --- Ruedas (eje en X) -----------------------------------------------------------------

## Superficie de revolución de un perfil cerrado (x a lo largo del eje, r radial).
func _lathe(st: SurfaceTool, profile: PackedVector2Array, segments: int) -> void:
	var centroid: Vector2 = Vector2.ZERO
	for p: Vector2 in profile:
		centroid += p
	centroid /= profile.size()
	for s: int in segments:
		var a0: float = TAU * s / segments
		var a1: float = TAU * (s + 1) / segments
		for i: int in profile.size():
			var p: Vector2 = profile[i]
			var q: Vector2 = profile[(i + 1) % profile.size()]
			var mid: Vector2 = (p + q) * 0.5
			var am: float = (a0 + a1) * 0.5
			var outward: Vector3 = Vector3(mid.x - centroid.x, (mid.y - centroid.y) * cos(am), (mid.y - centroid.y) * sin(am))
			# En el flanco el perfil es casi radial: la dirección del segmento decide.
			var seg: Vector2 = q - p
			var normal2: Vector2 = Vector2(seg.y, -seg.x).normalized()
			if normal2.dot(mid - centroid) < 0.0:
				normal2 = -normal2
			outward = Vector3(normal2.x, normal2.y * cos(am), normal2.y * sin(am))
			_quad(st, _rev(p, a0), _rev(q, a0), _rev(q, a1), _rev(p, a1), outward)


func _rev(p: Vector2, angle: float) -> Vector3:
	return Vector3(p.x, p.y * cos(angle), p.y * sin(angle))


func _tire() -> SurfaceTool:
	var st: SurfaceTool = _new()
	var w: float = TIRE_WIDTH * 0.5
	var r: float = TIRE_RADIUS
	# Banda de rodadura redondeada, flancos abombados y asiento del rin.
	var profile: PackedVector2Array = [
		Vector2(-w * 0.82, RIM_RADIUS + 0.005), Vector2(-w, RIM_RADIUS + 0.03), Vector2(-w * 1.04, (RIM_RADIUS + r) * 0.5),
		Vector2(-w, r - 0.03), Vector2(-w * 0.85, r - 0.008), Vector2(-w * 0.4, r), Vector2(w * 0.4, r),
		Vector2(w * 0.85, r - 0.008), Vector2(w, r - 0.03), Vector2(w * 1.04, (RIM_RADIUS + r) * 0.5),
		Vector2(w, RIM_RADIUS + 0.03), Vector2(w * 0.82, RIM_RADIUS + 0.005)]
	_lathe(st, profile, SEGMENTS)
	return st


func _rim() -> SurfaceTool:
	var st: SurfaceTool = _new()
	var w: float = TIRE_WIDTH * 0.5
	# Barril y labio del rin (cerrado), con el tazón hundido hacia dentro.
	var barrel: PackedVector2Array = [
		Vector2(-w * 0.8, RIM_RADIUS - 0.02), Vector2(-w * 0.8, RIM_RADIUS + 0.008),
		Vector2(w * 0.78, RIM_RADIUS + 0.008), Vector2(w * 0.86, RIM_RADIUS + 0.012), Vector2(w * 0.9, RIM_RADIUS),
		Vector2(w * 0.8, RIM_RADIUS - 0.025), Vector2(w * 0.5, RIM_RADIUS - 0.03)]
	_lathe(st, barrel, SEGMENTS)
	# Disco del fondo (tapa la vista a través del rin).
	var face_x: float = w * 0.1
	var disc: PackedVector3Array = PackedVector3Array()
	for s: int in SEGMENTS:
		disc.append(_rev(Vector2(face_x - 0.02, RIM_RADIUS - 0.02), TAU * s / SEGMENTS))
	_cap(st, disc, Vector3.RIGHT)
	# Cinco rayos del cubo al labio, inclinados hacia fuera (rin con profundidad).
	for k: int in 5:
		var a: float = TAU * k / 5.0
		var radial: Vector3 = Vector3(0.0, cos(a), sin(a))
		var side: Vector3 = Vector3(0.0, -sin(a), cos(a))
		var inner: Vector3 = Vector3(face_x + 0.035, 0.0, 0.0) + radial * 0.065
		var outer: Vector3 = Vector3(w * 0.72, 0.0, 0.0) + radial * (RIM_RADIUS - 0.01)
		var half_in: float = 0.032
		var half_out: float = 0.022
		var depth: Vector3 = Vector3(-0.018, 0.0, 0.0)
		var p: Array[Vector3] = [inner - side * half_in, inner + side * half_in, outer + side * half_out, outer - side * half_out]
		_quad(st, p[0], p[1], p[2], p[3], Vector3.RIGHT)
		_quad(st, p[0] + depth, p[1] + depth, p[2] + depth, p[3] + depth, Vector3.LEFT)
		for e: int in 4:
			var q0: Vector3 = p[e]
			var q1: Vector3 = p[(e + 1) % 4]
			var mid_edge: Vector3 = (q0 + q1) * 0.5 - (p[0] + p[1] + p[2] + p[3]) * 0.25
			_quad(st, q0, q1, q1 + depth, q0 + depth, Vector3(0.0, mid_edge.y, mid_edge.z))
	# Maza con tuercas.
	var hub: PackedVector2Array = [Vector2(face_x - 0.01, 0.0), Vector2(face_x - 0.01, 0.07), Vector2(face_x + 0.03, 0.068),
		Vector2(face_x + 0.05, 0.05), Vector2(face_x + 0.055, 0.0)]
	_lathe_open(st, hub, 18)
	for k: int in 5:
		var a: float = TAU * (k + 0.5) / 5.0
		_box(st, Vector3(face_x + 0.05, 0.0, 0.0) + Vector3(0.0, cos(a), sin(a)) * 0.045, Vector3(0.02, 0.018, 0.018))
	return st


## Revolución de un perfil abierto que empieza y termina en el eje (maza, tapón).
func _lathe_open(st: SurfaceTool, profile: PackedVector2Array, segments: int) -> void:
	for s: int in segments:
		var a0: float = TAU * s / segments
		var a1: float = TAU * (s + 1) / segments
		for i: int in profile.size() - 1:
			var p: Vector2 = profile[i]
			var q: Vector2 = profile[i + 1]
			var seg: Vector2 = q - p
			var n2: Vector2 = Vector2(-seg.y, seg.x).normalized()
			if n2.x < -0.01 or (absf(n2.x) <= 0.01 and n2.y < 0.0):
				n2 = -n2
			var am: float = (a0 + a1) * 0.5
			_quad(st, _rev(p, a0), _rev(q, a0), _rev(q, a1), _rev(p, a1), Vector3(n2.x, n2.y * cos(am), n2.y * sin(am)))
