class_name VehicleModel
extends Resource
## Aspecto y medidas de un vehículo civil (compacto, taxi, SUV, pickup). TrafficCar y SedanBase lo
## reciben en `model`; null = el sedán de la escena.
##
## Cambia mallas, pintura, caja de colisión, luces, sonido del motor y manejo. El manejo son factores
## sobre los valores de SedanBase (1 = sedán); la suspensión y las ruedas no se tocan: la fuerza del
## muelle de Godot ya va multiplicada por la masa, así que la altura es la misma.
##
## Los genera tools/importar_vehiculos.gd (assets/models/vehicles/<nombre>.tres).

@export var body: ArrayMesh
@export var glass: ArrayMesh
@export var roof: ArrayMesh
@export var trim: ArrayMesh
@export var headlight: ArrayMesh
@export var taillight: ArrayMesh
## Añadidos que no se pintan (letrero y número del taxi).
@export var extras: Array[ArrayMesh] = []

@export_group("Medidas (m, origen en el suelo)")
@export var half_length: float = 2.15
@export var width: float = 1.88
@export var height: float = 1.43
@export var headlight_position: Vector3 = Vector3(0.6, 0.62, -2.165)
@export var taillight_position: Vector3 = Vector3(0.6, 0.75, 2.165)
@export var hood_height: float = 1.0

@export_group("Pintura")
@export var colors: Array[Color] = []
## Parámetros de pintura_auto.gdshader propios de esta carrocería (juntas, franja).
@export var paint_parameters: Dictionary[StringName, Variant] = {}

@export_group("Manejo (1 = sedán)")
@export var mass: float = 1200.0
@export var acceleration: float = 1.0
@export var top_speed: float = 1.0
@export var braking: float = 1.0
## Ángulo de las ruedas y rapidez del volante.
@export var steering: float = 1.0
@export var steering_speed: float = 1.0
@export var front_grip: float = 1.0
@export var rear_grip: float = 1.0

@export_group("Motor (sonido)")
@export var engine_pitch: float = 1.0
@export var engine_v8: bool = false


func get_color(index: int) -> Color:
	return colors[index % colors.size()] if not colors.is_empty() else Color.WHITE


## Caja de colisión desde `bottom` metros del suelo hasta casi el techo. Devuelve su centro.
func fit_box(collision: CollisionShape3D, bottom: float) -> void:
	var box: BoxShape3D = BoxShape3D.new()
	box.size = Vector3(width - 0.04, height - 0.08 - bottom, half_length * 2.0 - 0.1)
	collision.shape = box
	collision.position = Vector3(0.0, bottom + box.size.y * 0.5, 0.0)
