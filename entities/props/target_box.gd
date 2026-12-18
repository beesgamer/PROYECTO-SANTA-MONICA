class_name TargetBox
extends RigidBody3D
## Caja objetivo con vida para probar armas.
##
## take_damage(amount) resta vida, la muestra en un Label3D y destella en blanco.
## Las balas la empujan (impulso desde WeaponSystem). Al llegar a 0 se oculta,
## se congela y sin colisión; tras respawn_time reaparece en su posición original
## con la vida llena (se reutiliza el nodo, nada de queue_free()).
##
## Nodos requeridos (definidos en res://entities/props/target_box.tscn):
##   TargetBox (RigidBody3D)
##   ├── CollisionShape3D (BoxShape3D)
##   ├── Mesh (MeshInstance3D, BoxMesh con material propio)
##   └── HealthLabel (Label3D)

const FLASH_TIME: float = 0.08
const FLASH_COLOR: Color = Color(1.0, 1.0, 1.0)

@export var max_health: float = 100.0
@export var respawn_time: float = 6.0

var _health: float = 0.0
var _spawn_transform: Transform3D = Transform3D.IDENTITY
var _base_color: Color = Color.WHITE
var _material: StandardMaterial3D
var _flash_timer: float = 0.0

@onready var _collision_shape: CollisionShape3D = $CollisionShape3D
@onready var _mesh_instance: MeshInstance3D = $Mesh
@onready var _health_label: Label3D = $HealthLabel


func _ready() -> void:
	_spawn_transform = global_transform
	# Material propio por caja para que el destello no afecte a las demás.
	var source: StandardMaterial3D = _mesh_instance.mesh.surface_get_material(0) as StandardMaterial3D
	_material = source.duplicate() as StandardMaterial3D if source != null else StandardMaterial3D.new()
	_base_color = _material.albedo_color
	_mesh_instance.material_override = _material
	_reset_health()
	set_process(false)
	ArtUtils.set_dynamic_gi(self)


func _process(delta: float) -> void:
	# Solo corre durante el destello.
	_flash_timer -= delta
	if _flash_timer <= 0.0:
		_material.albedo_color = _base_color
		set_process(false)


func take_damage(amount: float) -> void:
	if _health <= 0.0 or amount <= 0.0:
		return
	_health = maxf(_health - amount, 0.0)
	_update_label()
	_material.albedo_color = FLASH_COLOR
	_flash_timer = FLASH_TIME
	set_process(true)
	if _health <= 0.0:
		_destroy.call_deferred()  # Diferido: no cambiar la física durante el raycast.


func get_health() -> float:
	return _health


func _destroy() -> void:
	visible = false
	freeze = true
	_collision_shape.disabled = true
	get_tree().create_timer(respawn_time).timeout.connect(_respawn)


func _respawn() -> void:
	global_transform = _spawn_transform
	linear_velocity = Vector3.ZERO
	angular_velocity = Vector3.ZERO
	_collision_shape.disabled = false
	freeze = false
	visible = true
	_material.albedo_color = _base_color
	_reset_health()


func _reset_health() -> void:
	_health = max_health
	_update_label()


func _update_label() -> void:
	_health_label.text = "%d" % ceili(_health)
