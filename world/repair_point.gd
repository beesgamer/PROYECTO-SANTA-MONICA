class_name RepairPoint
extends Area3D
## Marcador del taller: detén encima el coche que conduces y, tras repair_time segundos,
## cobra `price` y lo deja como nuevo. No cobra si el coche está intacto o falta dinero.
## Para volver a usarlo hay que salir del marcador.
##
## Emite EventBus.purchase_completed(ITEM_REPAIR, price) y avisa con subtítulos.
##
## Nodos requeridos (definidos en res://world/repair_point.tscn):
##   RepairPoint (Area3D) ├── CollisionShape3D (BoxShape3D)
##                        ├── Pad (MeshInstance3D, recuadro pintado a ras de suelo)
##                        └── Label (Label3D)

const ITEM_REPAIR: String = "repair"
const PAD_COLOR: Color = Color(0.93, 0.79, 0.45, 0.35)
const SUBTITLE_TIME: float = 2.5

@export var price: int = 100
@export var repair_time: float = 1.0
## Velocidad (m/s) por debajo de la cual el coche se considera detenido.
@export var max_speed: float = 1.0

var _vehicle: SedanBase
var _stopped_time: float = 0.0
var _is_done: bool = false

@onready var _pad: MeshInstance3D = $Pad
@onready var _label: Label3D = $Label


func _ready() -> void:
	collision_layer = 0
	collision_mask = PhysicsLayers.VEHICLES
	monitorable = false
	_pad.set_instance_shader_parameter(&"marker_color", PAD_COLOR)
	_label.text = "REPARAR\n$%d" % price
	body_entered.connect(_on_body_entered)
	body_exited.connect(_on_body_exited)
	set_physics_process(false)


func _physics_process(delta: float) -> void:
	if _is_done or not _vehicle.is_driven() or _vehicle.linear_velocity.length() > max_speed:
		_stopped_time = 0.0
		return
	_stopped_time += delta
	if _stopped_time >= repair_time:
		_is_done = true
		_repair()


func _repair() -> void:
	var vehicle_health: VehicleHealth = _vehicle.get_vehicle_health()
	if vehicle_health.is_disabled():
		return
	if vehicle_health.health >= vehicle_health.max_health:
		_say("Ese carro está como nuevo.")
	elif not GameManager.try_spend_money(price):
		_say("No te alcanza: cuesta $%d." % price)
	else:
		vehicle_health.restore()
		_say("Listo, quedó como nuevo. Son $%d." % price)
		EventBus.purchase_completed.emit(ITEM_REPAIR, price)


func _on_body_entered(body: Node3D) -> void:
	var sedan: SedanBase = body as SedanBase
	if sedan == null or (_vehicle != null and _vehicle.is_driven()):
		return
	_vehicle = sedan
	_stopped_time = 0.0
	_is_done = false
	set_physics_process(true)


func _on_body_exited(body: Node3D) -> void:
	if body == _vehicle:
		_vehicle = null
		set_physics_process(false)


func _say(text: String) -> void:
	EventBus.subtitle_requested.emit("[Mecánico]: " + text, SUBTITLE_TIME)
