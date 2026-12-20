class_name FountainJets
extends MultiMeshInstance3D
## Agua en movimiento de una fuente: chorros, cortinas que rebosan de los platos, salpicaduras y
## espuma. Todo sale en una sola llamada de dibujo (chorro_agua.gdshader dibuja la parábola de
## cada chorro) y no gasta CPU: aquí solo se reparten las boquillas al crear el nodo.
##
## Lo pone tools/post_import_follaje.gd en los .glb de las fuentes; no se coloca a mano. Las
## medidas de cada diseño son las de tools/build_plaza_santuario_kit.py y build_calle_plaza_1.py.

enum Design { KIOSCO, GARZA, BICENTENARIO, MELCHOR_OCAMPO }

const MATERIAL: ShaderMaterial = preload("res://assets/materials/world/chorro_agua.tres")
const SEGMENTS: int = 22
const GRAVITY: float = 9.8
const VISIBLE_DISTANCE: float = 80.0
## Salpicaduras por cada punto donde cae un chorro.
const SPLASHES: int = 4
const KIND_JET: float = 0.0
const KIND_FOAM: float = 1.0

@export var design: Design = Design.GARZA

static var _strip: ArrayMesh

var _starts: PackedVector3Array = PackedVector3Array()
var _motions: PackedColorArray = PackedColorArray()
var _looks: PackedColorArray = PackedColorArray()
var _rng: RandomNumberGenerator = RandomNumberGenerator.new()


func _ready() -> void:
	_rng.seed = 11 + design
	match design:
		Design.KIOSCO:
			_build_kiosco()
		Design.GARZA:
			_build_garza()
		Design.BICENTENARIO:
			_build_bicentenario()
		Design.MELCHOR_OCAMPO:
			_build_melchor_ocampo()
	_commit()
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	gi_mode = GeometryInstance3D.GI_MODE_DISABLED
	# El shader ya los desvanece antes: aquí solo se dejan de dibujar.
	visibility_range_end = VISIBLE_DISTANCE


# --- Diseños -------------------------------------------------------------------------

## Repisa de cantera que rebosa alrededor del cuerpo y surtidores en el tazón, salvo en la escalera.
func _build_kiosco() -> void:
	const WATER: float = 0.58
	for index: int in 44:
		var angle: float = lerpf(0.42, TAU - 0.42, (index + 0.5) / 44.0)
		_overflow(angle, 4.22, 1.29, WATER, 0.055, 0.3)
	for index: int in range(1, 8):
		var angle: float = TAU / 8.0 * index
		_jet(_polar(5.55, angle, WATER), _outward(angle) * -0.55 + Vector3.UP * 4.6, WATER, 0.02, 0.12)


## Dos platos acanalados que rebosan por sus gajos y ocho arcos desde el brocal.
func _build_garza() -> void:
	const WATER: float = 0.7
	for index: int in 12:
		var angle: float = TAU / 12.0 * index
		_overflow(angle, 0.76, 3.24, 2.17, 0.03, 0.18)
		_overflow(angle, 1.47, 2.24, WATER, 0.045, 0.28)
		_overflow(angle + 0.13, 1.47, 2.24, WATER, 0.02, 0.5)
	for index: int in 8:
		var angle: float = TAU / 8.0 * (index + 0.5)
		_jet(_polar(2.55, angle, WATER), _outward(angle) * -0.85 + Vector3.UP * 4.1, WATER, 0.016, 0.1)


## Espejo con ocho surtidores que se cierran hacia el centro y un penacho en medio.
func _build_bicentenario() -> void:
	const WATER: float = 0.4
	for index: int in 8:
		var angle: float = TAU / 8.0 * index
		_jet(_polar(2.4, angle, 0.6), _outward(angle) * -1.1 + Vector3.UP * 5.2, WATER, 0.018, 0.1)
	_jet(Vector3(0.0, 0.7, 0.0), Vector3(0.22, 7.2, 0.1), 0.7, 0.03, 0.2)
	for index: int in 7:
		var angle: float = TAU / 7.0 * index
		_jet(_polar(0.12, angle, 0.7), _outward(angle) * 0.75 + Vector3.UP * _rng.randf_range(5.6, 6.4), WATER, 0.02, 0.28)


## Fuente de la calle Melchor Ocampo: dos platos que rebosan.
func _build_melchor_ocampo() -> void:
	const WATER: float = 0.5
	for index: int in 10:
		var angle: float = TAU / 10.0 * index
		_overflow(angle, 0.63, 2.39, 1.62, 0.026, 0.18)
		_overflow(angle + 0.12, 1.16, 1.67, WATER, 0.036, 0.28)
		_overflow(angle + 0.4, 1.16, 1.67, WATER, 0.016, 0.5)
	for index: int in 6:
		var angle: float = TAU / 6.0 * index
		_jet(_polar(0.12, angle, 3.2), _outward(angle) * 0.55 + Vector3.UP * _rng.randf_range(1.5, 1.9), 2.34, 0.011, 0.15)


