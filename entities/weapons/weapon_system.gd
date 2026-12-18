class_name WeaponSystem
extends Node3D
## Sistema de armas modular del jugador (Sprints 3 y 4).
##
## Armas: Puño (cuerpo a cuerpo) → Pistola 9mm (semiautomática) → Subfusil SMG
## (automática).
## Puño: cada toque de DISPARAR lanza un golpe con una consulta de esfera
## (sin nodos) hasta melee_range metros por delante de la cámara. No gasta balas
## ni emite crime_committed por disparo.
## Disparo hitscan: un RayCast3D (creado una vez) desde el centro de la cámara,
## con dispersión que crece al disparar (bloom) y retroceso de cámara (señal
## `recoil_kicked`, la aplica el jugador). Lo alcanzado recibe
## take_damage_from(daño, posición_del_tirador) o, si no lo tiene,
## take_damage(daño); los RigidBody3D reciben además un impulso.
##
## Efectos: pool FIJO de POOL_SIZE trazadoras + impactos creados en _ready() y
## reutilizados en ronda (cero instantiate()/queue_free() por bala). Solo procesa
## mientras haya efectos visibles.
##
## Entrada: EventBus.action_fire_pressed / released, action_aim_changed (botón
## APUNTAR o clic derecho; solo con arma de fuego), action_reload_pressed,
## action_weapon_selected (rueda de armas) y weapon_wheel_toggled (suelta el
## gatillo al abrir la rueda).
## Las teclas y botones los traduce InputManager. Se desactiva al subir a un vehículo.
##
## Emite: weapon_changed, ammo_updated, weapon_fired y crime_committed.
##
## Referencias (@export, asignadas en res://entities/player/player.tscn):
##   shooter  → el CharacterBody3D del jugador (excluido del rayo)
##   camera   → Camera3D del jugador (origen y dirección del disparo)
##   muzzle   → Marker3D en la boca del arma (inicio de la trazadora)
##   gun_mesh → MeshInstance3D del arma en la mano (se oculta desarmado)
##
## Nodos creados en tiempo de ejecución (no crear a mano): HitRay (RayCast3D),
## MuzzleFlash y POOL_SIZE pares Tracer/Impact (MeshInstance3D, top_level).

signal recoil_kicked(pitch_radians: float, yaw_radians: float)

enum WeaponId { UNARMED, PISTOL, SMG }

const POOL_SIZE: int = 20
const TRACER_LIFETIME: float = 0.05
const IMPACT_LIFETIME: float = 0.3
const MUZZLE_FLASH_LIFETIME: float = 0.04
## Segundos que el jugador sigue en postura de apuntado tras el último disparo.
const AIM_HOLD_TIME: float = 1.2
## Segundos que el jugador mira hacia la cámara tras lanzar un golpe.
const MELEE_FACE_TIME: float = 0.35
## Radio de la esfera de golpe y altura (m) de su centro sobre los pies.
const MELEE_HIT_RADIUS: float = 0.6
const MELEE_HIT_HEIGHT: float = 1.1
const MELEE_MAX_TARGETS: int = 4
## Segundos mínimos entre dos crime_committed (evita inundar el bus con ráfagas).
const CRIME_COOLDOWN: float = 1.0
const CRIME_SEVERITY_GUNFIRE: int = 1
const IMPACT_NORMAL_OFFSET: float = 0.02

## Munición inicial en reserva de cada arma de fuego.
@export var pistol_starting_reserve: int = 60
@export var smg_starting_reserve: int = 90

@export var shooter: CollisionObject3D
@export var camera: Camera3D
@export var muzzle: Node3D
@export var gun_mesh: MeshInstance3D

var _weapons: Array[WeaponData] = []
var _clip: PackedInt32Array = PackedInt32Array()
var _reserve: PackedInt32Array = PackedInt32Array()
var _current: int = WeaponId.UNARMED

