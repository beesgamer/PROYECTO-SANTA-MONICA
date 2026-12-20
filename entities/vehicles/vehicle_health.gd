class_name VehicleHealth
extends Node
## Salud y destrucción de un vehículo (SedanBase, TrafficCar y PoliceCar).
##
##   OK       → por debajo de smoke_threshold sale humo ligero del cofre.
##   CRITICAL → salud 0: fuego y parpadeo durante critical_time segundos.
##   WRECKED  → explota: expulsa y daña a quien conduce, daño radial en
##              explosion_radius y chasis ennegrecido e inservible hasta que el pool
##              lo recicle (restore()).
##
## Daño: balas con apply_bullet() y choques con apply_crash() (solo si superan
## crash_min_speed). is_player_fault indica si lo causó el jugador: destruir un
## vehículo así es un delito grave.
##
## Las paredes (StaticBody3D) protegen de la explosión. Otros vehículos alcanzados
## pueden entrar en estado crítico: hay reacciones en cadena, siempre con su espera.
##
## Nodo "VehicleHealth" de cada escena de vehículo. La raíz llama a setup() en
## _ready() y expone get_vehicle_health(). El efecto de la explosión lo muestra
## ExplosionPool al recibir EventBus.vehicle_exploded.
##
## Nodo creado por código dentro del arte del vehículo (no crear a mano):
##   DamageSmoke y Flames (CPUParticles3D): humo y llamas según el estado.

signal critical_reached(is_player_fault: bool)
signal wrecked()

enum State { OK, CRITICAL, WRECKED }

## Grupo con todos los vehículos del nivel (lo usa el minimapa).
const GROUP: StringName = &"vehicles"
const PLAYER_GROUP: StringName = &"player"
const SMOKE_COUNT: int = 18
const FLAME_COUNT: int = 9
## Las llamas nacen a ras del cofre: la tarjeta mide de 1 a 2 m y se sube la mitad.
const FLAME_LIFT: float = 0.45
## Segundos que sigue ardiendo el chasis después de explotar; luego solo humea.
const BURN_TIME: float = 40.0
const RUN_OVER_DAMAGE_PER_MPS: float = 0.12
const RUN_OVER_MIN_HEALTH: float = 20.0
const BLINK_INTERVAL_START: float = 0.25
const BLINK_INTERVAL_END: float = 0.07
const BLAST_MAX_RESULTS: int = 64
const BLAST_HEIGHT: float = 0.7
const BLAST_TARGET_HEIGHT: float = 0.8
## Velocidad (m/s) que da la explosión a un RigidBody3D pegado a ella.
const BLAST_PUSH_SPEED: float = 7.0

const STEAM_COLOR: Color = Color(0.85, 0.85, 0.87, 0.3)
const OIL_SMOKE_COLOR: Color = Color(0.2, 0.195, 0.19, 0.65)
const BURNING_SMOKE_COLOR: Color = Color(0.05, 0.048, 0.045, 0.9)
const EMBER_SMOKE_COLOR: Color = Color(0.22, 0.215, 0.21, 0.4)

@export var max_health: float = 100.0
@export var smoke_threshold: float = 50.0
## Las balas rebotan en la chapa: parte del daño del arma que llega al vehículo.
@export_range(0.0, 2.0) var bullet_damage_scale: float = 0.5
## Posición local del humo y el fuego: sobre el cofre.
@export var hood_offset: Vector3 = Vector3(0.0, 1.0, -1.5)

@export_group("Choques")
@export var crash_min_speed: float = 12.0
@export var crash_base_damage: float = 15.0
## Daño extra por cada m/s por encima de crash_min_speed.
@export var crash_damage_per_mps: float = 3.0

@export_group("Explosión")
@export var critical_time: float = 2.5
@export var explosion_radius: float = 7.0
## Daño en el centro; baja hasta 0 en el borde del radio.
@export var explosion_damage: float = 120.0
## Daño al jugador si sigue al volante cuando explota.
@export var driver_damage: float = 75.0

var health: float = 100.0

var _state: State = State.OK
var _vehicle: CollisionObject3D
var _art: VehicleArt
var _smoke: CPUParticles3D
var _flames: CPUParticles3D
var _burn_timer: float = 0.0
var _critical_timer: float = 0.0
var _blink_timer: float = 0.0
var _is_blink_on: bool = false
var _is_player_fault: bool = false


## Salud de un cuerpo cualquiera, o null si no es un vehículo.
static func of(body: Object) -> VehicleHealth:
	if body == null or not body.has_method(&"get_vehicle_health"):
		return null
	return body.call(&"get_vehicle_health") as VehicleHealth


func _ready() -> void:
	set_physics_process(false)


