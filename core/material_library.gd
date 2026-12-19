class_name MaterialLibrary
extends RefCounted
## Caché de materiales creados por código (Sprint 7, arranque en iOS/Metal).
##
## Cada material distinto es un recurso más que subir a la GPU; los que solo
## cambian de color se comparten aquí en vez de crear uno por instancia:
## 9 coches de tráfico + 9 sedanes robables usan 4 pinturas, no 18.
## Los materiales de la escena compartidos entre escenas están en
## res://assets/materials/ (.tres).

const PAINT: ShaderMaterial = preload("res://assets/materials/pintura_auto.tres")

## Por modelo (null = sedán) y color.
static var _paints: Dictionary[Array, ShaderMaterial] = {}
static var _flashes: Dictionary[Color, StandardMaterial3D] = {}
static var _brake_light: StandardMaterial3D
static var _dust_mesh: QuadMesh
static var _headlight_on: StandardMaterial3D
static var _tail_light: StandardMaterial3D
static var _spark_mesh: BoxMesh
static var _charred: StandardMaterial3D
static var _fade_ramp: Gradient
static var _growth: Curve


## Pintura de carrocería (pintura_auto.gdshader: juntas, barniz y polvo) compartida por
## modelo y color.
static func get_paint(color: Color, model: VehicleModel = null) -> ShaderMaterial:
	var key: Array = [model, color]
	if not _paints.has(key):
		var material: ShaderMaterial = PAINT.duplicate() as ShaderMaterial
		material.set_shader_parameter(&"paint", color)
		if model != null:
			for parameter: StringName in model.paint_parameters:
				material.set_shader_parameter(parameter, model.paint_parameters[parameter])
		_paints[key] = material
	return _paints[key]


## Luz de freno encendida, compartida por todos los coches.
static func get_brake_light() -> StandardMaterial3D:
	if _brake_light == null:
		_brake_light = StandardMaterial3D.new()
		_brake_light.albedo_color = Color(1.0, 0.08, 0.05)
		_brake_light.emission_enabled = true
		_brake_light.emission = Color(1.0, 0.06, 0.03)
		_brake_light.emission_energy_multiplier = 3.0
	return _brake_light


## Color plano sin sombreado (destello de impacto) compartido por color.
static func get_flash(color: Color) -> StandardMaterial3D:
	if not _flashes.has(color):
		var material: StandardMaterial3D = StandardMaterial3D.new()
		material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		material.albedo_color = color
		if color.a < 1.0:
			material.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		_flashes[color] = material
	return _flashes[color]


## Bocanada irregular: degradado radial roto con ruido (un círculo limpio se veía como una bola blanca).
static func _make_puff_texture() -> ImageTexture:
	const SIZE: int = 64
	var noise: FastNoiseLite = FastNoiseLite.new()
	noise.seed = 7
	noise.frequency = 0.05
	noise.fractal_octaves = 4
	var image: Image = Image.create(SIZE, SIZE, true, Image.FORMAT_RGBA8)
	for y: int in SIZE:
		for x: int in SIZE:
			var radius: float = Vector2(x + 0.5 - SIZE * 0.5, y + 0.5 - SIZE * 0.5).length() / (SIZE * 0.5)
			var body: float = 1.0 - smoothstep(0.15, 0.95, radius)
			var alpha: float = clampf(body * (0.75 + 1.3 * noise.get_noise_2d(x, y)), 0.0, 1.0) * (1.0 - smoothstep(0.8, 1.0, radius))
			image.set_pixel(x, y, Color(1.0, 1.0, 1.0, alpha * 0.6))
	image.generate_mipmaps()
	return ImageTexture.create_from_image(image)


## Malla de una nube de polvo o humo (quad con bocanada irregular) compartida por los coches.
static func get_dust_mesh() -> QuadMesh:
	if _dust_mesh == null:
		var material: StandardMaterial3D = StandardMaterial3D.new()
		material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		material.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		material.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
		material.billboard_keep_scale = true
		material.vertex_color_use_as_albedo = true
		material.albedo_texture = _make_puff_texture()
		# Suave contra el suelo y la carrocería, y sin tapar la cámara cuando el coche avanza.
		material.proximity_fade_enabled = true
		material.proximity_fade_distance = 0.5
		material.distance_fade_mode = BaseMaterial3D.DISTANCE_FADE_PIXEL_ALPHA
		material.distance_fade_min_distance = 2.0
		material.distance_fade_max_distance = 6.0
		_dust_mesh = QuadMesh.new()
		_dust_mesh.size = Vector2(0.8, 0.8)
		_dust_mesh.material = material
	return _dust_mesh


## Lente de faro encendida, compartida por todos los vehículos.
static func get_headlight_on() -> StandardMaterial3D:
	if _headlight_on == null:
		_headlight_on = StandardMaterial3D.new()
		_headlight_on.albedo_color = Color(1.0, 0.96, 0.85)
		_headlight_on.emission_enabled = true
		_headlight_on.emission = Color(1.0, 0.94, 0.8)
		_headlight_on.emission_energy_multiplier = 7.0
	return _headlight_on


## Luz trasera de posición: se ve roja de noche sin confundirse con el freno.
static func get_tail_light() -> StandardMaterial3D:
	if _tail_light == null:
		_tail_light = StandardMaterial3D.new()
		_tail_light.albedo_color = Color(0.35, 0.02, 0.015)
		_tail_light.emission_enabled = true
		_tail_light.emission = Color(1.0, 0.015, 0.01)
		_tail_light.emission_energy_multiplier = 0.42
	return _tail_light


## Chapa quemada de un vehículo destruido.
static func get_charred() -> StandardMaterial3D:
	if _charred == null:
		_charred = StandardMaterial3D.new()
		_charred.albedo_color = Color(0.035, 0.033, 0.032)
		_charred.roughness = 1.0
	return _charred


## Degradado de opaco a transparente para partículas (humo, fuego).
static func get_fade_ramp() -> Gradient:
	if _fade_ramp == null:
		_fade_ramp = Gradient.new()
		_fade_ramp.set_color(0, Color(1.0, 1.0, 1.0, 1.0))
		_fade_ramp.set_color(1, Color(1.0, 1.0, 1.0, 0.0))
	return _fade_ramp


## Crecimiento de las bocanadas de humo y polvo: nacen pequeñas y se abren.
static func get_growth_curve() -> Curve:
	if _growth == null:
		_growth = Curve.new()
		_growth.add_point(Vector2(0.0, 0.35))
		_growth.add_point(Vector2(1.0, 1.0))
	return _growth


## Chispa de choque (cubo diminuto sin sombreado) compartida por los coches.
static func get_spark_mesh() -> BoxMesh:
	if _spark_mesh == null:
		_spark_mesh = BoxMesh.new()
		_spark_mesh.size = Vector3(0.05, 0.05, 0.05)
		_spark_mesh.material = get_flash(Color(1.0, 0.75, 0.3))
	return _spark_mesh
