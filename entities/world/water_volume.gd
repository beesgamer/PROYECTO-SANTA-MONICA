class_name WaterVolume
extends Area3D
## Agua de una fuente o estanque en la que se puede meter el jugador (cilindro bajo la superficie).
## La crea tools/post_import_follaje.gd en cada .glb con agua (a partir de la superficie de agua
## más baja), así que no se coloca a mano.
## - Avisa con EventBus.player_water_changed (el jugador frena) a cuerpos del grupo "player".
## - Salpicaduras: gotas y rocío propios (sin crear nodos después), que se disparan al
##   entrar y, mientras el jugador se mueve dentro, cada cierto tiempo en sus pies.

## Grupo en el que SoundDirector busca las fuentes.
const GROUP: StringName = &"water_volumes"

static var _drop: SphereMesh

@export var radius: float = 2.0
@export var depth: float = 0.6
## Altura local de la superficie del agua (el área va de surface_y - depth a surface_y + 0.3).
@export var surface_y: float = 0.5

var _player: Node3D
var _splash: CPUParticles3D
var _mist: CPUParticles3D
var _last_position: Vector3
var _splash_timer: float = 0.0


func _ready() -> void:
	add_to_group(GROUP)
	collision_layer = 0
	collision_mask = PhysicsLayers.WORLD
	monitorable = false
	var shape: CylinderShape3D = CylinderShape3D.new()
	shape.radius = radius
	shape.height = depth + 0.3
	var collision: CollisionShape3D = CollisionShape3D.new()
	collision.shape = shape
	collision.position = Vector3(0.0, surface_y - depth + shape.height * 0.5, 0.0)
	add_child(collision)
	_splash = _make_splash()
	add_child(_splash)
	body_entered.connect(_on_body_entered)
	body_exited.connect(_on_body_exited)
	set_physics_process(false)


func _physics_process(delta: float) -> void:
	if _player == null:
		set_physics_process(false)
		return
	var moved: float = _player.global_position.distance_to(_last_position)
	_last_position = _player.global_position
	_splash_timer -= delta
	if moved > delta * 1.5 and _splash_timer <= 0.0:
		_splash_at(_player.global_position, 0.5)
		_splash_timer = 0.35


func _on_body_entered(body: Node3D) -> void:
	if not body.is_in_group(&"player"):
		return
	_player = body
	_last_position = body.global_position
	_splash_at(body.global_position, 1.0)
	set_physics_process(true)
	EventBus.player_water_changed.emit(true, global_position.y + surface_y)


func _on_body_exited(body: Node3D) -> void:
	if body != _player:
		return
	_player = null
	set_physics_process(false)
	EventBus.player_water_changed.emit(false, global_position.y + surface_y)


func _splash_at(where: Vector3, strength: float) -> void:
	_splash.global_position = Vector3(where.x, global_position.y + surface_y, where.z)
	_splash.initial_velocity_min = 1.0 * strength
	_splash.initial_velocity_max = 3.4 * strength
	_mist.initial_velocity_min = 0.3 * strength
	_mist.initial_velocity_max = 1.3 * strength
	_mist.scale_amount_min = 0.4 * strength
	_mist.scale_amount_max = 0.9 * strength
	_splash.restart()
	_mist.restart()


## Corona de gotas alargadas más una nube fina de rocío.
func _make_splash() -> CPUParticles3D:
	var drops: CPUParticles3D = ParticleLibrary.create("Splash", _get_drop(), 60, 0.75, true)
	drops.top_level = true
	drops.explosiveness = 0.9
	drops.particle_flag_align_y = true
	drops.emission_shape = CPUParticles3D.EMISSION_SHAPE_RING
	drops.emission_ring_axis = Vector3.UP
	drops.emission_ring_radius = 0.25
	drops.emission_ring_inner_radius = 0.1
	drops.emission_ring_height = 0.02
	drops.direction = Vector3.UP
	drops.spread = 38.0
	drops.gravity = Vector3(0.0, -9.8, 0.0)
	drops.scale_amount_min = 0.4
	drops.scale_amount_max = 1.2

	_mist = ParticleLibrary.create_smoke("Mist", ParticleLibrary.DUST, 4, 0.7, true)
	_mist.spread = 40.0
	_mist.gravity = Vector3(0.0, -1.5, 0.0)
	_mist.color = Color(0.9, 0.96, 1.0, 0.1)
	drops.add_child(_mist)
	return drops


static func _get_drop() -> SphereMesh:
	if _drop == null:
		var material: StandardMaterial3D = StandardMaterial3D.new()
		material.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		material.albedo_color = Color(0.82, 0.9, 0.95, 0.55)
		material.roughness = 0.1
		_drop = SphereMesh.new()
		_drop.radius = 0.006
		_drop.height = 0.05
		_drop.radial_segments = 6
		_drop.rings = 3
		_drop.material = material
	return _drop
