class_name FlagCloth
extends MeshInstance3D
## Bandera con simulación de tela (Verlet + restricciones de distancia), anclada al mástil.
##
## - Malla de COLUMNS × ROWS partículas; la primera columna está fija al mástil (no se despega).
## - Restricciones estructurales (vecinos) y de corte (diagonales) que mantienen el paño sin
##   estirarse; flexión suave (a dos partículas) para que los pliegues no se quiebren.
## - Fuerzas: gravedad y viento con ráfagas, cambio lento de dirección y turbulencia por
##   partícula; el viento empuja según la cara de la tela (presión aerodinámica), así salen
##   pliegues asimétricos y la bandera cae cuando amaina.
## - Paso fijo de física (1/60 s) en _physics_process; a más de sim_distance de la cámara o fuera
##   de pantalla deja de simular (queda la última forma). La malla se rehace con un único
##   ArrayMesh reutilizado (no se crean nodos por cuadro).
## El color (verde, blanco, rojo y escudo) lo pinta flag_cloth.gdshader a partir de las UV.
## El origen del nodo es la esquina superior junto al mástil; la tela se extiende hacia +X.
## La coloca tools/colocar_bandera.gd en Suelo/ArtRoot/Calle_teatro.

const SHADER: Shader = preload("res://entities/world/flag_cloth.gdshader")
const COLUMNS: int = 26
const ROWS: int = 15
const STEP: float = 1.0 / 60.0

@export var flag_length: float = 3.1
@export var flag_height: float = 1.8
## Velocidad media del viento (m/s) y dirección base en el plano XZ del mundo.
@export var wind_speed: float = 6.0
@export var wind_direction: Vector3 = Vector3(1.0, 0.0, 0.25)
@export_range(0.0, 1.0) var gustiness: float = 0.55
## Escala de la presión del viento sobre cada trozo de tela (tela ligera ≈ 140).
@export var wind_force: float = 175.0
@export var iterations: int = 4
@export var sim_distance: float = 160.0

var _positions: PackedVector3Array = PackedVector3Array()
var _previous: PackedVector3Array = PackedVector3Array()
var _anchors: PackedVector3Array = PackedVector3Array()
var _constraints: PackedInt32Array = PackedInt32Array()
var _rest: PackedFloat32Array = PackedFloat32Array()
var _stiffness: PackedFloat32Array = PackedFloat32Array()
var _uvs: PackedVector2Array = PackedVector2Array()
var _indices: PackedInt32Array = PackedInt32Array()
var _normals: PackedVector3Array = PackedVector3Array()
var _array_mesh: ArrayMesh = ArrayMesh.new()
var _arrays: Array = []
var _time: float = 0.0
var _rng: RandomNumberGenerator = RandomNumberGenerator.new()
var _notifier: VisibleOnScreenNotifier3D


func _ready() -> void:
	_rng.seed = 1810
	_build_cloth()
	var material: ShaderMaterial = ShaderMaterial.new()
	material.shader = SHADER
	material_override = material
	mesh = _array_mesh
	# La tela se mueve fuera de su caja inicial: margen para el recorte por frustum.
	extra_cull_margin = 2.0
	visibility_range_end = 260.0
	_notifier = VisibleOnScreenNotifier3D.new()
	_notifier.aabb = AABB(Vector3(-0.5, -flag_height * 2.0, -flag_length), Vector3(flag_length * 2.0, flag_height * 2.5, flag_length * 2.0))
	add_child(_notifier)
	# Se asienta un par de segundos antes del primer cuadro: no aparece rígida y plana.
	for k: int in 120:
		_simulate(STEP)
	_update_mesh()
	ArtUtils.set_dynamic_gi(self)


func _physics_process(delta: float) -> void:
	var camera: Camera3D = get_viewport().get_camera_3d()
	if camera == null or not _notifier.is_on_screen():
		return
	if camera.global_position.distance_squared_to(global_position) > sim_distance * sim_distance:
		return
	_simulate(minf(delta, STEP * 2.0))
	_update_mesh()


func _index(column: int, row: int) -> int:
	return row * COLUMNS + column


func _build_cloth() -> void:
	var dx: float = flag_length / (COLUMNS - 1)
	var dy: float = flag_height / (ROWS - 1)
	for row: int in ROWS:
		for column: int in COLUMNS:
			# Espacio local del nodo; la simulación se hace en este espacio (el mástil no se mueve).
			var p: Vector3 = Vector3(column * dx, -row * dy, 0.0)
			_positions.append(p)
			_previous.append(p)
			_uvs.append(Vector2(float(column) / (COLUMNS - 1), float(row) / (ROWS - 1)))
			if column == 0:
				_anchors.append(p)
	for row: int in ROWS:
		for column: int in COLUMNS:
			if column + 1 < COLUMNS:
				_add_constraint(_index(column, row), _index(column + 1, row), 1.0)
			if row + 1 < ROWS:
				_add_constraint(_index(column, row), _index(column, row + 1), 1.0)
			if column + 1 < COLUMNS and row + 1 < ROWS:
				_add_constraint(_index(column, row), _index(column + 1, row + 1), 0.6)
				_add_constraint(_index(column + 1, row), _index(column, row + 1), 0.6)
			if column + 2 < COLUMNS:
				_add_constraint(_index(column, row), _index(column + 2, row), 0.15)
			if row + 2 < ROWS:
				_add_constraint(_index(column, row), _index(column, row + 2), 0.15)
	for row: int in ROWS - 1:
		for column: int in COLUMNS - 1:
			var a: int = _index(column, row)
			var b: int = _index(column + 1, row)
			var c: int = _index(column, row + 1)
			var d: int = _index(column + 1, row + 1)
			_indices.append_array([a, b, c, b, d, c])
	_normals.resize(_positions.size())
	_arrays.resize(Mesh.ARRAY_MAX)
	_arrays[Mesh.ARRAY_TEX_UV] = _uvs
	_arrays[Mesh.ARRAY_INDEX] = _indices