var _is_enabled: bool = true
var _trigger_held: bool = false
var _aim_held: bool = false
var _shot_this_press: bool = false
var _fire_cooldown: float = 0.0
var _reload_timer: float = 0.0
var _spread_degrees: float = 0.0
var _aim_timer: float = 0.0
var _melee_face_timer: float = 0.0
var _crime_timer: float = 0.0

var _ray: RayCast3D
var _muzzle_flash: MeshInstance3D
var _muzzle_flash_timer: float = 0.0
var _tracers: Array[MeshInstance3D] = []
var _impacts: Array[MeshInstance3D] = []
var _tracer_timers: PackedFloat32Array = PackedFloat32Array()
var _impact_timers: PackedFloat32Array = PackedFloat32Array()
var _next_fx: int = 0
var _active_fx: int = 0
var _rng: RandomNumberGenerator = RandomNumberGenerator.new()
var _melee_query: PhysicsShapeQueryParameters3D


func _ready() -> void:
	for slot: int in WeaponId.size():
		_weapons.append(WeaponData.create(slot))
	_clip.resize(_weapons.size())
	_reserve.resize(_weapons.size())
	for index: int in _weapons.size():
		_clip[index] = _weapons[index].clip_size
	_reserve[WeaponId.PISTOL] = pistol_starting_reserve
	_reserve[WeaponId.SMG] = smg_starting_reserve

	_build_ray()
	_build_melee_query()
	_build_effect_pool()
	set_process(false)

	EventBus.action_fire_pressed.connect(_on_fire_pressed)
	EventBus.action_fire_released.connect(_on_fire_released)
	EventBus.action_aim_changed.connect(_on_aim_changed)
	EventBus.action_reload_pressed.connect(_on_reload_pressed)
	EventBus.action_weapon_selected.connect(_on_weapon_selected)
	EventBus.weapon_wheel_toggled.connect(_on_weapon_wheel_toggled)
	EventBus.player_entered_vehicle.connect(_on_player_entered_vehicle)
	EventBus.player_exited_vehicle.connect(_on_player_exited_vehicle)

	_update_gun_mesh()
	# Diferido: el HUD se crea después que el jugador y debe recibir el estado inicial.
	_emit_weapon_changed.call_deferred()


func _physics_process(delta: float) -> void:
	_fire_cooldown = maxf(_fire_cooldown - delta, 0.0)
	_aim_timer = maxf(_aim_timer - delta, 0.0)
	_melee_face_timer = maxf(_melee_face_timer - delta, 0.0)
	_crime_timer = maxf(_crime_timer - delta, 0.0)
	var weapon: WeaponData = _weapons[_current]
	_spread_degrees = move_toward(_spread_degrees, weapon.base_spread_degrees, weapon.spread_recovery * delta)

	if _reload_timer > 0.0:
		_reload_timer -= delta
		if _reload_timer <= 0.0:
			_finish_reload()
		return

	if not _is_enabled or not _trigger_held:
		return
	if weapon.is_melee():
		if _fire_cooldown <= 0.0 and not _shot_this_press:
			_punch(weapon)
		return
	if not weapon.is_firearm():
		return
	_aim_timer = AIM_HOLD_TIME
	if _fire_cooldown > 0.0 or (not weapon.automatic and _shot_this_press):
		return
	if _clip[_current] <= 0:
		if not _shot_this_press and not is_reloading():
			_shot_this_press = true
			EventBus.weapon_dry_fired.emit(muzzle.global_position)
		_start_reload()  # Recarga automática al apretar el gatillo sin balas.
		return
	_fire(weapon)


func _process(delta: float) -> void:
	# Solo corre mientras hay efectos visibles (ver _show_tracer / _show_impact).
	if _muzzle_flash_timer > 0.0:
		_muzzle_flash_timer -= delta
		if _muzzle_flash_timer <= 0.0:
			_muzzle_flash.visible = false
			_active_fx -= 1

	for index: int in POOL_SIZE:
		if _tracer_timers[index] > 0.0:
			_tracer_timers[index] -= delta
			if _tracer_timers[index] <= 0.0:
				_tracers[index].visible = false
				_active_fx -= 1
		if _impact_timers[index] > 0.0:
			_impact_timers[index] -= delta
			var impact: MeshInstance3D = _impacts[index]
			if _impact_timers[index] <= 0.0:
				impact.visible = false
				_active_fx -= 1
			else:
				var life: float = _impact_timers[index] / IMPACT_LIFETIME
				impact.scale = Vector3.ONE * lerpf(0.2, 1.0, life)

	if _active_fx <= 0:
		_active_fx = 0
		set_process(false)