# --- Piezas --------------------------------------------------------------------------

## Chorro de una boquilla hasta que cae en el agua a `water_y`, con su espuma y salpicadura.
func _jet(start: Vector3, velocity: Vector3, water_y: float, width: float, breakup: float) -> void:
	var flight: float = _fall_time(velocity.y, start.y - water_y)
	_add(start, velocity, flight, width, breakup, KIND_JET)
	# Gotas que se sueltan alrededor del chorro.
	_add(start, velocity, flight, width * 2.2, breakup + 0.45, KIND_JET)
	var landing: Vector3 = start + Vector3(velocity.x, 0.0, velocity.z) * flight
	landing.y = water_y
	_splash(landing, clampf(absf(velocity.y - GRAVITY * flight) / 6.0, 0.4, 1.0))


## Hilo que rebosa del borde de un plato a `radius` del eje.
func _overflow(angle: float, radius: float, lip_y: float, water_y: float, width: float, breakup: float) -> void:
	var velocity: Vector3 = _outward(angle) * _rng.randf_range(0.32, 0.5)
	var start: Vector3 = _polar(radius, angle, lip_y)
	var flight: float = _fall_time(0.0, lip_y - water_y)
	_add(start, velocity, flight, width, breakup, KIND_JET)
	var landing: Vector3 = start + velocity * flight
	landing.y = water_y
	_splash(landing, 0.35 + width * 5.0)


func _splash(landing: Vector3, strength: float) -> void:
	var surface: Vector3 = landing + Vector3.UP * 0.012
	_add(surface, Vector3.ZERO, 1.0, 0.16 + 0.34 * strength, 0.0, KIND_FOAM)
	for index: int in SPLASHES:
		var angle: float = _rng.randf() * TAU
		var velocity: Vector3 = _outward(angle) * _rng.randf_range(0.25, 0.8) * strength
		velocity.y = _rng.randf_range(1.0, 2.0) * strength
		_add(surface, velocity, _fall_time(velocity.y, 0.0), 0.022 * strength, 0.62, KIND_JET)


func _add(start: Vector3, velocity: Vector3, flight: float, width: float, breakup: float, kind: float) -> void:
	_starts.append(start)
	_motions.append(Color(velocity.x, velocity.y, velocity.z, flight))
	_looks.append(Color(width, breakup, _rng.randf(), kind))


func _fall_time(upward_speed: float, height: float) -> float:
	return (upward_speed + sqrt(maxf(upward_speed * upward_speed + 2.0 * GRAVITY * height, 0.0))) / GRAVITY


## Ángulo 0 = frente (-Z), como en el kit de Blender.
func _outward(angle: float) -> Vector3:
	return Vector3(sin(angle), 0.0, -cos(angle))


func _polar(radius: float, angle: float, height: float) -> Vector3:
	return _outward(angle) * radius + Vector3.UP * height


# --- Malla ---------------------------------------------------------------------------

func _commit() -> void:
	var batch: MultiMesh = MultiMesh.new()
	batch.transform_format = MultiMesh.TRANSFORM_3D
	batch.use_colors = true
	batch.use_custom_data = true
	batch.mesh = _get_strip()
	batch.instance_count = _starts.size()
	var bounds: AABB = AABB(_starts[0], Vector3.ZERO)
	for index: int in _starts.size():
		batch.set_instance_transform(index, Transform3D(Basis.IDENTITY, _starts[index]))
		batch.set_instance_custom_data(index, _motions[index])
		batch.set_instance_color(index, _looks[index])
		var motion: Color = _motions[index]
		var top: float = _starts[index].y + maxf(motion.g, 0.0) ** 2.0 / (2.0 * GRAVITY)
		bounds = bounds.expand(Vector3(_starts[index].x, top, _starts[index].z))
		bounds = bounds.expand(_starts[index] + Vector3(motion.r, 0.0, motion.b) * motion.a)
	batch.custom_aabb = bounds.grow(0.6)
	multimesh = batch
	material_override = MATERIAL


## Cinta de SEGMENTS tramos: UV.x = lado, UV.y = avance. La posición la pone el shader.
static func _get_strip() -> ArrayMesh:
	if _strip == null:
		var tool: SurfaceTool = SurfaceTool.new()
		tool.begin(Mesh.PRIMITIVE_TRIANGLES)
		for step: int in SEGMENTS + 1:
			for side: int in 2:
				tool.set_uv(Vector2(side, float(step) / SEGMENTS))
				tool.set_normal(Vector3.BACK)
				tool.add_vertex(Vector3(side - 0.5, float(step) / SEGMENTS, 0.0))
		for step: int in SEGMENTS:
			for corner: int in [0, 1, 2, 2, 1, 3]:
				tool.add_index(step * 2 + corner)
		_strip = tool.commit()
	return _strip
