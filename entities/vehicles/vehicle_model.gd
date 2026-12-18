class_name VehicleModel
extends Resource
## Aspecto y medidas de un vehículo civil (compacto, taxi, SUV, pickup). TrafficCar y SedanBase lo
## reciben en `model`; null = el sedán de la escena.
##
## Solo cambia mallas, pintura, caja de colisión y posiciones de luces y humo. Ruedas, suspensión,
## masa, centro de masas e inercia siguen siendo los del sedán: todos conducen igual.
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


func get_color(index: int) -> Color:
	return colors[index % colors.size()] if not colors.is_empty() else Color.WHITE


## Caja de colisión desde `bottom` metros del suelo hasta casi el techo. Devuelve su centro.
func fit_box(collision: CollisionShape3D, bottom: float) -> void:
	var box: BoxShape3D = BoxShape3D.new()
	box.size = Vector3(width - 0.04, height - 0.08 - bottom, half_length * 2.0 - 0.1)
	collision.shape = box
	collision.position = Vector3(0.0, bottom + box.size.y * 0.5, 0.0)