## true mientras se apunta, se aprieta el gatillo o poco después de disparar
## (cámara sobre el hombro).
func is_aiming() -> bool:
	return can_aim() and (_aim_held or _trigger_held or _aim_timer > 0.0)


## true solo con APUNTAR activo (la ayuda de apuntado no actúa al disparar sin apuntar).
func is_aim_held() -> bool:
	return can_aim() and _aim_held


## true si hay un arma de fuego en la mano y el jugador va a pie.
func can_aim() -> bool:
	return _is_enabled and _weapons[_current].is_firearm()


## true si el modelo debe mirar hacia la cámara: apuntando o justo tras un golpe.
func is_facing_aim() -> bool:
	return is_aiming() or (_is_enabled and _melee_face_timer > 0.0)


func get_current_slot() -> int:
	return _current


## Nombre visible de un arma (WeaponId) sin necesitar una instancia del sistema.
static func get_display_name(slot: int) -> String:
	return WeaponData.create(slot).display_name


## Equipa un arma concreta (WeaponId). No hace nada si ya está equipada.
func select_weapon(slot: int) -> void:
	if slot < 0 or slot >= _weapons.size() or slot == _current:
		return
	_equip(slot)


func is_reloading() -> bool:
	return _reload_timer > 0.0


func get_current_weapon_name() -> String:
	return _weapons[_current].display_name


## Suma balas a la reserva del arma equipada (o a la pistola si va desarmado).
## Devuelve true si se aceptaron.
func add_ammo(amount: int) -> bool:
	if amount <= 0:
		return false
	var target: int = _current if _weapons[_current].is_firearm() else WeaponId.PISTOL
	_reserve[target] += amount
	if target == _current:
		_emit_ammo()
	return true


## Estado para guardar la partida: arma equipada y munición de cada arma de fuego, por
## su id (así añadir o reordenar armas no invalida las partidas guardadas).
func get_save_state() -> Dictionary[String, Variant]:
	var state: Dictionary[String, Variant] = {"equipped": String(_weapons[_current].id)}
	for slot: int in _weapons.size():
		if _weapons[slot].is_firearm():
			state["%s_clip" % _weapons[slot].id] = _clip[slot]
			state["%s_reserve" % _weapons[slot].id] = _reserve[slot]
	return state


## Aplica un estado guardado. Lo que falte o no sea un número se queda como estaba.
func apply_save_state(state: Dictionary[String, Variant]) -> void:
	var equipped: int = _current
	for slot: int in _weapons.size():
		var weapon: WeaponData = _weapons[slot]
		if str(state.get("equipped", "")) == String(weapon.id):
			equipped = slot
		if not weapon.is_firearm():
			continue
		var saved_clip: Variant = state.get("%s_clip" % weapon.id)
		var saved_reserve: Variant = state.get("%s_reserve" % weapon.id)
		if saved_clip is int:
			_clip[slot] = clampi(saved_clip, 0, weapon.clip_size)
		if saved_reserve is int:
			_reserve[slot] = maxi(saved_reserve, 0)
	_equip(equipped)


