class_name ImpactEffects
extends Node3D
## Efectos de disparos y choques con pools fijos: fogonazo y humo del arma, polvo y esquirlas
## de los muros, chispas en la lámina, salpicadura en las personas y agujeros de bala.
##
## Lo crea ExplosionPool. Nadie lo llama: escucha EventBus.weapon_fired, bullet_hit y
## vehicle_crashed. Solo es visual.

enum Surface { WALL, GROUND, METAL, BODY }

const BURSTS: int = 8
const FLASHES: int = 4
const HOLES: int = 40
const FLASH_TIME: float = 0.045
const FLASH_LIGHT_ENERGY: float = 0.8
const HOLE_SIZE: Vector3 = Vector3(0.16, 0.4, 0.16)
## Más lejos que esto (m) de la cámara un impacto no se distingue.
const MAX_DISTANCE: float = 90.0
const WALL_DUST: Color = Color(0.78, 0.73, 0.66, 0.6)
const GROUND_DUST: Color = Color(0.5, 0.39, 0.27, 0.75)
const CRASH_DUST: Color = Color(0.6, 0.57, 0.52, 0.45)
const BLOOD: Color = Color(0.22, 0.012, 0.01, 0.75)
const GUN_SMOKE: Color = Color(0.75, 0.75, 0.77, 0.28)
const CHIP_COLOR: Color = Color(0.55, 0.5, 0.44)
## Choque a esta velocidad (m/s) = todas las chispas.
const FULL_CRASH_SPEED: float = 18.0

var _dust: Array[CPUParticles3D] = []
var _chips: Array[CPUParticles3D] = []
var _sparks: Array[CPUParticles3D] = []
var _gun_smoke: Array[CPUParticles3D] = []
var _flashes: Array[MeshInstance3D] = []
var _flash_timers: PackedFloat32Array = PackedFloat32Array()
var _holes: Array[Decal] = []
var _flash_light: OmniLight3D
var _crash_sparks: CPUParticles3D
var _crash_dust: CPUParticles3D
var _next_burst: int = 0
var _next_spark: int = 0
var _next_flash: int = 0
var _next_hole: int = 0
var _rng: RandomNumberGenerator = RandomNumberGenerator.new()


func _ready() -> void:
	for index: int in BURSTS:
		var dust: CPUParticles3D = ParticleLibrary.create_smoke("Dust%d" % index, ParticleLibrary.DUST, 5, 1.1, true)
		dust.spread = 28.0
		dust.gravity = Vector3(0.0, -0.4, 0.0)
		dust.initial_velocity_min = 0.6
		dust.initial_velocity_max = 2.6
		dust.damping_min = 2.0
		dust.damping_max = 3.5
		_dust.append(_add(dust))
		var chips: CPUParticles3D = ParticleLibrary.create_chips("Chips%d" % index, 9, 0.028, 4.5)
		chips.color = CHIP_COLOR
		_chips.append(_add(chips))
		_sparks.append(_add(ParticleLibrary.create_sparks("Sparks%d" % index, 12, 0.45, 7.0)))

	var flash_mesh: QuadMesh = ParticleLibrary.get_card(ParticleLibrary.MUZZLE_FLASH)
	_flash_timers.resize(FLASHES)
	for index: int in FLASHES:
		var flash: MeshInstance3D = MeshInstance3D.new()
		flash.name = "MuzzleFlash%d" % index
		flash.mesh = flash_mesh
		flash.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		flash.visible = false
		add_child(flash)
		_flashes.append(flash)
		_flash_timers[index] = 0.0
		var smoke: CPUParticles3D = ParticleLibrary.create_smoke("GunSmoke%d" % index, ParticleLibrary.SMOKE, 3, 0.9, true)
		smoke.spread = 10.0
		smoke.gravity = Vector3(0.0, 0.5, 0.0)
		smoke.initial_velocity_min = 0.4
		smoke.initial_velocity_max = 1.8
		smoke.damping_min = 1.5
		smoke.damping_max = 3.0
		smoke.scale_amount_min = 0.25
		smoke.scale_amount_max = 0.5
		smoke.color = GUN_SMOKE
		_gun_smoke.append(_add(smoke))

	_flash_light = OmniLight3D.new()
	_flash_light.name = "MuzzleLight"
	_flash_light.light_color = Color(1.0, 0.72, 0.38)
	_flash_light.light_energy = FLASH_LIGHT_ENERGY
	_flash_light.omni_range = 5.5
	_flash_light.visible = false
	add_child(_flash_light)

	for index: int in HOLES:
		var hole: Decal = ParticleLibrary.create_decal("Hole%02d" % index, ParticleLibrary.BULLET_HOLE, HOLE_SIZE, 40.0)
		add_child(hole)
		_holes.append(hole)

	_crash_sparks = _add(ParticleLibrary.create_sparks("CrashSparks", 36, 0.7, 10.0))
	_crash_sparks.spread = 75.0
	_crash_dust = _add(ParticleLibrary.create_smoke("CrashDust", ParticleLibrary.DUST, 6, 1.5, true))
	_crash_dust.emission_shape = CPUParticles3D.EMISSION_SHAPE_SPHERE
	_crash_dust.emission_sphere_radius = 0.4
	_crash_dust.spread = 70.0
	_crash_dust.gravity = Vector3(0.0, 0.2, 0.0)
	_crash_dust.initial_velocity_min = 0.5
	_crash_dust.initial_velocity_max = 2.0
	_crash_dust.damping_min = 1.0
	_crash_dust.damping_max = 2.0
	_crash_dust.scale_amount_min = 1.2
	_crash_dust.scale_amount_max = 2.2
	_crash_dust.color = CRASH_DUST

	set_process(false)
	EventBus.weapon_fired.connect(_on_weapon_fired)
	EventBus.bullet_hit.connect(_on_bullet_hit)
	EventBus.vehicle_crashed.connect(_on_vehicle_crashed)


