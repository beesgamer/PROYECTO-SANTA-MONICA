class_name VehicleHeadlight
extends SpotLight3D
## Faro delantero (nodo HeadlightSpot de cada vehículo, fuera de ArtRoot): un solo
## SpotLight3D sin sombras. Alcance, ángulo y energía se ajustan en cada escena.
##
## El vehículo indica si está en marcha (set_powered()) y DayNightCycle decide, de
## noche, qué faros iluminan: el renderizador Mobile admite 8 SpotLight3D por malla
## (el suelo es una sola malla), así que solo se encienden los más cercanos a la
## cámara. Las lentes (Headlight* de ArtRoot) sí brillan en todos los coches en marcha.

const GROUP: StringName = &"vehicle_headlights"

## Distancia a la cámara; la calcula DayNightCycle para ordenar los faros.
var camera_distance: float = 0.0

var _is_powered: bool = false
var _is_lit: bool = false
var _lenses: Array[MeshInstance3D] = []


func _ready() -> void:
	visible = false
	add_to_group(GROUP)


## Mallas de las lentes que brillan con el faro (VehicleArt.get_headlight_lenses()).
func set_lenses(lenses: Array[MeshInstance3D]) -> void:
	_lenses = lenses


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
	refresh_lenses()


## Vuelve a poner las lentes en su estado (tras usarlas como intermitentes).
func refresh_lenses() -> void:
	var material: Material = MaterialLibrary.get_headlight_on() if _is_lit else null
	for lens: MeshInstance3D in _lenses:
		lens.material_override = material
