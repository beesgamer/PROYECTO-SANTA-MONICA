class_name ParticleLibrary
extends RefCounted
## Mallas, curvas y ajustes comunes de las partículas. Los materiales están en
## res://assets/materials/particles/ (volumen.gdshader: secuencias simuladas que reciben la
## luz del sol y del cielo; incandescente.gdshader: chispas y trazadoras).
##
## Las tarjetas miden 1 m: scale_amount es el tamaño en metros.

const EXPLOSION: ShaderMaterial = preload("res://assets/materials/particles/explosion.tres")
const PUFF: ShaderMaterial = preload("res://assets/materials/particles/bocanada.tres")
const DUST: ShaderMaterial = preload("res://assets/materials/particles/polvo.tres")
const SMOKE: ShaderMaterial = preload("res://assets/materials/particles/humo.tres")
const FLAME: ShaderMaterial = preload("res://assets/materials/particles/llama.tres")
const GLOWING: ShaderMaterial = preload("res://assets/materials/particles/incandescente.tres")
const MUZZLE_FLASH: ShaderMaterial = preload("res://assets/materials/particles/fogonazo.tres")
const BULLET_HOLE: Texture2D = preload("res://assets/textures/particles/agujero_bala.png")
const SCORCH: Texture2D = preload("res://assets/textures/particles/quemadura.png")

## Las secuencias traen la luz pintada desde arriba: se giran poco para que no se note.
const CARD_TILT: float = 28.0

static var _cards: Dictionary[ShaderMaterial, QuadMesh] = {}
static var _spark: BoxMesh
static var _chip: BoxMesh
static var _growth: Curve
static var _fade: Gradient
static var _cooling: Gradient


## Tarjeta de 1 m con uno de los materiales de arriba, compartida.
static func get_card(material: ShaderMaterial) -> QuadMesh:
	if not _cards.has(material):
		var mesh: QuadMesh = QuadMesh.new()
		mesh.size = Vector2.ONE
		mesh.material = material
		_cards[material] = mesh
	return _cards[material]


## Chispa: raya fina que se alinea con su velocidad.
static func get_spark() -> BoxMesh:
	if _spark == null:
		_spark = BoxMesh.new()
		_spark.size = Vector3(0.007, 0.11, 0.007)
		_spark.material = GLOWING
	return _spark


## Esquirla de muro o de lámina (el color lo pone la partícula).
static func get_chip() -> BoxMesh:
	if _chip == null:
		var material: StandardMaterial3D = StandardMaterial3D.new()
		material.vertex_color_use_as_albedo = true
		material.roughness = 0.9
		_chip = BoxMesh.new()
		_chip.size = Vector3(1.0, 0.45, 0.7)
		_chip.material = material
	return _chip


## Crecimiento del humo: nace pequeño, se abre deprisa y sigue creciendo despacio.
static func get_growth() -> Curve:
	if _growth == null:
		_growth = Curve.new()
		_growth.add_point(Vector2(0.0, 0.22))
		_growth.add_point(Vector2(0.25, 0.6))
		_growth.add_point(Vector2(1.0, 1.0))
	return _growth


## Entra y sale sin saltos.
static func get_fade() -> Gradient:
	if _fade == null:
		_fade = Gradient.new()
		_fade.offsets = PackedFloat32Array([0.0, 0.12, 0.45, 1.0])
		_fade.colors = PackedColorArray([
			Color(1.0, 1.0, 1.0, 0.0), Color.WHITE, Color(1.0, 1.0, 1.0, 0.75), Color(1.0, 1.0, 1.0, 0.0),
		])
	return _fade


## Metal que se enfría: amarillo claro, naranja, rojo y nada.
static func get_cooling() -> Gradient:
	if _cooling == null:
		_cooling = Gradient.new()
		_cooling.offsets = PackedFloat32Array([0.0, 0.35, 0.75, 1.0])
		_cooling.colors = PackedColorArray([
			Color(1.0, 0.86, 0.55), Color(1.0, 0.52, 0.14), Color(0.7, 0.13, 0.02), Color(0.2, 0.02, 0.0, 0.0),
		])
	return _cooling


## Emisor apagado con los ajustes comunes. `one_shot` = ráfaga que se dispara con restart().
static func create(node_name: String, mesh: Mesh, amount: int, lifetime: float, one_shot: bool) -> CPUParticles3D:
	var particles: CPUParticles3D = CPUParticles3D.new()
	particles.name = node_name
	particles.emitting = false
	particles.one_shot = one_shot
	particles.explosiveness = 1.0 if one_shot else 0.0
	particles.amount = amount
	particles.lifetime = lifetime
	particles.lifetime_randomness = 0.3
	particles.local_coords = false
	particles.mesh = mesh
	particles.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	particles.draw_order = CPUParticles3D.DRAW_ORDER_VIEW_DEPTH
	return particles


## Humo o polvo de tarjetas: giro leve, crecimiento, cuadro inicial al azar y fundido.
static func create_smoke(node_name: String, material: ShaderMaterial, amount: int, lifetime: float, one_shot: bool) -> CPUParticles3D:
	var particles: CPUParticles3D = create(node_name, get_card(material), amount, lifetime, one_shot)
	particles.angle_min = -CARD_TILT
	particles.angle_max = CARD_TILT
	particles.anim_offset_max = 1.0
	particles.scale_amount_curve = get_growth()
	particles.color_ramp = get_fade()
	return particles


## Chispas que vuelan, caen y se enfrían.
static func create_sparks(node_name: String, amount: int, lifetime: float, speed: float) -> CPUParticles3D:
	var particles: CPUParticles3D = create(node_name, get_spark(), amount, lifetime, true)
	particles.lifetime_randomness = 0.6
	particles.particle_flag_align_y = true
	particles.spread = 55.0
	particles.gravity = Vector3(0.0, -9.8, 0.0)
	particles.initial_velocity_min = speed * 0.25
	particles.initial_velocity_max = speed
	particles.damping_min = 0.5
	particles.damping_max = 2.0
	particles.scale_amount_min = 0.5
	particles.scale_amount_max = 1.3
	particles.color_ramp = get_cooling()
	return particles


## Esquirlas sólidas de `size` metros.
static func create_chips(node_name: String, amount: int, size: float, speed: float) -> CPUParticles3D:
	var particles: CPUParticles3D = create(node_name, get_chip(), amount, 0.8, true)
	particles.particle_flag_rotate_y = true
	particles.angle_min = -180.0
	particles.angle_max = 180.0
	particles.angular_velocity_min = -500.0
	particles.angular_velocity_max = 500.0
	particles.spread = 50.0
	particles.gravity = Vector3(0.0, -9.8, 0.0)
	particles.initial_velocity_min = speed * 0.3
	particles.initial_velocity_max = speed
	particles.scale_amount_min = size * 0.35
	particles.scale_amount_max = size
	return particles


## Calcomanía que se proyecta hacia -Y local (quemadura, agujero de bala).
static func create_decal(node_name: String, texture: Texture2D, size: Vector3, visible_distance: float) -> Decal:
	var decal: Decal = Decal.new()
	decal.name = node_name
	decal.texture_albedo = texture
	decal.size = size
	decal.upper_fade = 0.01
	decal.lower_fade = 0.01
	decal.normal_fade = 0.4
	decal.distance_fade_enabled = true
	decal.distance_fade_begin = visible_distance * 0.75
	decal.distance_fade_length = visible_distance * 0.25
	decal.visible = false
	return decal
