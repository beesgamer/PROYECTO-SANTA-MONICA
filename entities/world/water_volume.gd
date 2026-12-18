class_name WaterVolume
extends Area3D
## Agua de una fuente o estanque en la que se puede meter el jugador (cilindro bajo la superficie).
## La crea tools/post_import_follaje.gd en cada .glb con agua (a partir de la superficie de agua
## más baja), así que no se coloca a mano.
## - Avisa con EventBus.player_water_changed (el jugador frena) a cuerpos del grupo "player".
## - Salpicaduras: un único GPUParticles3D propio (sin crear nodos después), que se dispara al
##   entrar y, mientras el jugador se mueve dentro, cada cierto tiempo en sus pies.

## Grupo en el que SoundDirector busca las fuentes.
const GROUP: StringName = &"water_volumes"

@export var radius: float = 2.0
@export var depth: float = 0.6
## Altura local de la superficie del agua (el área va de surface_y - depth a surface_y + 0.3).
@export var surface_y: float = 0.5

var _player: Node3D
var _splash: GPUParticles3D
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
	_splash.amount_ratio = strength
	_splash.restart()


func _make_splash() -> GPUParticles3D:
	var particles: GPUParticles3D = GPUParticles3D.new()
	particles.name = "Splash"
	particles.top_level = true
	particles.emitting = false
	particles.one_shot = true
	particles.explosiveness = 0.9
	particles.amount = 24
	particles.lifetime = 0.7
	particles.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var process: ParticleProcessMaterial = ParticleProcessMaterial.new()
	process.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_RING
	process.emission_ring_axis = Vector3.UP
	process.emission_ring_radius = 0.25
	process.emission_ring_inner_radius = 0.1
	process.emission_ring_height = 0.02
	process.direction = Vector3.UP
	process.spread = 35.0
	process.initial_velocity_min = 1.2
	process.initial_velocity_max = 2.6
	process.gravity = Vector3(0.0, -9.8, 0.0)
	process.scale_min = 0.5
	process.scale_max = 1.0
	particles.process_material = process
	var drop: QuadMesh = QuadMesh.new()
	drop.size = Vector2(0.05, 0.05)
	var material: StandardMaterial3D = StandardMaterial3D.new()
	material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	material.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	material.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
	material.albedo_color = Color(0.85, 0.93, 1.0, 0.55)
	drop.material = material
	particles.draw_pass_1 = drop
	particles.visibility_aabb = AABB(Vector3(-1.5, -0.5, -1.5), Vector3(3.0, 2.0, 3.0))
	return particles
