extends RefCounted
## Acumulador de triángulos para tools/build_santa_monica.gd. Cada cara recibe una
## dirección visible (`facing`), así el orden de los vértices no importa.

var _vertices: PackedVector3Array = PackedVector3Array()
var _normals: PackedVector3Array = PackedVector3Array()
var _colors: PackedColorArray = PackedColorArray()


func is_empty() -> bool:
	return _vertices.is_empty()


func tri(a: Vector3, b: Vector3, c: Vector3, facing: Vector3, color: Color = Color.WHITE) -> void:
	var normal: Vector3 = (b - a).cross(c - a)
	if normal.length_squared() < 1e-10:
		return
	normal = normal.normalized()
	# Godot: la cara visible tiene los vértices en sentido horario.
	var is_flipped: bool = normal.dot(facing) > 0.0
	_vertices.append_array([a, c, b] if is_flipped else [a, b, c])
	if not is_flipped:
		normal = -normal
	for index: int in 3:
		_normals.append(normal)
		_colors.append(color)


func quad(a: Vector3, b: Vector3, c: Vector3, d: Vector3, facing: Vector3, color: Color = Color.WHITE) -> void:
	tri(a, b, c, facing, color)
	tri(a, c, d, facing, color)


## Caja sin cara inferior (salvo with_bottom). roof_color pinta la cara superior.
func box(low: Vector3, high: Vector3, color: Color, roof_color: Color = Color.TRANSPARENT, with_bottom: bool = false) -> void:
	var top: Color = color if roof_color.a == 0.0 else roof_color
	var a: Vector3 = Vector3(low.x, low.y, low.z)
	var b: Vector3 = Vector3(high.x, low.y, low.z)
	var c: Vector3 = Vector3(high.x, low.y, high.z)
	var d: Vector3 = Vector3(low.x, low.y, high.z)
	var up: Vector3 = Vector3(0.0, high.y - low.y, 0.0)
	quad(a, b, b + up, a + up, Vector3.FORWARD, color)
	quad(c, d, d + up, c + up, Vector3.BACK, color)
	quad(d, a, a + up, d + up, Vector3.LEFT, color)
	quad(b, c, c + up, b + up, Vector3.RIGHT, color)
	quad(a + up, b + up, c + up, d + up, Vector3.UP, top)
	if with_bottom:
		quad(a, b, c, d, Vector3.DOWN, color)


## Prisma vertical de `sides` lados; top_radius = 0 da un cono.
func prism(base: Vector3, radius: float, top_radius: float, height: float, sides: int, color: Color) -> void:
	var top: Vector3 = base + Vector3.UP * height
	for index: int in sides:
		var from: Vector3 = Vector3.RIGHT.rotated(Vector3.UP, TAU * index / sides)
		var to: Vector3 = Vector3.RIGHT.rotated(Vector3.UP, TAU * (index + 1) / sides)
		var out: Vector3 = from + to
		quad(base + from * radius, base + to * radius, top + to * top_radius, top + from * top_radius, out + Vector3.UP * 0.01, color)
		tri(top, top + from * top_radius, top + to * top_radius, Vector3.UP, color)


func commit(origin: Vector3, material: Material) -> ArrayMesh:
	var tool: SurfaceTool = SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	for index: int in _vertices.size():
		tool.set_normal(_normals[index])
		tool.set_color(_colors[index])
		tool.add_vertex(_vertices[index] - origin)
	tool.index()
	tool.set_material(material)
	return tool.commit()


func commit_shape(origin: Vector3) -> ConcavePolygonShape3D:
	var faces: PackedVector3Array = PackedVector3Array()
	for vertex: Vector3 in _vertices:
		faces.append(vertex - origin)
	var shape: ConcavePolygonShape3D = ConcavePolygonShape3D.new()
	shape.set_faces(faces)
	return shape