func _fire(weapon: WeaponData) -> void:
	_clip[_current] -= 1
	_shot_this_press = true
	_fire_cooldown = weapon.fire_interval

	# Rayo desde el centro de la cámara, empezando a la altura del jugador para no
	# chocar con lo que haya entre la cámara y él.
	var camera_basis: Basis = camera.global_basis
	var aim_direction: Vector3 = _apply_spread(-camera_basis.z, camera_basis, _spread_degrees)
	var shooter_position: Vector3 = shooter.global_position
	var start_offset: float = maxf((shooter_position - camera.global_position).dot(-camera_basis.z), 0.0)
	var ray_origin: Vector3 = camera.global_position + -camera_basis.z * start_offset
	_ray.global_transform = Transform3D(Basis.IDENTITY, ray_origin)
	_ray.target_position = aim_direction * weapon.max_range
	_ray.force_raycast_update()

	var fx_slot: int = _next_slot()  # Trazadora e impacto de este disparo comparten slot.
	var end_point: Vector3 = ray_origin + aim_direction * weapon.max_range
	if _ray.is_colliding():
		end_point = _ray.get_collision_point()
		var hit_normal: Vector3 = _ray.get_collision_normal()
		_show_impact(fx_slot, end_point + hit_normal * IMPACT_NORMAL_OFFSET)
		_apply_hit(_ray.get_collider(), end_point, aim_direction, weapon)

	var muzzle_position: Vector3 = muzzle.global_position
	_show_tracer(fx_slot, muzzle_position, end_point)
	_show_muzzle_flash(muzzle_position, aim_direction)

	_spread_degrees = minf(_spread_degrees + weapon.spread_per_shot, weapon.max_spread_degrees)
	recoil_kicked.emit(
		deg_to_rad(weapon.recoil_pitch_degrees),
		deg_to_rad(_rng.randf_range(-weapon.recoil_yaw_degrees, weapon.recoil_yaw_degrees))
	)

	EventBus.weapon_fired.emit(shooter, weapon.id, muzzle_position, aim_direction)
	if _crime_timer <= 0.0:
		_crime_timer = CRIME_COOLDOWN
		EventBus.crime_committed.emit(CRIME_SEVERITY_GUNFIRE, shooter_position)
	_emit_ammo()


func _apply_spread(direction: Vector3, camera_basis: Basis, spread_degrees: float) -> Vector3:
	# Punto aleatorio uniforme dentro de un cono de semiángulo spread_degrees.
	var radius: float = tan(deg_to_rad(spread_degrees)) * sqrt(_rng.randf())
	var angle: float = _rng.randf() * TAU
	var offset: Vector3 = camera_basis.x * cos(angle) * radius + camera_basis.y * sin(angle) * radius
	return (direction + offset).normalized()


func _apply_hit(collider: Object, hit_point: Vector3, direction: Vector3, weapon: WeaponData) -> void:
	if collider == null:
		return
	var body: RigidBody3D = collider as RigidBody3D
	if body != null:
		body.apply_impulse(direction * weapon.impulse, hit_point - body.global_position)
	_deal_damage(collider, weapon.damage)


## Interfaz de daño: take_damage_from(cantidad, origen) si existe (los peatones
## huyen del origen) o, si no, take_damage(cantidad).
func _deal_damage(collider: Object, amount: float) -> void:
	if collider.has_method(&"take_damage_from"):
		collider.call(&"take_damage_from", amount, shooter.global_position)
	elif collider.has_method(&"take_damage"):
		collider.call(&"take_damage", amount)


func _punch(weapon: WeaponData) -> void:
	_shot_this_press = true
	_fire_cooldown = weapon.fire_interval
	_melee_face_timer = MELEE_FACE_TIME

	# Hacia donde mira la cámara, en horizontal: el jugador gira hacia ahí (is_facing_aim).
	var forward: Vector3 = -camera.global_basis.z
	forward.y = 0.0
	forward = forward.normalized() if forward.length_squared() > 0.0001 else Vector3.FORWARD
	# La esfera cubre desde el cuerpo del jugador hasta melee_range (max_range).
	var reach_center: float = weapon.max_range - MELEE_HIT_RADIUS
	var center: Vector3 = shooter.global_position + Vector3.UP * MELEE_HIT_HEIGHT + forward * reach_center
	_melee_query.transform = Transform3D(Basis.IDENTITY, center)

	var hits: Array[Dictionary] = get_world_3d().direct_space_state.intersect_shape(_melee_query, MELEE_MAX_TARGETS)
	var damaged: Array[Object] = []
	for hit: Dictionary in hits:
		var collider: Object = hit.get("collider") as Object
		if collider == null or damaged.has(collider):
			continue
		if VehicleHealth.of(collider) != null:
			continue  # Los puños no dañan la chapa.
		if not collider.has_method(&"take_damage") and not collider.has_method(&"take_damage_from"):
			continue
		damaged.append(collider)
		var hit_point: Vector3 = center
		var target: Node3D = collider as Node3D
		if target != null:
			# Entre el centro del golpe y el objetivo, a la altura del puño.
			var target_point: Vector3 = Vector3(target.global_position.x, center.y, target.global_position.z)
			hit_point = target_point.lerp(center, 0.5)
		_show_impact(_next_slot(), hit_point)
		_apply_hit(collider, hit_point, forward, weapon)


