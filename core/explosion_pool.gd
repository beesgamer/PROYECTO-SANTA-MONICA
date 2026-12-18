class_name ExplosionPool
extends Node3D
## Explosiones de vehículos (EventBus.vehicle_exploded) con un pool fijo: POOL_SIZE
## efectos creados en _ready() y reutilizados en ronda.
##
## Solo es visual. El daño lo aplica VehicleHealth y la cámara la sacuden Player o
## SedanBase. Nodo del nivel (no es un Autoload); sin él no se ven las explosiones,
## pero todo lo demás funciona.
##
## Cada efecto (creado por código): Fireball (MeshInstance3D), Flash (OmniLight3D sin
## sombras), FireBurst y SmokeBurst (CPUParticles3D).

const POOL_SIZE: int = 3
const DURATION: float = 0.45
const FLASH_TIME: float = 0.25
const FIREBALL_RADIUS: float = 2.6
const FLASH_ENERGY: float = 5.0
const FIREBALL_COLOR: Color = Color(1.0, 0.62, 0.18, 0.85)
const FIRE_COLOR: Color = Color(1.0, 0.5, 0.12, 0.95)
const SMOKE_COLOR: Color = Color(0.13, 0.12, 0.12, 0.75)

var _fireballs: Array[MeshInstance3D] = []
var _flashes: Array[OmniLight3D] = []
var _fires: Array[CPUParticles3D] = []
var _smokes: Array[CPUParticles3D] = []
var _timers: PackedFloat32Array = PackedFloat32Array()
var _next: int = 0


func _ready() -> void:
	var sphere: SphereMesh = SphereMesh.new()
	sphere.radius = FIREBALL_RADIUS
	sphere.height = FIREBALL_RADIUS * 2.0
	sphere.radial_segments = 16
	sphere.rings = 8
	sphere.material = MaterialLibrary.get_flash(FIREBALL_COLOR)
	for index: int in POOL_SIZE:
		var fireball: MeshInstance3D = MeshInstance3D.new()
		fireball.name = "Fireball%d" % index
		fireball.mesh = sphere
		fireball.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		fireball.visible = false
		add_child(fireball)
		_fireballs.append(fireball)

		var flash: OmniLight3D = OmniLight3D.new()
		flash.name = "Flash%d" % index
		flash.light_color = FIRE_COLOR
		flash.omni_range = 14.0
		flash.visible = false
		add_child(flash)
		_flashes.append(flash)

		_fires.append(_create_burst("FireBurst%d" % index, FIRE_COLOR, 0.6, 8.0, 1.6))
		_smokes.append(_create_burst("SmokeBurst%d" % index, SMOKE_COLOR, 1.8, 3.5, 2.6))
		_timers.append(0.0)
	set_process(false)
	EventBus.vehicle_exploded.connect(_on_vehicle_exploded)
	ArtUtils.set_dynamic_gi(self)


func _process(delta: float) -> void:
	var is_active: bool = false
	for index: int in POOL_SIZE:
		if _timers[index] <= 0.0:
			continue
		_timers[index] -= delta
		var elapsed: float = DURATION - _timers[index]
		_flashes[index].visible = elapsed < FLASH_TIME
		_flashes[index].light_energy = FLASH_ENERGY * maxf(1.0 - elapsed / FLASH_TIME, 0.0)
		_fireballs[index].visible = _timers[index] > 0.0
		# Crece de golpe y se consume.
		_fireballs[index].scale = Vector3.ONE * maxf(sin(PI * sqrt(clampf(elapsed / DURATION, 0.0, 1.0))), 0.01)
		is_active = is_active or _timers[index] > 0.0
	set_process(is_active)


func _on_vehicle_exploded(_vehicle: Node3D, center: Vector3) -> void:
	var index: int = _next
	_next = (_next + 1) % POOL_SIZE
	_timers[index] = DURATION
	for effect: Node3D in [_fireballs[index], _flashes[index], _fires[index], _smokes[index]]:
		effect.global_position = center
	_fireballs[index].scale = Vector3.ONE * 0.01
	_fires[index].restart()
	_smokes[index].restart()
	set_process(true)


func _create_burst(node_name: String, color: Color, lifetime: float, speed: float, size: float) -> CPUParticles3D:
	var burst: CPUParticles3D = CPUParticles3D.new()
	burst.name = node_name
	burst.emitting = false
	burst.one_shot = true
	burst.explosiveness = 0.95
	burst.amount = 14
	burst.lifetime = lifetime
	burst.local_coords = false
	burst.mesh = MaterialLibrary.get_dust_mesh()
	burst.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	burst.emission_shape = CPUParticles3D.EMISSION_SHAPE_SPHERE
	burst.emission_sphere_radius = 0.8
	burst.direction = Vector3.UP
	burst.spread = 75.0
	burst.gravity = Vector3(0.0, 1.0, 0.0)
	burst.damping_min = speed * 0.6
	burst.damping_max = speed
	burst.initial_velocity_min = speed * 0.5
	burst.initial_velocity_max = speed
	burst.scale_amount_min = size
	burst.scale_amount_max = size * 1.8
	burst.color = color
	burst.color_ramp = MaterialLibrary.get_fade_ramp()
	add_child(burst)
	return burst
