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
static var _headlight_on: StandardMaterial3D
static var _tail_light: StandardMaterial3D
static var _charred: StandardMaterial3D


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