func _start_reload() -> void:
	var weapon: WeaponData = _weapons[_current]
	if not weapon.is_firearm() or is_reloading():
		return
	if _clip[_current] >= weapon.clip_size or _reserve[_current] <= 0:
		return
	_reload_timer = weapon.reload_time
	EventBus.weapon_reload_started.emit(muzzle.global_position)


func _finish_reload() -> void:
	_reload_timer = 0.0
	var weapon: WeaponData = _weapons[_current]
	var loaded: int = mini(weapon.clip_size - _clip[_current], _reserve[_current])
	_clip[_current] += loaded
	_reserve[_current] -= loaded
	_emit_ammo()


func _equip(slot: int) -> void:
	_reload_timer = 0.0  # Cambiar de arma cancela la recarga.
	_trigger_held = false
	_aim_timer = 0.0
	_melee_face_timer = 0.0
	_current = slot
	if not _weapons[slot].is_firearm():
		_aim_held = false
	_spread_degrees = _weapons[_current].base_spread_degrees
	_fire_cooldown = 0.0
	_update_gun_mesh()
	_emit_weapon_changed()


## El arma en mano es un modelo de GunModels con el origen en la empuñadura; la boca del
## cañón (muzzle) se coloca donde termina ese modelo. HumanoidBody pone el arma en la mano.
func _update_gun_mesh() -> void:
	var weapon: WeaponData = _weapons[_current]
	gun_mesh.visible = weapon.is_firearm()
	if not weapon.is_firearm():
		return
	var model: GunModels.Model = GunModels.Model.SMG if _current == WeaponId.SMG else GunModels.Model.PISTOL
	var mesh: ArrayMesh = GunModels.get_mesh(model)
	gun_mesh.mesh = mesh
	gun_mesh.position = Vector3.ZERO
	gun_mesh.rotation = Vector3.ZERO
	gun_mesh.scale = Vector3.ONE
	muzzle.position = mesh.get_meta(GunModels.MUZZLE_META) as Vector3


func _emit_weapon_changed() -> void:
	EventBus.weapon_changed.emit(_current, _weapons[_current].display_name, _clip[_current], _reserve[_current])


func _emit_ammo() -> void:
	EventBus.ammo_updated.emit(_clip[_current], _reserve[_current])


# --- Pool de efectos -------------------------------------------------------------

func _build_ray() -> void:
	_ray = RayCast3D.new()
	_ray.name = "HitRay"
	_ray.enabled = false  # Solo se actualiza manualmente con force_raycast_update().
	_ray.top_level = true
	_ray.collide_with_areas = false
	_ray.collide_with_bodies = true
	_ray.collision_mask = PhysicsLayers.HITTABLE
	add_child(_ray)
	_ray.add_exception(shooter)


func _build_melee_query() -> void:
	var sphere: SphereShape3D = SphereShape3D.new()
	sphere.radius = MELEE_HIT_RADIUS
	_melee_query = PhysicsShapeQueryParameters3D.new()
	_melee_query.shape = sphere
	_melee_query.collision_mask = PhysicsLayers.HITTABLE
	_melee_query.collide_with_areas = false
	var excluded: Array[RID] = [shooter.get_rid()]
	_melee_query.exclude = excluded


