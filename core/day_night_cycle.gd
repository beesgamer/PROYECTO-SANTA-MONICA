class_name DayNightCycle
extends Node
## Ciclo día/noche ligero: un día completo dura 48 minutos reales (game_minutes_per_second = 0.5).
##
## Mueve una única DirectionalLight3D: de día es el sol y de noche, la luna (más
## tenue y azul). El cambio ocurre en el horizonte, con la energía en 0, así que no
## hay salto ni una segunda luz con sombras.
## La luz se actualiza cada light_update_interval segundos y el cielo una vez por
## minuto de juego (cada cambio obliga a recalcular su radiancia), no cada frame.
##
## Faros: entre HEADLIGHTS_ON_HOUR y HEADLIGHTS_OFF_HOUR enciende los de los coches en
## marcha (grupo VehicleHeadlight.GROUP), como mucho max_headlights a la vez.
##
## Interiores: al recibir EventBus.interior_entered baja la luz exterior (esta luz y la
## ambiental o SDFGI) hasta interior_light_scale en interior_fade_time segundos; con
## interior_exited la restaura al instante.
##
## Emite EventBus.time_of_day_changed(hour, minute) una vez por minuto de juego.
##
## Aspecto: el sol nunca pasa de max_elevation_degrees (48°, el del invierno en La Piedad), así las
## sombras tienen forma a cualquier hora. La bruma de distancia (fog_*) toma su color del cielo y
## aquí solo cambia su dispersión hacia el sol y el punto donde empieza; la saturación, también.
##
## Depuración (solo en compilaciones de prueba; teclas en InputManager): debug_time_shift_requested
## adelanta o atrasa el reloj y debug_time_freeze_requested lo para o lo reanuda.
##
## Nodo del nivel (no es un Autoload). Referencias por @export:
##   sun               → DirectionalLight3D
##   world_environment → WorldEnvironment cuyo cielo usa cielo.gdshader (o ProceduralSkyMaterial)

const HOURS_PER_DAY: float = 24.0
const SUNRISE_HOUR: float = 6.5
const SUNSET_HOUR: float = 18.5
const HEADLIGHTS_ON_HOUR: float = 18.5
const HEADLIGHTS_OFF_HOUR: float = 6.5
## Materiales con vidrios (vidrio_interior.gdshaderinc): reciben la luz del día y cuántos cuartos van prendidos.
const GLASS_MATERIALS: Array[ShaderMaterial] = [
	preload("res://assets/materials/streets/calles_muros.tres"),
	preload("res://assets/materials/world/fachada_generica.tres"),
]
## Vidrio y foco de farolas y faroles: solo brillan, la luz de la calle son nodos colocados a mano.
const LAMP_GLASS: ShaderMaterial = preload("res://assets/materials/world/vidrio_farol.tres")
const LAMP_BULB: StandardMaterial3D = preload("res://assets/materials/world/foco_farol.tres")
const LAMP_BULB_ENERGY: float = 5.0
## Materiales animados (uniform `tiempo`): se mueven solo con el juego en marcha. Con TIME, el editor
## abierto redibujaba la ciudad sin parar y se quedaba con la mayor parte de la GPU.
const ANIMATED_MATERIALS: Array[ShaderMaterial] = [
	preload("res://assets/materials/world/agua_lerma.tres"),
	preload("res://assets/materials/world/agua_fuente.tres"),
	preload("res://assets/materials/world/chorro_agua.tres"),
	preload("res://assets/materials/vegetation/copa_hojas.tres"),
	preload("res://assets/materials/vegetation/copa_masa_calles.tres"),
	preload("res://assets/materials/vegetation/copa_masa_plaza.tres"),
	preload("res://assets/materials/vegetation/ramitas.tres"),
	preload("res://assets/materials/vegetation/flor.tres"),
	preload("res://assets/materials/vegetation/pasto.tres"),
]
## El tiempo vuelve a 0 cada hora, como TIME, para no perder precisión.
const ANIMATION_ROLLOVER: float = 3600.0
const DAYLIGHT_HOURS: float = SUNSET_HOUR - SUNRISE_HOUR

