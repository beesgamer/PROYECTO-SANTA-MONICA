class_name VehicleHeadlight
extends SpotLight3D
## Faro delantero (nodo HeadlightSpot de cada vehículo, fuera de ArtRoot): un solo
## SpotLight3D. La posición está en cada escena; el haz, aquí. El coche que conduce el jugador lleva luz baja
## con corte arriba y dos focos (haz_faros.png, tools/generar_haz_faros.py): Godot solo proyecta la textura
## si la luz tiene sombras, así que los demás usan un cono sencillo sin sombras.
##
## El vehículo indica si está en marcha (set_powered()) y DayNightCycle decide, de
## noche, qué faros iluminan: solo los más cercanos a la cámara
## (max_headlights), por rendimiento. Las lentes (Headlight* de ArtRoot) sí brillan en todos los coches en marcha.

## Cambiaron las luces del coche (VehicleArt prende o apaga las traseras con ella).
signal lit_changed(is_lit: bool)

const GROUP: StringName = &"vehicle_headlights"
const BEAM: Texture2D = preload("res://assets/textures/vehicles/haz_faros.png")
const BEAM_COLOR: Color = Color(1.0, 0.9, 0.72)

## Distancia a la cámara; la calcula DayNightCycle para ordenar los faros.
var camera_distance: float = 0.0

var _is_powered: bool = false
var _is_lit: bool = false
var _lenses: Array[MeshInstance3D] = []


func _ready() -> void:
	visible = false
	light_color = BEAM_COLOR
	set_main(false)
	add_to_group(GROUP)


## Mallas de las lentes que brillan con el faro (VehicleArt.get_headlight_lenses()).
func set_lenses(lenses: Array[MeshInstance3D]) -> void:
	_lenses = lenses


## true = faros del coche que conduce el jugador: haz con dibujo y sombras.
func set_main(is_main: bool) -> void:
	shadow_enabled = is_main
	light_projector = BEAM if is_main else null
	spot_range = 60.0 if is_main else 30.0
	spot_angle = 38.0 if is_main else 36.0
	spot_attenuation = 0.2 if is_main else 0.3
	spot_angle_attenuation = 0.3 if is_main else 1.6
	light_energy = 26.0 if is_main else 7.0
	rotation = Vector3(deg_to_rad(-4.0 if is_main else -11.0), 0.0, 0.0)


## true = motor en marcha: puede encenderse de noche.
func set_powered(is_powered: bool) -> void:
	_is_powered = is_powered
	if not is_powered:
		apply(false, false)


## true si el coche está en marcha y en el mundo (no oculto en el pool).
func is_candidate() -> bool:
	var vehicle: Node3D = get_parent_node_3d()
	return _is_powered and vehicle != null and vehicle.is_visible_in_tree()


## is_lit: lentes brillantes. casts_light: además ilumina la calle.
func apply(is_lit: bool, casts_light: bool) -> void:
	visible = casts_light
	if is_lit == _is_lit:
		return
	_is_lit = is_lit
	lit_changed.emit(is_lit)
	refresh_lenses()


## Vuelve a poner las lentes en su estado (tras usarlas como intermitentes).
func refresh_lenses() -> void:
	var material: Material = MaterialLibrary.get_headlight_on() if _is_lit else null
	for lens: MeshInstance3D in _lenses:
		lens.material_override = material
