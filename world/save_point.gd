class_name SavePoint
extends Area3D
## Punto de descanso de la casa segura: al acercarse a pie aparece el botón GUARDAR (o
## tecla E). Cura del todo y pide guardar la partida. No funciona con la policía encima.
##
## Emite EventBus.save_requested; SaveManager guarda y confirma con un subtítulo.
##
## Nodos requeridos (definidos en res://world/save_point.tscn):
##   SavePoint (Area3D) ├── CollisionShape3D (CylinderShape3D)
##                      ├── Pad (MeshInstance3D, aro a ras de suelo)
##                      └── Label (Label3D)

const PLAYER_GROUP: StringName = &"player"
const PROMPT_TEXT: String = "GUARDAR"
const PAD_COLOR: Color = Color(0.6, 0.76, 0.86, 0.35)
const SUBTITLE_TIME: float = 2.5

var _player: Player

@onready var _pad: MeshInstance3D = $Pad


func _ready() -> void:
	collision_layer = 0
	collision_mask = PhysicsLayers.WORLD
	monitorable = false
	_pad.set_instance_shader_parameter(&"marker_color", PAD_COLOR)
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
	if GameManager.wanted_stars > 0:
		EventBus.subtitle_requested.emit("La policía te busca. Piérdela primero.", SUBTITLE_TIME)
		return
	GameManager.heal(GameManager.max_health)
	EventBus.save_requested.emit()
