class_name GraphicsSettings
extends Node
## Calidad gráfica y ajuste automático (nodo del nivel, no Autoload; lo crea DayNightCycle).
##
## Medido en una Mac M5 sin ventilador, ventana de 2912×1489 (4.3 MP), recorriendo el boulevard en coche:
## - SDFGI: cada desplazamiento de una cascada sube la GPU de ~20 a ~28 ms, con cualquier tamaño de
##   celda, oclusión o número de cascadas. Solo lo lleva ULTRA. Las demás rellenan las sombras con la
##   luz del cielo (DayNightCycle.no_gi_ambient), que en exteriores se ve casi igual.
## - SSR ~2 ms, sombra suave media → muy baja ~1.5 ms, resplandor ~1.2 ms, SSAO ~1.2 ms.
## - FSR 2 costaba 6.6 ms por sí solo: no se usa. Por debajo de escala 1, FSR 1.
##
## Las calidades fijas se definen en megapíxeles de render, no en un porcentaje: a 1080p ALTA va a
## resolución nativa y en una ventana Retina baja lo justo. AUTO recorre AUTO_STEPS según la GPU.
##
## También decide a qué distancia se ve el detalle del mundo (DETAIL_SCALES, DetailRanges).
##
## Elegir calidad: menú de pausa → GRÁFICOS (EventBus.graphics_quality_requested). Se guarda
## en user://graficos.cfg. Escala, FPS y GPU se ven en el DebugMonitor (F3).

enum Quality { AUTO, ULTRA, HIGH, MEDIUM, LOW }

const LABELS: PackedStringArray = ["AUTO", "ULTRA", "ALTA", "MEDIA", "BAJA"]
const CONFIG_PATH: String = "user://graficos.cfg"
## Megapíxeles de render por calidad fija (AUTO ajusta la escala sola; 0 = nativa siempre).
const RENDER_MEGAPIXELS: PackedFloat32Array = [0.0, 0.0, 2.7, 2.4, 1.5]
## Cuánto se alejan, por calidad, los relevos de detalle (x) y el límite de lo lejano (y). Medido a
## 1080p: 1.6 y 1.5 cuestan de 0.5 a 2 ms de GPU y nada apreciable de CPU.
const DETAIL_SCALES: PackedVector2Array = [
	Vector2(1.5, 1.5), Vector2(2.2, 1.8), Vector2(1.6, 1.5), Vector2(1.3, 1.3), Vector2(1.0, 1.0),
]
## Peldaños de AUTO, de más caro a más barato: escala, calidad de sombra suave y SSR (1 = sí).
const AUTO_STEPS: Array[Vector3] = [
	Vector3(1.0, RenderingServer.SHADOW_QUALITY_SOFT_MEDIUM, 1.0),
	Vector3(1.0, RenderingServer.SHADOW_QUALITY_SOFT_LOW, 0.0),
	Vector3(1.0, RenderingServer.SHADOW_QUALITY_SOFT_VERY_LOW, 0.0),
	Vector3(0.92, RenderingServer.SHADOW_QUALITY_SOFT_VERY_LOW, 0.0),
	Vector3(0.85, RenderingServer.SHADOW_QUALITY_SOFT_VERY_LOW, 0.0),
	Vector3(0.78, RenderingServer.SHADOW_QUALITY_SOFT_VERY_LOW, 0.0),
	Vector3(0.72, RenderingServer.SHADOW_QUALITY_SOFT_VERY_LOW, 0.0),
]
## Peldaño con el que arranca AUTO: a medio camino, para no empezar a tirones.
const AUTO_START_STEP: int = 3

@export var world_environment: WorldEnvironment
@export var sun: DirectionalLight3D
## Por debajo de 16.6 ms con margen: el resto del cuadro (CPU, presentación) también cuenta.
@export_range(8.0, 33.0) var target_gpu_ms: float = 14.5
## Suelo de la escala de render: por debajo la imagen se ve borrosa (follaje sobre todo).
@export_range(0.5, 1.0) var min_scale: float = 0.72

