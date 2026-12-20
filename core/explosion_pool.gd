class_name ExplosionPool
extends Node3D
## Explosiones de vehículos (EventBus.vehicle_exploded) con un pool fijo: POOL_SIZE
## efectos creados en _ready() y reutilizados en ronda.
##
## Solo es visual. El daño lo aplica VehicleHealth y la cámara la sacuden Player o
## SedanBase. Nodo del nivel (no es un Autoload); sin él no se ven las explosiones,
## pero todo lo demás funciona. También crea ImpactEffects (disparos y choques).
##
## Cada explosión (clase interna Blast) es una bola de fuego simulada, una columna de humo
## negro, el polvo que barre el suelo, chispas, pedazos de lámina, un destello (OmniLight3D
## sin sombras) y la quemadura que queda en el piso (Decal).

const POOL_SIZE: int = 3
const FLASH_TIME: float = 0.5
const FLASH_ENERGY: float = 9.0
const SCORCH_SIZE: Vector3 = Vector3(6.5, 1.2, 6.5)
const FIRE_LIGHT_COLOR: Color = Color(1.0, 0.56, 0.2)
const SMOKE_COLOR: Color = Color(0.11, 0.105, 0.1, 0.9)
const DUST_COLOR: Color = Color(0.62, 0.55, 0.46, 0.5)
const DEBRIS_COLOR: Color = Color(0.05, 0.048, 0.045)

var _blasts: Array[Blast] = []
var _next: int = 0


func _ready() -> void:
	for index: int in POOL_SIZE:
		var blast: Blast = Blast.new()
		blast.name = "Blast%d" % index
		add_child(blast)
		_blasts.append(blast)
	var impacts: ImpactEffects = ImpactEffects.new()
	impacts.name = "ImpactEffects"
	add_child(impacts)
	set_process(false)
	EventBus.vehicle_exploded.connect(_on_vehicle_exploded)
	ArtUtils.set_dynamic_gi(self)


func _process(delta: float) -> void:
	var is_active: bool = false
	for blast: Blast in _blasts:
		is_active = blast.fade_flash(delta) or is_active
	set_process(is_active)


func _on_vehicle_exploded(_vehicle: Node3D, center: Vector3) -> void:
	_blasts[_next].play(center)
	_next = (_next + 1) % POOL_SIZE
	set_process(true)


class Blast:
	extends Node3D

	var _bursts: Array[CPUParticles3D] = []
	var _flash: OmniLight3D
	var _scorch: Decal
	var _timer: float = 0.0

	func _ready() -> void:
		var smoke: CPUParticles3D = ParticleLibrary.create_smoke("Smoke", ParticleLibrary.PUFF, 11, 6.0, true)
		smoke.explosiveness = 0.7
		smoke.emission_shape = CPUParticles3D.EMISSION_SHAPE_SPHERE
		smoke.emission_sphere_radius = 0.9
		_set_motion(smoke, 22.0, Vector2(0.8, 4.2), Vector2(0.8, 1.6), Vector2(4.5, 8.0))
		smoke.gravity = Vector3(0.2, 0.35, 0.08)
		smoke.color = SMOKE_COLOR
		_add(smoke)

		var dust: CPUParticles3D = ParticleLibrary.create_smoke("GroundDust", ParticleLibrary.DUST, 10, 1.8, true)
		dust.position = Vector3(0.0, -0.4, 0.0)
		dust.direction = Vector3.RIGHT
		dust.flatness = 1.0
		_set_motion(dust, 180.0, Vector2(5.0, 11.0), Vector2(6.0, 8.0), Vector2(1.8, 3.4))
		dust.gravity = Vector3(0.0, 0.3, 0.0)
		dust.color = DUST_COLOR
		_add(dust)

		var fire: CPUParticles3D = ParticleLibrary.create("Fireball", ParticleLibrary.get_card(ParticleLibrary.EXPLOSION), 2, 1.7, true)
		fire.position = Vector3(0.0, 1.1, 0.0)
		fire.explosiveness = 0.94
		fire.angle_min = -40.0
		fire.angle_max = 40.0
		fire.emission_shape = CPUParticles3D.EMISSION_SHAPE_SPHERE
		fire.emission_sphere_radius = 0.9
		fire.direction = Vector3.UP
		_set_motion(fire, 25.0, Vector2(0.6, 2.2), Vector2(0.5, 1.0), Vector2(6.0, 9.0))
		fire.gravity = Vector3(0.0, 0.8, 0.0)
		_add(fire)

		var sparks: CPUParticles3D = ParticleLibrary.create_sparks("Sparks", 48, 1.5, 17.0)
		sparks.direction = Vector3.UP
		sparks.spread = 80.0
		_add(sparks)

		var debris: CPUParticles3D = ParticleLibrary.create_chips("Debris", 16, 0.16, 13.0)
		debris.direction = Vector3.UP
		debris.spread = 65.0
		debris.lifetime = 2.2
		debris.color = DEBRIS_COLOR
		_add(debris)

		_flash = OmniLight3D.new()
		_flash.name = "Flash"
		_flash.light_color = FIRE_LIGHT_COLOR
		_flash.omni_range = 20.0
		_flash.position = Vector3(0.0, 1.5, 0.0)
		_flash.visible = false
		add_child(_flash)

		_scorch = ParticleLibrary.create_decal("Scorch", ParticleLibrary.SCORCH, SCORCH_SIZE, 90.0)
		_scorch.top_level = true
		add_child(_scorch)

	func play(center: Vector3) -> void:
		global_position = center
		for burst: CPUParticles3D in _bursts:
			burst.restart()
		_timer = FLASH_TIME
		_flash.light_energy = FLASH_ENERGY
		_flash.visible = true
		_scorch.global_position = center
		_scorch.visible = GroundProbe.settle(_scorch, randf() * TAU)

	## Apaga el destello poco a poco. false al terminar.
	func fade_flash(delta: float) -> bool:
		if _timer <= 0.0:
			return false
		_timer -= delta
		_flash.light_energy = FLASH_ENERGY * pow(maxf(_timer / FLASH_TIME, 0.0), 1.6)
		_flash.visible = _timer > 0.0
		return _timer > 0.0

	func _add(burst: CPUParticles3D) -> void:
		add_child(burst)
		_bursts.append(burst)

	func _set_motion(burst: CPUParticles3D, spread: float, speed: Vector2, damping: Vector2, size: Vector2) -> void:
		burst.direction = Vector3.UP if burst.flatness == 0.0 else burst.direction
		burst.spread = spread
		burst.initial_velocity_min = speed.x
		burst.initial_velocity_max = speed.y
		burst.damping_min = damping.x
		burst.damping_max = damping.y
		burst.scale_amount_min = size.x
		burst.scale_amount_max = size.y