const SUN_COLOR: Color = Color(1.0, 0.86, 0.66)
const GOLDEN_COLOR: Color = Color(1.0, 0.6, 0.3)
const MOON_COLOR: Color = Color(0.64, 0.75, 1.0)

const DAY_TOP: Color = Color(0.16, 0.34, 0.66)
const DAY_HORIZON: Color = Color(0.66, 0.74, 0.82)
const CLOUD_LIGHT: Color = Color(1.0, 0.98, 0.95)
const CLOUD_SHADOW: Color = Color(0.5, 0.57, 0.67)
const DUSK_TOP: Color = Color(0.2, 0.29, 0.52)
const DUSK_HORIZON: Color = Color(0.96, 0.64, 0.38)
const NIGHT_TOP: Color = Color(0.032, 0.045, 0.1)
const NIGHT_HORIZON: Color = Color(0.1, 0.12, 0.19)
## El suelo del cielo es el color del horizonte oscurecido.
const GROUND_DARKENING: float = 0.55

@export var sun: DirectionalLight3D
@export var world_environment: WorldEnvironment

@export_group("Tiempo")
## Hora inicial (8.0 = 08:00, mañana).
@export_range(0.0, 24.0, 0.25) var start_hour: float = 8.0
## Minutos de juego por segundo real (0.5 = día de 48 minutos reales; 0 = reloj parado).
@export_range(0.0, 60.0, 0.1) var game_minutes_per_second: float = 0.5
@export var light_update_interval: float = 0.25

@export_group("Luz")
## Altura máxima (grados) del sol al mediodía y de la luna a medianoche.
@export_range(10.0, 85.0) var max_elevation_degrees: float = 48.0
@export var sun_energy: float = 1.1
@export var moon_energy: float = 0.4
@export var day_ambient_energy: float = 1.0
## La noche sube la luz ambiental para que se siga viendo.
@export var night_ambient_energy: float = 4.0
## Energía de SDFGI de día y de noche. Con SDFGI activo sustituye a la luz ambiental
## cerca de la cámara, así que es lo que decide cuánto se ve en las sombras.
@export var day_gi_energy: float = 1.0
@export var night_gi_energy: float = 4.0
## Sin SDFGI (calidad BAJA) la luz ambiental del cielo hace todo el relleno: factor sobre su energía.
@export var no_gi_ambient: float = 1.0

@export_group("Atmósfera")
## Distancia (m) a la que empieza la bruma a mediodía y con el sol bajo.
@export var haze_begin_noon: float = 60.0
@export var haze_begin_low_sun: float = 25.0
## Brillo de la bruma mirando hacia el sol, a mediodía y con el sol bajo.
@export_range(0.0, 1.0) var haze_sun_noon: float = 0.08
@export_range(0.0, 1.0) var haze_sun_low: float = 0.35

@export_group("Exposición")
## Límites de la exposición automática (CameraAttributesPractical; 320 = neutro; son brillos de la
## escena: cuanto mayores, más oscura la imagen). El mínimo limita cuánto aclara una calle con mucha
## sombra: de día es alto para que no queme los blancos. El máximo, cuánto oscurece a pleno sol.
@export var exposure_min_day: float = 330.0
@export var exposure_max_day: float = 430.0
@export var exposure_max_night: float = 400.0
## Contraste final de día y de noche.
@export var contrast_day: float = 1.06
@export var contrast_night: float = 1.03
@export var exposure_min_night: float = 310.0

@export_group("Faros")
## Faros que iluminan a la vez, los más cercanos a la cámara.
@export_range(0, 32) var max_headlights: int = 12

@export_group("Interiores")
## Parte de la luz exterior que queda dentro de un local.
@export_range(0.0, 1.0) var interior_light_scale: float = 0.3
@export var interior_fade_time: float = 0.8

var _hour: float = 16.5
var _is_indoors: bool = false
var _exterior_scale: float = 1.0
## Energías sin atenuar, calculadas por la hora.
var _sun_base_energy: float = 0.0
var _ambient_base_energy: float = 1.0
var _gi_base_energy: float = 1.0
var _is_clock_frozen: bool = false
var _are_headlights_on: bool = false
var _light_timer: float = 0.0
var _last_minute: int = -1
## ProceduralSkyMaterial o el ShaderMaterial de cielo.gdshader (mismos nombres de color).
var _sky_material: Material
var _animation_time: float = 0.0