## Lo llama la raíz del vehículo en su _ready(), con su arte ya listo.
func setup(vehicle: CollisionObject3D, art: VehicleArt) -> void:
	_vehicle = vehicle
	_art = art
	_vehicle.add_to_group(GROUP)
	_build_particles()
	restore()


func _physics_process(delta: float) -> void:
	if _state == State.WRECKED:
		_burn_timer -= delta
		if _burn_timer <= 0.0:
			set_physics_process(false)
			_set_flames(0.0)
			_set_smoke(EMBER_SMOKE_COLOR, 0.9, 1.3)
		return
	_critical_timer -= delta
	if _critical_timer <= 0.0:
		_explode()
		return
	_blink_timer -= delta
	if _blink_timer <= 0.0:
		_blink_timer = lerpf(BLINK_INTERVAL_END, BLINK_INTERVAL_START, _critical_timer / critical_time)
		_is_blink_on = not _is_blink_on
		_art.set_alert(_is_blink_on)


func apply_bullet(amount: float, is_player_fault: bool) -> void:
	apply_damage(amount * bullet_damage_scale, is_player_fault)


func apply_crash(impact_speed: float, is_player_fault: bool) -> void:
	if impact_speed > crash_min_speed:
		apply_damage(crash_base_damage + (impact_speed - crash_min_speed) * crash_damage_per_mps, is_player_fault)


## Atropello: abolla un poco la chapa, mucho menos que un muro, y nunca llega a destruir el vehículo.
func apply_run_over(speed: float) -> void:
	apply_damage(minf(speed * RUN_OVER_DAMAGE_PER_MPS, health - RUN_OVER_MIN_HEALTH), false)


func apply_damage(amount: float, is_player_fault: bool) -> void:
	if amount <= 0.0 or _state != State.OK:
		return
	health = maxf(health - amount, 0.0)
	if health <= 0.0:
		_enter_critical(is_player_fault)
	else:
		_update_smoke()


## true si está a punto de explotar o ya explotó: nadie puede subir.
func is_disabled() -> bool:
	return _state != State.OK


func is_wrecked() -> bool:
	return _state == State.WRECKED


func get_state() -> State:
	return _state


## Como nuevo: lo llama el vehículo cuando el pool lo recicla.
func restore() -> void:
	health = max_health
	_state = State.OK
	_is_player_fault = false
	set_physics_process(false)
	_art.set_alert(false)
	_art.set_wrecked(false)
	_update_smoke()


## El coche robado aparece con el daño que tenía el original.
func copy_from(other: VehicleHealth) -> void:
	health = other.health
	_update_smoke()


func _enter_critical(is_player_fault: bool) -> void:
	_state = State.CRITICAL
	_is_player_fault = is_player_fault
	_critical_timer = critical_time
	_blink_timer = 0.0
	_is_blink_on = false
	_set_smoke(BURNING_SMOKE_COLOR, 1.8, 1.7)
	_set_flames(1.5)
	set_physics_process(true)
	critical_reached.emit(is_player_fault)


func _explode() -> void:
	_state = State.WRECKED
	_burn_timer = BURN_TIME  # _physics_process() apaga las llamas.
	_art.set_alert(false)
	_art.set_wrecked(true)
	_set_smoke(BURNING_SMOKE_COLOR, 1.7, 2.6)
	_set_flames(2.1)

	var sedan: SedanBase = _vehicle as SedanBase
	var had_player: bool = sedan != null and sedan.is_driven()
	var center: Vector3 = _vehicle.global_position + Vector3.UP * BLAST_HEIGHT
	wrecked.emit()
	EventBus.vehicle_exploded.emit(_vehicle, center)  # El jugador sale despedido aquí.
	if had_player:
		GameManager.take_damage(driver_damage)
	GameManager.ignores_offenses = not _is_player_fault
	_apply_blast(center, had_player)
	GameManager.ignores_offenses = false
	EventBus.pedestrian_panicked.emit(center)
	if _is_player_fault:
		EventBus.crime_committed.emit(EventBus.CRIME_SEVERITY_SERIOUS, center)


func _apply_blast(center: Vector3, skip_player: bool) -> void:
	var sphere: SphereShape3D = SphereShape3D.new()
	sphere.radius = explosion_radius
	var query: PhysicsShapeQueryParameters3D = PhysicsShapeQueryParameters3D.new()
	query.shape = sphere
	query.transform = Transform3D(Basis.IDENTITY, center)
	query.collision_mask = PhysicsLayers.HITTABLE
	var excluded: Array[RID] = [_vehicle.get_rid()]
	query.exclude = excluded
	var damaged: Array[CollisionObject3D] = []
	for hit: Dictionary in _vehicle.get_world_3d().direct_space_state.intersect_shape(query, BLAST_MAX_RESULTS):
		var body: CollisionObject3D = hit["collider"] as CollisionObject3D
		if body == null or (body is StaticBody3D and not body is AnimatableBody3D) or damaged.has(body):
			continue
		damaged.append(body)
		var strength: float = 1.0 - clampf(center.distance_to(body.global_position) / explosion_radius, 0.0, 1.0)
		if strength > 0.0 and not _is_shielded(center, body):
			_hit_body(body, center, strength, skip_player)