func _add_constraint(a: int, b: int, stiffness: float) -> void:
	_constraints.append(a)
	_constraints.append(b)
	_rest.append(_positions[a].distance_to(_positions[b]))
	_stiffness.append(stiffness)


func _simulate(delta: float) -> void:
	_time += delta
	var local_wind: Vector3 = _wind_at(_time)
	var gravity: Vector3 = global_basis.inverse() * Vector3(0.0, -9.8, 0.0)
	var damping: float = 0.985
	var area: float = (flag_length / (COLUMNS - 1)) * (flag_height / (ROWS - 1))
	_compute_normals()
	for i: int in _positions.size():
		if i % COLUMNS == 0:
			continue
		var p: Vector3 = _positions[i]
		var before: Vector3 = _previous[i]
		var velocity: Vector3 = (p - before) / delta
		# Presión del viento sobre la cara (componente normal del viento relativo) + turbulencia.
		var uv: Vector2 = _uvs[i]
		var turbulence: Vector3 = Vector3(
			sin(_time * 3.1 + uv.x * 7.0 + uv.y * 3.0),
			sin(_time * 2.3 + uv.x * 5.0 - uv.y * 6.0) * 0.6,
			cos(_time * 2.7 + uv.x * 9.0 + uv.y * 2.0)) * gustiness * 1.8
		var relative: Vector3 = local_wind + turbulence - velocity
		var n: Vector3 = _normals[i]
		var pressure: Vector3 = n * relative.dot(n) * 1.1 + relative * 0.08
		var acceleration: Vector3 = gravity + pressure * area * wind_force
		_previous[i] = p
		_positions[i] = p + (p - before) * damping + acceleration * delta * delta
	for iteration: int in iterations:
		for k: int in _rest.size():
			var a: int = _constraints[k * 2]
			var b: int = _constraints[k * 2 + 1]
			var pa: Vector3 = _positions[a]
			var pb: Vector3 = _positions[b]
			var offset: Vector3 = pb - pa
			var length: float = offset.length()
			if length < 1e-6:
				continue
			var correction: Vector3 = offset * ((length - _rest[k]) / length) * 0.5 * _stiffness[k]
			var a_fixed: bool = a % COLUMNS == 0
			var b_fixed: bool = b % COLUMNS == 0
			if a_fixed and b_fixed:
				continue
			if a_fixed:
				_positions[b] = pb - correction * 2.0
			elif b_fixed:
				_positions[a] = pa + correction * 2.0
			else:
				_positions[a] = pa + correction
				_positions[b] = pb - correction
	# Anclaje al mástil: la primera columna vuelve siempre a su sitio.
	for row: int in ROWS:
		var i: int = _index(0, row)
		_positions[i] = _anchors[row]
		_previous[i] = _anchors[row]


## Viento en el espacio local: ráfagas (dos senos lentos y uno rápido), dirección que vira
## despacio y calmas breves en las que la bandera cae.
func _wind_at(t: float) -> Vector3:
	var gust: float = 0.55 + 0.3 * sin(t * 0.37) + 0.2 * sin(t * 1.13 + 1.7) + 0.12 * sin(t * 3.3)
	gust = clampf(gust, 0.05, 1.3)
	var veer: float = sin(t * 0.11) * 0.5 + sin(t * 0.29 + 2.0) * 0.2
	var direction: Vector3 = Basis(Vector3.UP, veer) * wind_direction.normalized()
	return global_basis.inverse() * (direction * wind_speed * gust)


func _compute_normals() -> void:
	for i: int in _normals.size():
		_normals[i] = Vector3.ZERO
	for t: int in range(0, _indices.size(), 3):
		var a: int = _indices[t]
		var b: int = _indices[t + 1]
		var c: int = _indices[t + 2]
		var n: Vector3 = -(_positions[b] - _positions[a]).cross(_positions[c] - _positions[a])
		_normals[a] += n
		_normals[b] += n
		_normals[c] += n
	for i: int in _normals.size():
		_normals[i] = _normals[i].normalized() if _normals[i].length_squared() > 1e-12 else Vector3.BACK


func _update_mesh() -> void:
	_compute_normals()
	_arrays[Mesh.ARRAY_VERTEX] = _positions
	_arrays[Mesh.ARRAY_NORMAL] = _normals
	_array_mesh.clear_surfaces()
	_array_mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, _arrays)