func _build_effect_pool() -> void:
	var tracer_material: StandardMaterial3D = _create_unshaded_material(Color(1.0, 0.85, 0.45, 0.85))
	var tracer_mesh: BoxMesh = BoxMesh.new()
	tracer_mesh.size = Vector3(0.025, 0.025, 1.0)
	tracer_mesh.material = tracer_material

	var impact_mesh: SphereMesh = SphereMesh.new()
	impact_mesh.radius = 0.07
	impact_mesh.height = 0.14
	impact_mesh.radial_segments = 6
	impact_mesh.rings = 3
	impact_mesh.material = _create_unshaded_material(Color(1.0, 0.65, 0.25, 1.0))

	var flash_mesh: SphereMesh = SphereMesh.new()
	flash_mesh.radius = 0.09
	flash_mesh.height = 0.18
	flash_mesh.radial_segments = 6
	flash_mesh.rings = 3
	flash_mesh.material = _create_unshaded_material(Color(1.0, 0.9, 0.5, 0.9))

	_tracer_timers.resize(POOL_SIZE)
	_impact_timers.resize(POOL_SIZE)
	for index: int in POOL_SIZE:
		_tracers.append(_create_effect_mesh("Tracer%02d" % index, tracer_mesh))
		_impacts.append(_create_effect_mesh("Impact%02d" % index, impact_mesh))
		_tracer_timers[index] = 0.0
		_impact_timers[index] = 0.0
	_muzzle_flash = _create_effect_mesh("MuzzleFlash", flash_mesh)


func _create_unshaded_material(color: Color) -> StandardMaterial3D:
	var material: StandardMaterial3D = StandardMaterial3D.new()
	material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	material.albedo_color = color
	if color.a < 1.0:
		material.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	return material


func _create_effect_mesh(node_name: String, mesh: Mesh) -> MeshInstance3D:
	var instance: MeshInstance3D = MeshInstance3D.new()
	instance.name = node_name
	instance.gi_mode = GeometryInstance3D.GI_MODE_DYNAMIC
	instance.mesh = mesh
	instance.top_level = true
	instance.visible = false
	instance.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(instance)
	return instance


func _next_slot() -> int:
	var slot: int = _next_fx
	_next_fx = (_next_fx + 1) % POOL_SIZE
	return slot


func _show_tracer(slot: int, from: Vector3, to: Vector3) -> void:
	var length: float = from.distance_to(to)
	if length < 0.05:
		return
	var direction: Vector3 = (to - from) / length
	var up: Vector3 = Vector3.UP if absf(direction.y) < 0.99 else Vector3.RIGHT
	var tracer: MeshInstance3D = _tracers[slot]
	tracer.global_transform = Transform3D(
		Basis.looking_at(direction, up).scaled_local(Vector3(1.0, 1.0, length)),
		(from + to) * 0.5
	)
	if _tracer_timers[slot] <= 0.0:
		_active_fx += 1
	_tracer_timers[slot] = TRACER_LIFETIME
	tracer.visible = true
	set_process(true)


func _show_impact(slot: int, position_on_surface: Vector3) -> void:
	var impact: MeshInstance3D = _impacts[slot]
	impact.global_position = position_on_surface
	impact.scale = Vector3.ONE
	if _impact_timers[slot] <= 0.0:
		_active_fx += 1
	_impact_timers[slot] = IMPACT_LIFETIME
	impact.visible = true
	set_process(true)


func _show_muzzle_flash(position_at_muzzle: Vector3, direction: Vector3) -> void:
	_muzzle_flash.global_position = position_at_muzzle + direction * 0.05
	if _muzzle_flash_timer <= 0.0:
		_active_fx += 1
	_muzzle_flash.visible = true
	_muzzle_flash_timer = MUZZLE_FLASH_LIFETIME
	set_process(true)


# --- Entrada ---------------------------------------------------------------------

func _on_fire_pressed() -> void:
	if not _is_enabled:
		return
	_trigger_held = true
	_shot_this_press = false


func _on_fire_released() -> void:
	_trigger_held = false


func _on_aim_changed(is_aiming_now: bool) -> void:
	_aim_held = is_aiming_now and can_aim()