func _hit_body(body: CollisionObject3D, center: Vector3, strength: float, skip_player: bool) -> void:
	var amount: float = explosion_damage * strength
	var rigid: RigidBody3D = body as RigidBody3D
	if rigid != null:
		var push: Vector3 = (body.global_position - center).normalized() + Vector3.UP * 0.6
		rigid.apply_central_impulse(push * BLAST_PUSH_SPEED * strength * rigid.mass)
	var other: VehicleHealth = of(body)
	if other != null:
		other.apply_damage(amount, _is_player_fault)
	elif body.is_in_group(PLAYER_GROUP):
		if not skip_player:
			GameManager.take_damage(amount)
	elif body.has_method(&"take_damage_from"):
		body.call(&"take_damage_from", amount, center)
	elif body.has_method(&"take_damage"):
		body.call(&"take_damage", amount)


## true si hay una pared entre la explosión y el cuerpo.
func _is_shielded(center: Vector3, body: CollisionObject3D) -> bool:
	var ray: PhysicsRayQueryParameters3D = PhysicsRayQueryParameters3D.create(
		center, body.global_position + Vector3.UP * BLAST_TARGET_HEIGHT, PhysicsLayers.WORLD
	)
	var excluded: Array[RID] = [_vehicle.get_rid(), body.get_rid()]
	ray.exclude = excluded
	var hit: Dictionary = _vehicle.get_world_3d().direct_space_state.intersect_ray(ray)
	return not hit.is_empty() and hit["collider"] is StaticBody3D


# --- Humo y fuego ----------------------------------------------------------------

func _update_smoke() -> void:
	_set_flames(0.0)
	_flames.visible = false
	if health < smoke_threshold:
		# Vapor claro al principio; más denso y oscuro según empeora.
		var damage: float = 1.0 - health / smoke_threshold
		_set_smoke(STEAM_COLOR.lerp(OIL_SMOKE_COLOR, damage), 1.0, lerpf(0.9, 1.5, damage))
	else:
		_smoke.emitting = false
		_smoke.visible = false


func _set_smoke(color: Color, speed: float, size: float) -> void:
	_smoke.scale_amount_min = 0.8 * size
	_smoke.scale_amount_max = 1.5 * size
	_smoke.color = color
	_smoke.initial_velocity_min = speed * 0.7
	_smoke.initial_velocity_max = speed * 1.3
	_smoke.visible = true
	_smoke.emitting = true


## Llamas de `size` metros sobre el cofre (0 = apagadas).
func _set_flames(size: float) -> void:
	_flames.emitting = size > 0.0
	if size > 0.0:
		_flames.visible = true
		_flames.scale_amount_min = size * 0.7
		_flames.scale_amount_max = size * 1.2


func _build_particles() -> void:
	var hood: Vector3 = _vehicle.global_transform * hood_offset
	_smoke = ParticleLibrary.create_smoke("DamageSmoke", ParticleLibrary.SMOKE, SMOKE_COUNT, 2.6, false)
	_smoke.visible = false
	_smoke.visibility_range_end = 140.0
	_smoke.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
	_smoke.emission_box_extents = Vector3(0.45, 0.05, 0.3)
	_smoke.direction = Vector3.UP
	_smoke.spread = 12.0
	_smoke.gravity = Vector3(0.25, 0.55, 0.1)
	_art.attach(_smoke, hood)

	_flames = ParticleLibrary.create("Flames", ParticleLibrary.get_card(ParticleLibrary.FLAME), FLAME_COUNT, 0.9, false)
	_flames.visible = false
	_flames.visibility_range_end = 140.0
	_flames.local_coords = true
	_flames.anim_offset_max = 1.0
	_flames.angle_min = -10.0
	_flames.angle_max = 10.0
	_flames.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
	_flames.emission_box_extents = Vector3(0.5, 0.05, 0.4)
	_flames.direction = Vector3.UP
	_flames.spread = 8.0
	_flames.gravity = Vector3.ZERO
	_flames.initial_velocity_min = 0.2
	_flames.initial_velocity_max = 0.7
	_flames.color_ramp = ParticleLibrary.get_fade()
	_art.attach(_flames, hood + Vector3.UP * FLAME_LIFT)