## Nivel cuyos objetos ajusta DetailRanges (lo pone DayNightCycle).
var world: Node

var quality: Quality = Quality.AUTO
var current_scale: float = 1.0
var gpu_ms: float = 0.0

var _detail: DetailRanges
var _gpu_average: float = 0.0
## Oclusión de cámara: los `OccluderInstance3D` de `Oclusores` (tools/build_oclusores.gd) ocultan lo que queda
## detrás de las manzanas. Se activa aquí, en el viewport, sin tocar project.godot.
@export var use_occlusion_culling: bool = true

var _cooldown: float = 0.0
var _auto_step: int = 0
var _shadow_quality: RenderingServer.ShadowQuality = RenderingServer.SHADOW_QUALITY_SOFT_LOW


static func get_instance(tree: SceneTree) -> GraphicsSettings:
	return tree.get_first_node_in_group(&"graphics_settings") as GraphicsSettings


func _ready() -> void:
	add_to_group(&"graphics_settings")
	process_mode = Node.PROCESS_MODE_ALWAYS
	RenderingServer.viewport_set_measure_render_time(get_viewport().get_viewport_rid(), true)
	get_viewport().use_occlusion_culling = use_occlusion_culling
	EventBus.graphics_quality_requested.connect(_on_quality_requested)
	get_viewport().size_changed.connect(_on_viewport_resized)
	var config: ConfigFile = ConfigFile.new()
	if config.load(CONFIG_PATH) == OK:
		quality = clampi(int(config.get_value("graficos", "calidad", Quality.AUTO)), 0, Quality.LOW) as Quality
	apply(quality)
	# Diferido: el nivel termina de montarse en este mismo cuadro.
	_create_detail_ranges.call_deferred()


func _create_detail_ranges() -> void:
	if world == null:
		return
	_detail = DetailRanges.new()
	_detail.name = "DetailRanges"
	add_child(_detail)
	_detail.collect(world)
	_apply_detail()


func _apply_detail() -> void:
	if _detail != null:
		_detail.apply(DETAIL_SCALES[quality].x, DETAIL_SCALES[quality].y)


func _process(delta: float) -> void:
	var viewport_rid: RID = get_viewport().get_viewport_rid()
	gpu_ms = RenderingServer.viewport_get_measured_render_time_gpu(viewport_rid)
	if quality != Quality.AUTO or gpu_ms <= 0.0:
		return
	_gpu_average = lerpf(_gpu_average if _gpu_average > 0.0 else gpu_ms, gpu_ms, clampf(delta * 3.0, 0.0, 1.0))
	_cooldown -= delta
	if _cooldown > 0.0:
		return
	# Histéresis: baja rápido si no llega y sube solo con margen claro (evita el vaivén).
	if _gpu_average > target_gpu_ms * 1.06 and _auto_step < AUTO_STEPS.size() - 1:
		_set_auto_step(_auto_step + 1)
		_cooldown = 0.8
	elif _gpu_average < target_gpu_ms * 0.75 and _auto_step > 0:
		_set_auto_step(_auto_step - 1)
		_cooldown = 3.0