func _on_reload_pressed() -> void:
	if _is_enabled:
		_start_reload()


func _on_weapon_selected(weapon_slot: int) -> void:
	if _is_enabled:
		select_weapon(weapon_slot)


func _on_weapon_wheel_toggled(is_open: bool) -> void:
	if is_open:
		_trigger_held = false


func _on_player_entered_vehicle(_vehicle: Node3D) -> void:
	_is_enabled = false
	_trigger_held = false
	_aim_held = false
	_reload_timer = 0.0
	_aim_timer = 0.0
	_melee_face_timer = 0.0


func _on_player_exited_vehicle(_vehicle: Node3D) -> void:
	_is_enabled = true


# ---------------------------------------------------------------------------
# Datos de cada arma. Para añadir un arma: entrada en WeaponId + fábrica + caso
# en WeaponData.create().
# ---------------------------------------------------------------------------
class WeaponData extends RefCounted:
	var id: StringName = &"fist"
	var display_name: String = "Puño"
	var damage: float = 0.0
	var clip_size: int = 0
	var automatic: bool = false
	## Segundos entre disparos.
	var fire_interval: float = 0.0
	var reload_time: float = 0.0
	## Alcance (m): del rayo en armas de fuego, del golpe en el puño.
	var max_range: float = 0.0
	## Dispersión (semiángulo del cono, grados): base, aumento por disparo, tope y
	## recuperación (grados/s).
	var base_spread_degrees: float = 0.0
	var spread_per_shot: float = 0.0
	var max_spread_degrees: float = 0.0
	var spread_recovery: float = 0.0
	var recoil_pitch_degrees: float = 0.0
	var recoil_yaw_degrees: float = 0.0
	## Impulso (N·s) aplicado a RigidBody3D alcanzados.
	var impulse: float = 0.0

	func is_firearm() -> bool:
		return clip_size > 0

	func is_melee() -> bool:
		return clip_size == 0 and damage > 0.0

	static func create(slot: int) -> WeaponData:
		match slot:
			WeaponId.PISTOL:
				return create_pistol()
			WeaponId.SMG:
				return create_smg()
		return create_fist()

	## Puño: golpe corto (melee_range = 1.8 m, 15 de daño), sin munición.
	static func create_fist() -> WeaponData:
		var weapon: WeaponData = WeaponData.new()
		weapon.id = &"fist"
		weapon.display_name = "Puño"
		weapon.damage = 15.0
		weapon.fire_interval = 0.45
		weapon.max_range = 1.8
		weapon.impulse = 3.0
		return weapon

	static func create_pistol() -> WeaponData:
		var weapon: WeaponData = WeaponData.new()
		weapon.id = &"pistol_9mm"
		weapon.display_name = "Pistola 9mm"
		weapon.damage = 25.0
		weapon.clip_size = 12
		weapon.automatic = false
		weapon.fire_interval = 0.18
		weapon.reload_time = 1.2
		weapon.max_range = 120.0
		weapon.base_spread_degrees = 0.4
		weapon.spread_per_shot = 1.2
		weapon.max_spread_degrees = 4.0
		weapon.spread_recovery = 6.0
		weapon.recoil_pitch_degrees = 1.6
		weapon.recoil_yaw_degrees = 0.4
		weapon.impulse = 4.0
		return weapon

	static func create_smg() -> WeaponData:
		var weapon: WeaponData = WeaponData.new()
		weapon.id = &"smg"
		weapon.display_name = "Subfusil SMG"
		weapon.damage = 16.0
		weapon.clip_size = 30
		weapon.automatic = true
		weapon.fire_interval = 0.075
		weapon.reload_time = 1.8
		weapon.max_range = 90.0
		weapon.base_spread_degrees = 1.0
		weapon.spread_per_shot = 0.45
		weapon.max_spread_degrees = 5.5
		weapon.spread_recovery = 8.0
		weapon.recoil_pitch_degrees = 0.7
		weapon.recoil_yaw_degrees = 0.5
		weapon.impulse = 2.5
		return weapon