func _ready() -> void:
	if world_environment != null and world_environment.environment != null:
		var sky: Sky = world_environment.environment.sky
		if sky != null:
			_sky_material = sky.sky_material
	# En la escena va apagada: encendida obliga al editor a redibujar la ciudad sin parar.
	if world_environment != null and world_environment.camera_attributes != null:
		world_environment.camera_attributes.auto_exposure_enabled = true
	set_time(start_hour)
	EventBus.interior_entered.connect(_on_interior_entered)
	EventBus.interior_exited.connect(_on_interior_exited)
	EventBus.debug_time_shift_requested.connect(_on_debug_time_shift_requested)
	EventBus.debug_time_freeze_requested.connect(_on_debug_time_freeze_requested)
	# BAJA apaga SDFGI y el relleno pasa a la luz ambiental: recalcular al cambiar de calidad.
	EventBus.graphics_quality_changed.connect(_on_graphics_quality_changed)
	_ensure_graphics_settings.call_deferred()


## Calidad gráfica y resolución dinámica: si el nivel no trae un GraphicsSettings, se crea aquí
## (comparte el entorno y el sol de este nodo).
func _ensure_graphics_settings() -> void:
	if GraphicsSettings.get_instance(get_tree()) != null:
		return
	var graphics: GraphicsSettings = GraphicsSettings.new()
	graphics.name = "GraphicsSettings"
	graphics.world_environment = world_environment
	graphics.sun = sun
	graphics.world = get_parent()
	add_child(graphics)


func _process(delta: float) -> void:
	_animation_time = fposmod(_animation_time + delta, ANIMATION_ROLLOVER)
	for material: ShaderMaterial in ANIMATED_MATERIALS:
		material.set_shader_parameter(&"tiempo", _animation_time)
	if not _is_clock_frozen:
		_hour = fposmod(_hour + delta * game_minutes_per_second / 60.0, HOURS_PER_DAY)
	if _is_indoors and _exterior_scale > interior_light_scale:
		var fade_step: float = delta * (1.0 - interior_light_scale) / maxf(interior_fade_time, 0.01)
		_exterior_scale = maxf(_exterior_scale - fade_step, interior_light_scale)
		_apply_energies()
	_light_timer += delta
	if _light_timer >= light_update_interval:
		_light_timer = 0.0
		_update_light()
		_update_headlights()
	_update_minute()


## Hora actual (0..24, con decimales).
func get_hour() -> float:
	return _hour


## Salta a una hora concreta y aplica luz y cielo al momento.
func set_time(hour: float) -> void:
	_hour = fposmod(hour, HOURS_PER_DAY)
	_light_timer = 0.0
	_last_minute = -1
	_update_light()
	_update_headlights()
	_update_minute()


func _update_minute() -> void:
	var total_minutes: int = floori(_hour * 60.0)
	if total_minutes == _last_minute:
		return
	_last_minute = total_minutes
	_update_sky()
	@warning_ignore("integer_division")
	EventBus.time_of_day_changed.emit(total_minutes / 60, total_minutes % 60)


## Elevación del sol en grados: negativa de noche (entonces la de la luna es la opuesta).
func _get_sun_elevation() -> float:
	return sin(PI * (_hour - SUNRISE_HOUR) / DAYLIGHT_HOURS) * max_elevation_degrees