func _process(delta: float) -> void:
	var is_active: bool = false
	for index: int in FLASHES:
		if _flash_timers[index] > 0.0:
			_flash_timers[index] -= delta
			_flashes[index].visible = _flash_timers[index] > 0.0
			is_active = is_active or _flashes[index].visible
	_flash_light.visible = is_active
	set_process(is_active)


func _add(particles: CPUParticles3D) -> CPUParticles3D:
	add_child(particles)
	return particles


func _is_near(point: Vector3) -> bool:
	var camera: Camera3D = get_viewport().get_camera_3d()
	return camera != null and camera.global_position.distance_squared_to(point) < MAX_DISTANCE * MAX_DISTANCE


func _on_weapon_fired(_shooter: Node3D, _weapon_id: StringName, origin: Vector3, direction: Vector3) -> void:
	if not _is_near(origin):
		return
	var index: int = _next_flash
	_next_flash = (_next_flash + 1) % FLASHES
	var flash: MeshInstance3D = _flashes[index]
	flash.global_position = origin + direction * 0.08
	flash.scale = Vector3.ONE * _rng.randf_range(0.28, 0.46)
	flash.set_instance_shader_parameter(&"giro", _rng.randf() * TAU)
	flash.visible = true
	_flash_timers[index] = FLASH_TIME
	_flash_light.global_position = origin + direction * 0.3
	_flash_light.visible = true
	var smoke: CPUParticles3D = _gun_smoke[index]
	smoke.global_position = origin + direction * 0.12
	smoke.direction = direction
	smoke.restart()
	set_process(true)


func _on_bullet_hit(collider: Node3D, point: Vector3, normal: Vector3) -> void:
	if not _is_near(point):
		return
	var surface: Surface = _get_surface(collider)
	if surface == Surface.METAL:
		_play_sparks(point, normal)
		return
	var dust: CPUParticles3D = _dust[_next_burst]
	dust.global_position = point + normal * 0.04
	dust.direction = (normal + Vector3.UP * 0.35).normalized()
	match surface:
		Surface.BODY:
			_set_dust(dust, BLOOD, 0.12, 0.3)
		Surface.GROUND:
			_set_dust(dust, GROUND_DUST, 0.35, 0.8)
		_:
			_set_dust(dust, WALL_DUST, 0.3, 0.65)
	dust.restart()
	if surface != Surface.BODY:
		var chips: CPUParticles3D = _chips[_next_burst]
		chips.global_position = point + normal * 0.03
		chips.direction = (normal + Vector3.UP * 0.4).normalized()
		chips.restart()
		if surface == Surface.WALL and collider is StaticBody3D:
			_place_hole(point, normal)
	_next_burst = (_next_burst + 1) % BURSTS


func _on_vehicle_crashed(_vehicle: Node3D, point: Vector3, impact_speed: float) -> void:
	if not _is_near(point):
		return
	var strength: float = clampf(impact_speed / FULL_CRASH_SPEED, 0.25, 1.0)
	_crash_sparks.global_position = point
	_crash_sparks.initial_velocity_max = 10.0 * strength
	_crash_sparks.restart()
	_crash_dust.global_position = point
	_crash_dust.color = Color(CRASH_DUST, CRASH_DUST.a * strength)
	_crash_dust.restart()


func _get_surface(collider: Node3D) -> Surface:
	if collider == null:
		return Surface.WALL
	if VehicleHealth.of(collider) != null:
		return Surface.METAL
	if collider is PhysicalBone3D or collider.has_method(&"take_damage_from"):
		return Surface.BODY
	return Surface.GROUND if collider.name.contains("Tierra") else Surface.WALL


func _set_dust(dust: CPUParticles3D, color: Color, size_min: float, size_max: float) -> void:
	dust.color = color
	dust.scale_amount_min = size_min
	dust.scale_amount_max = size_max


func _play_sparks(point: Vector3, normal: Vector3) -> void:
	var sparks: CPUParticles3D = _sparks[_next_spark]
	_next_spark = (_next_spark + 1) % BURSTS
	sparks.global_position = point + normal * 0.02
	sparks.direction = normal
	sparks.restart()


func _place_hole(point: Vector3, normal: Vector3) -> void:
	var hole: Decal = _holes[_next_hole]
	_next_hole = (_next_hole + 1) % HOLES
	var facing: Basis = Basis(Quaternion(Vector3.UP, normal)) if normal.y > -0.999 else Basis(Vector3.RIGHT, PI)
	hole.global_transform = Transform3D(facing * Basis(Vector3.UP, _rng.randf() * TAU), point)
	hole.visible = true