## Aplica una calidad. Todo se cambia en tiempo de ejecución: project.godot no se toca.
func apply(new_quality: Quality) -> void:
	quality = new_quality
	var viewport: Viewport = get_viewport()
	viewport.msaa_3d = Viewport.MSAA_DISABLED
	# ULTRA: TAA (estabiliza el follaje recortado); el resto: SMAA, casi igual de limpio y más barato.
	viewport.use_taa = quality == Quality.ULTRA
	viewport.screen_space_aa = Viewport.SCREEN_SPACE_AA_DISABLED if quality == Quality.ULTRA else Viewport.SCREEN_SPACE_AA_SMAA
	viewport.fsr_sharpness = 0.3
	# Siempre 4096 y 4 cascadas: con 2048 y 2, el borde de las sombras salía en dientes de sierra.
	RenderingServer.directional_shadow_atlas_set_size(4096, true)
	RenderingServer.gi_set_use_half_resolution(quality != Quality.ULTRA)
	if world_environment and world_environment.environment:
		var environment: Environment = world_environment.environment
		environment.sdfgi_enabled = quality == Quality.ULTRA
		environment.sdfgi_min_cell_size = 0.2
		environment.sdfgi_cascades = 4
		# En AUTO lo decide el peldaño.
		environment.ssr_enabled = quality in [Quality.ULTRA, Quality.HIGH]
		environment.ssr_max_steps = 64 if quality == Quality.ULTRA else 40
		environment.ssao_enabled = true
		environment.ssil_enabled = quality == Quality.ULTRA
	if sun:
		sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS
		sun.directional_shadow_max_distance = 140.0 if quality != Quality.LOW else 100.0
	match quality:
		Quality.AUTO:
			_set_auto_step(AUTO_START_STEP)
			_gpu_average = 0.0
			_cooldown = 2.0
		Quality.ULTRA:
			_set_render(_get_fixed_scale(), RenderingServer.SHADOW_QUALITY_SOFT_HIGH)
		Quality.HIGH:
			_set_render(_get_fixed_scale(), RenderingServer.SHADOW_QUALITY_SOFT_LOW)
		Quality.MEDIUM:
			_set_render(_get_fixed_scale(), RenderingServer.SHADOW_QUALITY_SOFT_LOW)
		Quality.LOW:
			_set_render(_get_fixed_scale(), RenderingServer.SHADOW_QUALITY_SOFT_LOW)
	_apply_detail()
	var config: ConfigFile = ConfigFile.new()
	config.set_value("graficos", "calidad", int(quality))
	config.save(CONFIG_PATH)
	EventBus.graphics_quality_changed.emit(int(quality), LABELS[quality])


## Escala con la que una calidad fija cabe en sus megapíxeles con el tamaño actual de la ventana.
func _get_fixed_scale() -> float:
	var budget: float = RENDER_MEGAPIXELS[quality]
	var window_size: Vector2 = _get_render_size()
	var megapixels: float = window_size.x * window_size.y / 1.0e6
	return 1.0 if budget <= 0.0 or megapixels <= budget else sqrt(budget / megapixels)


## Tamaño real en píxeles: con stretch canvas_items, get_visible_rect() da el tamaño lógico.
func _get_render_size() -> Vector2:
	var viewport: Viewport = get_viewport()
	var window: Window = viewport as Window
	return Vector2(window.size) if window != null else viewport.get_visible_rect().size


func _on_viewport_resized() -> void:
	if quality != Quality.AUTO:
		_set_render(_get_fixed_scale(), _shadow_quality)


func get_label() -> String:
	return LABELS[quality]


func _set_auto_step(step: int) -> void:
	_auto_step = clampi(step, 0, AUTO_STEPS.size() - 1)
	var settings: Vector3 = AUTO_STEPS[_auto_step]
	if world_environment and world_environment.environment:
		world_environment.environment.ssr_enabled = settings.z > 0.5
	_set_render(settings.x, int(settings.y) as RenderingServer.ShadowQuality)


func _set_render(scale: float, shadow_quality: RenderingServer.ShadowQuality) -> void:
	_shadow_quality = shadow_quality
	current_scale = clampf(snappedf(scale, 0.01), min_scale, 1.0)
	var viewport: Viewport = get_viewport()
	# A escala 1 no hace falta escalador; por debajo, FSR 1 (barato, nítido con SMAA/TAA).
	viewport.scaling_3d_mode = Viewport.SCALING_3D_MODE_BILINEAR if current_scale >= 0.999 else Viewport.SCALING_3D_MODE_FSR
	viewport.scaling_3d_scale = current_scale
	RenderingServer.directional_soft_shadow_filter_set_quality(shadow_quality)


func _on_quality_requested(requested: int) -> void:
	apply(clampi(requested, 0, Quality.LOW) as Quality)