func _update_light() -> void:
	if sun == null:
		return
	var sun_elevation: float = _get_sun_elevation()
	var elevation: float = absf(sun_elevation)
	var is_day: bool = sun_elevation >= 0.0
	# Sale por +X (este), pasa por +Z (sur) y se pone por -X (oeste); la luna igual.
	var rise_hour: float = SUNRISE_HOUR if is_day else SUNSET_HOUR
	var azimuth: float = PI * fposmod(_hour - rise_hour, HOURS_PER_DAY) / DAYLIGHT_HOURS
	var height: float = deg_to_rad(elevation)
	var to_light: Vector3 = Vector3(cos(azimuth) * cos(height), sin(height), sin(azimuth) * cos(height))
	sun.global_basis = Basis.looking_at(-to_light, Vector3.UP)

	var rise: float = smoothstep(0.0, 9.0, elevation)
	if is_day:
		_sun_base_energy = sun_energy * rise
		sun.light_color = GOLDEN_COLOR.lerp(SUN_COLOR, smoothstep(6.0, 52.0, elevation))
	else:
		# La luna espera a que acabe el crepúsculo: antes daba sombras azules con el cielo aún claro.
		_sun_base_energy = moon_energy * smoothstep(7.0, 22.0, elevation)
		sun.light_color = MOON_COLOR
	_apply_energies()


func _apply_energies() -> void:
	if sun != null:
		sun.light_energy = _sun_base_energy * _exterior_scale
	if world_environment != null and world_environment.environment != null:
		var fill: float = 1.0 if world_environment.environment.sdfgi_enabled else no_gi_ambient
		world_environment.environment.ambient_light_energy = _ambient_base_energy * _exterior_scale * fill
		world_environment.environment.sdfgi_energy = _gi_base_energy * _exterior_scale


func _on_interior_entered(_interior_name: String) -> void:
	_is_indoors = true


func _on_interior_exited(_interior_name: String) -> void:
	_is_indoors = false
	_exterior_scale = 1.0
	_apply_energies()


## true entre las 18:30 y las 06:30.
func is_dark() -> bool:
	return _hour >= HEADLIGHTS_ON_HOUR or _hour < HEADLIGHTS_OFF_HOUR


## De noche reparte los faros encendidos; de día solo actúa una vez, al amanecer.
func _update_headlights() -> void:
	var dark: bool = is_dark()
	if not dark and not _are_headlights_on:
		return
	_are_headlights_on = dark
	var camera: Camera3D = get_viewport().get_camera_3d()
	var candidates: Array[VehicleHeadlight] = []
	for node: Node in get_tree().get_nodes_in_group(VehicleHeadlight.GROUP):
		var headlight: VehicleHeadlight = node as VehicleHeadlight
		if headlight == null:
			continue
		if not dark or not headlight.is_candidate():
			headlight.apply(false, false)
			continue
		if camera != null:
			headlight.camera_distance = camera.global_position.distance_squared_to(headlight.global_position)
		candidates.append(headlight)
	candidates.sort_custom(_is_closer)
	for index: int in candidates.size():
		candidates[index].apply(true, index < max_headlights)


func _is_closer(a: VehicleHeadlight, b: VehicleHeadlight) -> bool:
	return a.camera_distance < b.camera_distance


func _update_sky() -> void:
	if world_environment == null or world_environment.environment == null:
		return
	var elevation: float = _get_sun_elevation()
	var daylight: float = smoothstep(-16.0, 14.0, elevation)
	var dusk: float = smoothstep(-12.0, 2.0, elevation) * (1.0 - smoothstep(5.0, 22.0, elevation))
	# Crepúsculo: sin sol ni luna directos, el relleno del cielo sostiene la escena.
	var twilight: float = smoothstep(-22.0, -5.0, elevation) * (1.0 - smoothstep(-2.0, 12.0, elevation))
	_ambient_base_energy = lerpf(night_ambient_energy, day_ambient_energy, daylight) * (1.0 + 0.7 * twilight)
	_gi_base_energy = lerpf(night_gi_energy, day_gi_energy, daylight) * (1.0 + 0.7 * twilight)
	_apply_energies()
	_update_haze(elevation, daylight)
	_update_windows(elevation)
	_update_lamps(elevation)
	if _sky_material == null:
		return
	var horizon: Color = NIGHT_HORIZON.lerp(DAY_HORIZON, daylight).lerp(DUSK_HORIZON, dusk)
	var ground: Color = horizon.darkened(GROUND_DARKENING)
	var top: Color = NIGHT_TOP.lerp(DAY_TOP, daylight).lerp(DUSK_TOP, dusk * 0.6)
	_set_sky_color(&"sky_top_color", top)
	_set_sky_color(&"sky_horizon_color", horizon)
	_set_sky_color(&"ground_horizon_color", ground.lerp(horizon, 0.35))
	_set_sky_color(&"ground_bottom_color", ground)
	var shader_sky: ShaderMaterial = _sky_material as ShaderMaterial
	if shader_sky != null:
		shader_sky.set_shader_parameter(&"noche", 1.0 - smoothstep(-14.0, -3.0, elevation))
		shader_sky.set_shader_parameter(&"cloud_light", NIGHT_HORIZON.lerp(CLOUD_LIGHT, daylight).lerp(DUSK_HORIZON, dusk * 0.8).darkened(0.45 * twilight))
		shader_sky.set_shader_parameter(&"cloud_shadow", NIGHT_TOP.lerp(CLOUD_SHADOW, daylight).lerp(DUSK_TOP, dusk * 0.5))


