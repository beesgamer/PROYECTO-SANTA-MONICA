class_name ShopPoint
extends Area3D
## Punto de compra: al acercarse a pie aparece el botón COMPRAR (o tecla E) y, al
## pulsarlo, cobra `price` y entrega el artículo. No cobra si falta dinero o si no
## hace falta (salud completa).
##
## Emite EventBus.purchase_completed(item_type, price) y avisa con subtítulos.
##
## Nodos requeridos (definidos en res://world/shop_point.tscn):
##   ShopPoint (Area3D) ├── CollisionShape3D (CylinderShape3D)
##                      ├── Pad (MeshInstance3D, aro a ras de suelo)
##                      ├── Stand (MeshInstance3D, exhibidor) e Item (MeshInstance3D, el artículo)
##                      └── Label (Label3D)

const PLAYER_GROUP: StringName = &"player"
const ITEM_AMMO: String = "ammo"
const ITEM_HEALTH: String = "health"
const PROMPT_TEXT: String = "COMPRAR"
const SUBTITLE_TIME: float = 2.5
const RING_COLOR: Color = Color(0.93, 0.79, 0.45, 0.35)

@export_enum("ammo", "health") var item_type: String = ITEM_AMMO
@export var item_label: String = "MUNICIÓN"
@export var price: int = 50
## Balas o puntos de salud que entrega.
@export var amount: int = 30

var _player: Player

@onready var _pad: MeshInstance3D = $Pad
@onready var _item: MeshInstance3D = $Item
@onready var _label: Label3D = $Label


func _ready() -> void:
	collision_layer = 0
	collision_mask = PhysicsLayers.WORLD
	monitorable = false
	_pad.set_instance_shader_parameter(&"marker_color", RING_COLOR)
	_item.mesh = PickupItem.get_type_mesh(item_type)
	_item.position.y += _item.mesh.get_aabb().size.y * 0.5
	_label.text = "%s\n$%d" % [item_label, price]
	body_entered.connect(_on_body_entered)
	body_exited.connect(_on_body_exited)
	EventBus.action_interact_pressed.connect(_on_interact_pressed)


func _on_body_entered(body: Node3D) -> void:
	if body.is_in_group(PLAYER_GROUP):
		_player = body as Player
		EventBus.interaction_prompt_changed.emit(self, PROMPT_TEXT)


func _on_body_exited(body: Node3D) -> void:
	if body == _player:
		_player = null
		EventBus.interaction_prompt_changed.emit(self, "")


func _on_interact_pressed() -> void:
	if _player == null or _player.is_in_vehicle():
		return
	if item_type == ITEM_HEALTH and GameManager.health >= GameManager.max_health:
		_say("Ya tienes la salud completa.")
		return
	if not GameManager.try_spend_money(price):
		_say("No te alcanza: cuesta $%d." % price)
		return
	if item_type == ITEM_HEALTH:
		GameManager.heal(float(amount))
		_say("+%d de salud por $%d. ¡Cuídese!" % [amount, price])
	else:
		_player.add_ammo(amount)
		_say("+%d balas por $%d." % [amount, price])
	EventBus.purchase_completed.emit(item_type, price)


func _say(text: String) -> void:
	EventBus.subtitle_requested.emit("[Tendero]: " + text, SUBTITLE_TIME)