## Bruma de distancia: con el sol bajo empieza antes y brilla hacia el sol; de noche, sin brillo.
func _update_haze(elevation: float, daylight: float) -> void:
	var environment: Environment = world_environment.environment
	var low_sun: float = 1.0 - smoothstep(8.0, 34.0, elevation)
	environment.fog_depth_begin = lerpf(haze_begin_noon, haze_begin_low_sun, low_sun)
	environment.fog_sun_scatter = lerpf(haze_sun_noon, haze_sun_low, low_sun) * smoothstep(0.0, 8.0, elevation)
	environment.adjustment_saturation = lerpf(0.9, lerpf(1.12, 1.06, low_sun), daylight)
	environment.adjustment_contrast = lerpf(contrast_night, contrast_day, daylight)
	var attributes: CameraAttributesPractical = world_environment.camera_attributes as CameraAttributesPractical
	if attributes != null:
		attributes.auto_exposure_min_sensitivity = lerpf(exposure_min_night, exposure_min_day, daylight)
		attributes.auto_exposure_max_sensitivity = lerpf(exposure_max_night, exposure_max_day, daylight)


## Las tiendas prenden al caer el sol y cierran entre las 20:30 y las 23:00. Las casas se van prendiendo
## (hasta 6 de cada 10) y de madrugada casi todas están apagadas.
func _update_windows(elevation: float) -> void:
	var sunlight: float = smoothstep(-7.0, 12.0, elevation)
	var evening: float = 0.6 * (1.0 - smoothstep(2.0, 12.0, elevation))
	var late_hour: float = _hour if _hour > 12.0 else _hour + HOURS_PER_DAY
	var late: float = smoothstep(22.0, 24.5, late_hour) * (1.0 - smoothstep(28.5, 30.0, late_hour))
	var closing: float = smoothstep(20.5, 23.0, late_hour) * (1.0 - smoothstep(30.5, 32.0, late_hour))
	var shops: float = lerpf(1.4 * evening, 0.14, closing)
	for material: ShaderMaterial in GLASS_MATERIALS:
		material.set_shader_parameter(&"luz_dia", sunlight)
		material.set_shader_parameter(&"encendidos", lerpf(evening, 0.1, late))
		material.set_shader_parameter(&"tiendas_abiertas", shops)


## Las farolas prenden al ponerse el sol, a la vez que los faros de los coches.
func _update_lamps(elevation: float) -> void:
	var lit: float = 1.0 - smoothstep(-1.5, 2.0, elevation)
	LAMP_GLASS.set_shader_parameter(&"encendido", lit)
	LAMP_BULB.set(&"emission_energy_multiplier", LAMP_BULB_ENERGY * lit)
	GLASS_MATERIALS[0].set_shader_parameter(&"farol_encendido", lit)


func _on_debug_time_shift_requested(hours: float) -> void:
	set_time(_hour + hours)


func _on_debug_time_freeze_requested() -> void:
	_is_clock_frozen = not _is_clock_frozen


func _on_graphics_quality_changed(_quality: int, _label: String) -> void:
	_apply_energies()


func _set_sky_color(parameter: StringName, color: Color) -> void:
	var shader_sky: ShaderMaterial = _sky_material as ShaderMaterial
	if shader_sky != null:
		shader_sky.set_shader_parameter(parameter, color)
	else:
		_sky_material.set(parameter, color)
