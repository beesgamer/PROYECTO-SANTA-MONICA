class_name HumanoidBody
extends Node3D
## Persona realista: cuerpo con esqueleto humanoide estándar (SkeletonProfileHumanoid) y prendas
## separadas de assets/models/people/persona_*.glb (tools/build_personas.py).
##
## Movimiento: captura de movimiento real (CMU) mezclada por un AnimationTree compartido
## (assets/animations/, generado con tools/build_animaciones.gd):
##   - BlendSpace2D de pasos (derecha, adelante en m/s). La cadencia sale de la velocidad real del
##     cuerpo, medida por la posición: los pies no patinan ni al frenar.
##   - Reposo con respiración y cambio de peso, salto, aterrizaje, susto al recibir daño,
##     postura de apuntar y levantarse del suelo.
##   - Inclinación del cuerpo en curvas, arrancadas y frenadas.
## HumanoidRig (SkeletonModifier3D) pone encima el arma, la puntería y los empujones.
## HumanoidRagdoll es el cuerpo físico: start_ragdoll() al morir o ser atropellado; cuando se queda
## quieto la postura se congela (sin coste) y revive() o get_up() lo desmontan. Nada se crea ni se
## libera durante la partida.
## Desde half_rate_distance de la cámara se anima a medio ritmo y desde anim_distance, uno de cada
## cuatro cuadros; más allá de visibility_end no se ve y no se anima.
##
## Mallas (las buscan otros scripts con ArtUtils.find_meshes):
##   BodyShirt   → playera o camisa: CivilianPedestrian le pone su color.
##   HeadSkin    → piel (cabeza, cuello, brazos, manos).
##   LegsPants, HairMesh, ShoesMesh, EyesMesh, CapMesh → colores propios de este nodo.
##
## Arma: si weapon_socket tiene un hijo visible (el arma, origen en la empuñadura), el socket se
## cuelga de la mano derecha. Apunta según aim_provider.is_facing_aim(), o siempre si no hay
## proveedor (oficiales). El retroceso llega por EventBus.weapon_fired.

enum Outfit { CIVILIAN, POLICE, PLAYER }
enum FallState { NONE, FALLING, LYING, RISING }
## Gestos de susto (los pone quien decide: CivilianPedestrian).
enum Gesture { NONE, HANDS_UP, COWER }
enum Weave { PLAIN, STRIPES, PLAID, DENIM, SHOE }

const MODELS: Array[PackedScene] = [
	preload("res://assets/models/people/persona_male.glb"),
	preload("res://assets/models/people/persona_female.glb"),
]
const SKINS: Array[ShaderMaterial] = [
	preload("res://assets/materials/people/piel_male.tres"),
	preload("res://assets/materials/people/piel_female.tres"),
]
const CLOTH: ShaderMaterial = preload("res://assets/materials/people/tela.tres")
const HAIR: ShaderMaterial = preload("res://assets/materials/people/pelo.tres")
const EYES: StandardMaterial3D = preload("res://assets/materials/people/ojos.tres")
const ANIMATIONS: AnimationLibrary = preload("res://assets/animations/persona_anims.res")
const TREES: Array[AnimationNodeBlendTree] = [
	preload("res://assets/animations/persona_arbol_a.tres"),
	preload("res://assets/animations/persona_arbol_b.tres"),
]
const P_STEPS: StringName = &"parameters/pasos/blend_position"
const P_CADENCE: StringName = &"parameters/cadencia/scale"
const P_MOVE: StringName = &"parameters/mover/blend_amount"
const P_AIM: StringName = &"parameters/torso/blend_amount"
const P_HIT: StringName = &"parameters/impacto/request"
const P_LAND: StringName = &"parameters/aterrizaje/request"
const P_STATE: StringName = &"parameters/estado/transition_request"
const P_JUMP_RATE: StringName = &"parameters/salto_ritmo/scale"
## Pasos capturados: velocidad del actor (m/s) y segundos por ciclo, de lento a rápido.
const FORWARD_GAIT: Array[StringName] = [&"caminar", &"trotar", &"correr"]
const BACK_GAIT: Array[StringName] = [&"atras", &"atras_trote"]
const SIDE_GAIT: Array[StringName] = [&"lado_der", &"lado_der_trote"]
## Duración del salto del jugador frente a la del actor.
const JUMP_RATE: float = 0.62
const EYE_HEIGHT: float = 1.6
const AIR_GRACE: float = 0.1
## El ragdoll se congela cuando ningún hueso pasa de esta velocidad, o al cumplir el máximo.
const REST_SPEED: float = 0.12
const FALL_MIN_TIME: float = 1.0
const FALL_MAX_TIME: float = 5.0
const RISE_BLEND: float = 0.55
const PART_SHADER: Shader = preload("res://entities/npcs/pedestrian_body.gdshader")
const COLOR: StringName = &"body_color"
const SECOND: StringName = &"second_color"
const WEAVE: StringName = &"weave_type"
const HAIR_TONES: Array[Color] = [Color(0.035, 0.024, 0.018), Color(0.07, 0.042, 0.026), Color(0.13, 0.08, 0.045), Color(0.02, 0.02, 0.02), Color(0.3, 0.28, 0.26)]
const PANTS_TONES: Array[Color] = [Color(0.13, 0.2, 0.34), Color(0.2, 0.28, 0.42), Color(0.05, 0.05, 0.06), Color(0.36, 0.3, 0.21), Color(0.09, 0.13, 0.22), Color(0.3, 0.38, 0.5)]
const SHOE_TONES: Array[Color] = [Color(0.05, 0.05, 0.055), Color(0.7, 0.7, 0.68), Color(0.2, 0.12, 0.07), Color(0.12, 0.14, 0.2)]
const CAP_TONES: Array[Color] = [Color(0.05, 0.05, 0.06), Color(0.1, 0.14, 0.26), Color(0.42, 0.08, 0.07), Color(0.5, 0.47, 0.4)]
## Reparto entre los peatones.
const FEMALE_SHARE: float = 0.48
## Sombra por distancia a la cámara: cada prenda es una llamada de dibujo por cascada. De cerca dan sombra
## todas; desde SHADOW_MID_DISTANCE solo camisa, pantalón y cabeza; desde SHADOW_FAR_DISTANCE solo camisa y
## pantalón (la silueta del cuerpo, que a esa distancia ocupa pocos texeles del mapa de sombras).
const SHADOW_MID_DISTANCE: float = 25.0
const SHADOW_FAR_DISTANCE: float = 60.0
const SHADOW_HYSTERESIS: float = 3.0
const SHADOW_MID_PARTS: Array[StringName] = [&"BodyShirt", &"LegsPants", &"HeadSkin"]
const SHADOW_FAR_PARTS: Array[StringName] = [&"BodyShirt", &"LegsPants"]
const CAP_SHARE: float = 0.22
const LONG_SLEEVE_SHARE: float = 0.4

@export var outfit: Outfit = Outfit.CIVILIAN
@export var shirt_color: Color = Color(0.72, 0.72, 0.7)
@export var skin_color: Color = Color(0.62, 0.45, 0.33)
## Si es transparente, se elige uno al azar (estable por instancia).
@export var pants_color: Color = Color(0, 0, 0, 0)
@export var hair_color: Color = Color(0, 0, 0, 0)
@export var shoes_color: Color = Color(0, 0, 0, 0)
## Solo jugador: gorra puesta.
@export var wears_cap: bool = false
@export var cap_color: Color = Color(0.16, 0.17, 0.19)
## Opcional: socket del arma (Marker3D hermano de ArtRoot). Este nodo lo coloca.
@export var weapon_socket: Node3D
## Opcional: nodo con is_facing_aim() (WeaponSystem del jugador). Sin él, con arma = apuntando.
@export var aim_provider: Node
@export var anim_distance: float = 45.0
@export var half_rate_distance: float = 24.0
@export var visibility_end: float = 125.0

static var _part_material: ShaderMaterial = null

var _skeleton: Skeleton3D
var _model: Node3D
var _tree: AnimationTree
var _rig: HumanoidRig
var _ragdoll: HumanoidRagdoll
## Cuerpo físico del personaje (antepasado), para saber si está en el aire.
var _mover: CharacterBody3D
var _is_female: bool = false
var _last_position: Vector3 = Vector3.ZERO
var _last_yaw: float = 0.0
var _velocity: Vector3 = Vector3.ZERO
var _acceleration: Vector3 = Vector3.ZERO
var _yaw_speed: float = 0.0
var _lean: Vector2 = Vector2.ZERO
var _pending_delta: float = 0.0
## Prendas que proyectan sombra de cerca y nivel aplicado (0 cerca, 1 media, 2 lejos).
var _shadow_parts: Array[MeshInstance3D] = []
var _shadow_tier: int = 0
var _air_time: float = 0.0
var _is_airborne: bool = false
var _fall_state: FallState = FallState.NONE
var _fall_time: float = 0.0
var _rng: RandomNumberGenerator = RandomNumberGenerator.new()
var _weapon_weight: float = 0.0
var _gesture: Gesture = Gesture.NONE
var _look_point: Vector3 = Vector3.ZERO
var _is_looking: bool = false
var _look: Vector2 = Vector2.ZERO  # giro y elevación (rad) ya suavizados
var _aim_weight: float = 0.0


func _ready() -> void:
	_rng.seed = get_instance_id()
	if pants_color.a == 0.0:
		pants_color = PANTS_TONES[_rng.randi() % PANTS_TONES.size()]
	if hair_color.a == 0.0:
		hair_color = HAIR_TONES[_rng.randi() % HAIR_TONES.size()]
	if shoes_color.a == 0.0:
		shoes_color = SHOE_TONES[_rng.randi() % SHOE_TONES.size()]
	if outfit == Outfit.POLICE:
		pants_color = shirt_color.darkened(0.15)
		shoes_color = SHOE_TONES[0]
	_is_female = outfit == Outfit.CIVILIAN and _rng.randf() < FEMALE_SHARE
	var ancestor: Node = get_parent()
	while ancestor != null and _mover == null:
		_mover = ancestor as CharacterBody3D
		ancestor = ancestor.get_parent()
	_build()
	_last_position = global_position
	_last_yaw = global_rotation.y
	if weapon_socket != null:
		EventBus.weapon_fired.connect(_on_weapon_fired)
	ArtUtils.set_dynamic_gi(self)


func _process(delta: float) -> void:
	if delta <= 0.0 or not is_visible_in_tree():
		return
	if _fall_state == FallState.FALLING:
		_update_fall(delta)
		return
	if _fall_state == FallState.LYING:
		return
	if _fall_state == FallState.RISING:
		_update_rise(delta)
	_measure(delta)
	_pending_delta += delta
	var camera: Camera3D = get_viewport().get_camera_3d()
	if camera != null:
		var away: float = camera.global_position.distance_squared_to(global_position)
		_update_shadow_tier(away)
		if away > visibility_end * visibility_end:
			_pending_delta = 0.0
			return
		var every: int = 4 if away > anim_distance * anim_distance else (2 if away > half_rate_distance * half_rate_distance else 1)
		if (Engine.get_process_frames() + get_instance_id() / 64) % every != 0:
			return
	_animate(minf(_pending_delta, 0.1), camera)
	_pending_delta = 0.0


## Velocidad, aceleración y giro reales, medidos por la posición y suavizados.
func _measure(delta: float) -> void:
	var moved: Vector3 = (global_position - _last_position) / delta
	_last_position = global_position
	moved.y = 0.0
	var yaw: float = global_rotation.y
	var turn: float = angle_difference(_last_yaw, yaw) / delta
	_last_yaw = yaw
	if moved.length_squared() > 150.0:  # teletransporte (reaparecer, reciclar): no cuenta
		moved = Vector3.ZERO
		turn = 0.0
	var previous: Vector3 = _velocity
	_velocity = _velocity.lerp(moved, 1.0 - exp(-10.0 * delta))
	_acceleration = _acceleration.lerp((_velocity - previous) / delta, 1.0 - exp(-8.0 * delta))
	_yaw_speed = lerpf(_yaw_speed, turn, 1.0 - exp(-8.0 * delta))


func _animate(delta: float, camera: Camera3D) -> void:
	var holding: bool = weapon_socket != null and _holds_weapon()
	var aiming: bool = holding and (aim_provider == null or not aim_provider.has_method(&"is_facing_aim") or bool(aim_provider.call(&"is_facing_aim")))
	_weapon_weight = move_toward(_weapon_weight, 1.0 if holding else 0.0, delta * 6.0)
	_aim_weight = lerpf(_aim_weight, 1.0 if aiming else 0.0, 1.0 - exp(-12.0 * delta))
	var local: Vector3 = global_basis.inverse() * _velocity
	_update_steps(Vector2(local.x, -local.z))
	_update_air(delta)
	_tree.set(P_AIM, _aim_weight * _weapon_weight)
	# Inclinación: hacia dentro de la curva y contra la inercia al arrancar o frenar.
	var push: Vector3 = global_basis.inverse() * _acceleration
	var bank: float = clampf(atan(_yaw_speed * -local.z / 9.8) * 0.55, -0.22, 0.22)
	var pitch: float = clampf(push.z * 0.011, -0.12, 0.1) * (1.0 - _aim_weight * 0.6)
	_lean = _lean.lerp(Vector2(bank, pitch), 1.0 - exp(-7.0 * delta))
	_model.basis = Basis(Vector3.BACK, _lean.x) * Basis(Vector3.RIGHT, _lean.y) * Basis(Vector3.UP, PI)
	_update_rig(camera)
	_update_gesture(delta)
	_tree.advance(delta)
	_skeleton.advance(delta)


## Punto de la mezcla (derecha, adelante) y cadencia para que el pie pise sin patinar.
func _update_steps(motion: Vector2) -> void:
	var speed: float = motion.length()
	# Girar sin desplazarse también mueve los pies.
	var shuffle: float = clampf((absf(_yaw_speed) - 1.0) * 0.3, 0.0, 0.8)
	var direction: Vector2 = motion / speed if speed > 0.05 else Vector2.DOWN
	var ahead: float = absf(direction.y)
	var gait: Dictionary = ANIMATIONS.get_meta(&"pasos") as Dictionary
	var limit: float = lerpf(2.78, 6.18, ahead) if direction.y > 0.0 else 2.78
	var slowest: float = lerpf(1.2, 1.12 if direction.y > 0.0 else 2.1, ahead)
	var blended: float = clampf(speed, slowest, limit)
	var cycle: float = lerpf(_cycle_time(gait, SIDE_GAIT, blended), _cycle_time(gait, FORWARD_GAIT if direction.y > 0.0 else BACK_GAIT, blended), ahead * ahead)
	_tree.set(P_STEPS, direction * blended)
	_tree.set(P_CADENCE, clampf(maxf(speed, shuffle) / blended, 0.35, 1.6) / cycle)
	_tree.set(P_MOVE, maxf(smoothstep(0.08, 0.9, speed), shuffle))


func _cycle_time(gait: Dictionary, clips: Array[StringName], speed: float) -> float:
	var previous: Vector3 = gait[String(clips[0])] as Vector3
	for index: int in range(1, clips.size()):
		var next: Vector3 = gait[String(clips[index])] as Vector3
		var from: float = Vector2(previous.x, previous.y).length()
		var to: float = Vector2(next.x, next.y).length()
		if speed <= to or index == clips.size() - 1:
			return lerpf(previous.z, next.z, clampf(inverse_lerp(from, to, speed), 0.0, 1.0))
		previous = next
	return previous.z


func _update_air(delta: float) -> void:
	if _mover == null or _fall_state == FallState.RISING:
		return
	_air_time = 0.0 if _mover.is_on_floor() else _air_time + delta
	var airborne: bool = _air_time > AIR_GRACE or (_air_time > 0.0 and _mover.velocity.y > 2.0)
	if airborne == _is_airborne:
		return
	_is_airborne = airborne
	_tree.set(P_STATE, "aire" if airborne else "suelo")
	if not airborne and _velocity.length() < 2.5:
		_tree.set(P_LAND, AnimationNodeOneShot.ONE_SHOT_REQUEST_FIRE)


func _update_rig(camera: Camera3D) -> void:
	_rig.weapon_weight = _weapon_weight
	_rig.aim_weight = _aim_weight
	if _weapon_weight <= 0.0:
		return
	var gun: MeshInstance3D = _held_gun()
	if gun != null and gun.mesh != null and gun.mesh.has_meta(GunModels.SUPPORT_META):
		_rig.support = gun.mesh.get_meta(GunModels.SUPPORT_META) as Vector3
		_rig.two_handed = _rig.support.z < -0.1
	var pitch: float = 0.0
	if camera != null and aim_provider != null:
		pitch = clampf(asin(clampf(-camera.global_basis.z.y, -1.0, 1.0)), -0.9, 0.9)
	_rig.aim_pitch = pitch * _aim_weight


func _update_gesture(delta: float) -> void:
	var ease_in: float = 1.0 - exp(-9.0 * delta)
	_rig.hands_up_weight = lerpf(_rig.hands_up_weight, 1.0 if _gesture == Gesture.HANDS_UP else 0.0, ease_in)
	_rig.cower_weight = lerpf(_rig.cower_weight, 1.0 if _gesture == Gesture.COWER else 0.0, ease_in)
	_rig.look_weight = lerpf(_rig.look_weight, 1.0 if _is_looking else 0.0, 1.0 - exp(-6.0 * delta))
	if not _is_looking:
		return
	var local: Vector3 = to_local(_look_point) - Vector3.UP * EYE_HEIGHT
	var flat: float = Vector2(local.x, local.z).length()
	if flat < 0.2:
		return
	# Justo a la espalda el lado no cambia de un cuadro a otro: sigue por donde iba.
	var yaw: float = atan2(-local.x, -local.z)
	if absf(yaw) > 2.6 and signf(yaw) != signf(_look.x):
		yaw = -yaw
	_look = _look.lerp(Vector2(clampf(yaw, -HumanoidRig.LOOK_YAW_MAX, HumanoidRig.LOOK_YAW_MAX), atan2(local.y, flat)), 1.0 - exp(-7.0 * delta))
	_rig.look_yaw = _look.x
	_rig.look_pitch = _look.y


## Cuello y cabeza siguen este punto (global) hasta clear_look().
func look_at_point(point: Vector3) -> void:
	_look_point = point
	_is_looking = true


func clear_look() -> void:
	_is_looking = false


func set_gesture(gesture: Gesture) -> void:
	_gesture = gesture


func _held_gun() -> MeshInstance3D:
	for child: Node in weapon_socket.get_children():
		var mesh_instance: MeshInstance3D = child as MeshInstance3D
		if mesh_instance != null and mesh_instance.visible:
			return mesh_instance
	return null


func _holds_weapon() -> bool:
	for child: Node in weapon_socket.get_children():
		var g: GeometryInstance3D = child as GeometryInstance3D
		if g != null and g.visible:
			return true
	return false


# --- Impactos y caída ------------------------------------------------------------

## Reacción a un golpe que no tumba. `push`: dirección global del empujón.
func react_to_hit(push: Vector3) -> void:
	if _fall_state != FallState.NONE:
		return
	_rig.flinch(global_basis.inverse() * push, 1.0)
	_tree.set(P_HIT, AnimationNodeOneShot.ONE_SHOT_REQUEST_FIRE)


## Suelta el cuerpo a la física. `push`: cambio de velocidad (m/s); `height`: altura del golpe (m).
func start_ragdoll(push: Vector3, height: float = 1.2) -> void:
	if _fall_state == FallState.FALLING:
		return
	_reset_gestures()
	var was_lying: bool = _fall_state == FallState.LYING
	_fall_state = FallState.FALLING
	_fall_time = 0.0
	_rig.clear()
	_rig.active = false
	_model.basis = Basis(Vector3.UP, PI)
	_skeleton.modifier_callback_mode_process = Skeleton3D.MODIFIER_CALLBACK_MODE_PROCESS_PHYSICS
	_ragdoll.start(Vector3.ZERO if was_lying else _velocity, push, height)


func is_lying() -> bool:
	return _fall_state == FallState.LYING


func is_rising() -> bool:
	return _fall_state == FallState.RISING


func is_female() -> bool:
	return _is_female


func is_fallen() -> bool:
	return _fall_state != FallState.NONE


## Vuelve a la animación sin transición (reciclado del pool).
func revive() -> void:
	_reset_gestures()
	_velocity = Vector3.ZERO
	_acceleration = Vector3.ZERO
	_lean = Vector2.ZERO
	_last_position = global_position
	_last_yaw = global_rotation.y
	if _fall_state == FallState.NONE:
		return
	_ragdoll.stop()
	_resume_animation()
	_fall_state = FallState.NONE
	_skeleton.reset_bone_poses()
	_tree.set(P_STATE, "suelo")


func _reset_gestures() -> void:
	_gesture = Gesture.NONE
	_is_looking = false
	_look = Vector2.ZERO
	_rig.hands_up_weight = 0.0
	_rig.cower_weight = 0.0
	_rig.look_weight = 0.0


## Se levanta de donde quedó. Gira `pivot` para que la animación empiece con la cabeza hacia donde
## está tumbado. is_fallen() vuelve a false al terminar.
func get_up(pivot: Node3D) -> void:
	if _fall_state != FallState.LYING:
		return
	var chest: Vector3 = _skeleton.global_transform * _skeleton.get_bone_global_pose(_skeleton.find_bone("Chest")).origin
	var hips: Transform3D = _skeleton.global_transform * _skeleton.get_bone_global_pose(_skeleton.find_bone("Hips"))
	var heading: Vector3 = chest - hips.origin
	pivot.global_rotation.y = atan2(heading.x, heading.z) - float(ANIMATIONS.get_meta(&"cabeza_tumbado")) + PI
	var poses: Array[Transform3D] = []
	for bone: int in _skeleton.get_bone_count():
		poses.append(_skeleton.get_bone_pose(bone))
	poses[0] = _skeleton.global_transform.affine_inverse() * hips
	_resume_animation()
	_rig.blend_from(poses, RISE_BLEND)
	_fall_state = FallState.RISING
	_tree.set(P_STATE, "levantarse")
	_fall_time = 0.0


func _update_rise(delta: float) -> void:
	_fall_time += delta
	if _fall_time >= ANIMATIONS.get_animation(&"levantarse").length - 0.25:
		_fall_state = FallState.NONE
		_is_airborne = false
		_tree.set(P_STATE, "suelo")


func _resume_animation() -> void:
	_rig.clear()
	_rig.active = true
	_skeleton.modifier_callback_mode_process = Skeleton3D.MODIFIER_CALLBACK_MODE_PROCESS_MANUAL
	_pending_delta = 0.0


func _update_fall(delta: float) -> void:
	_fall_time += delta
	if _fall_time < FALL_MIN_TIME or (_ragdoll.get_speed() > REST_SPEED and _fall_time < FALL_MAX_TIME):
		return
	_freeze()


## Congela la postura final en los huesos, apaga la física y lleva el personaje a donde cayó.
func _freeze() -> void:
	var bones: Dictionary[int, Transform3D] = _ragdoll.get_bone_transforms()
	if _mover != null:
		var hips: Vector3 = _ragdoll.get_hips_position()
		var query: PhysicsRayQueryParameters3D = PhysicsRayQueryParameters3D.create(hips + Vector3.UP * 0.3, hips + Vector3.DOWN * 1.5, PhysicsLayers.WORLD, [_mover.get_rid()])
		var hit: Dictionary = get_world_3d().direct_space_state.intersect_ray(query)
		_mover.global_position = (hit["position"] as Vector3) if not hit.is_empty() else hips + Vector3.DOWN * 0.15
	_ragdoll.stop()
	_skeleton.modifier_callback_mode_process = Skeleton3D.MODIFIER_CALLBACK_MODE_PROCESS_MANUAL
	var to_skeleton: Transform3D = _skeleton.global_transform.affine_inverse()
	for bone: int in _skeleton.get_bone_count():  # los padres van antes que los hijos
		if bones.has(bone):
			_skeleton.set_bone_global_pose(bone, to_skeleton * bones[bone])
	_fall_state = FallState.LYING


func _on_weapon_fired(shooter: Node3D, _weapon_id: StringName, _origin: Vector3, _direction: Vector3) -> void:
	if shooter == _mover:
		_rig.kick()


## Carga el modelo, viste las prendas y monta los controles con las medidas del esqueleto.
func _build() -> void:
	var sex: int = 1 if _is_female else 0
	var model: Node3D = MODELS[sex].instantiate() as Node3D
	model.name = "Model"
	model.rotation.y = PI  # el modelo mira a +Z (norma humanoide) y el juego a -Z
	add_child(model)
	_model = model
	_skeleton = model.find_children("*", "Skeleton3D", true, false)[0] as Skeleton3D
	var is_long: bool = outfit == Outfit.POLICE or (outfit == Outfit.CIVILIAN and _rng.randf() < LONG_SLEEVE_SHARE)
	var has_cap: bool = outfit == Outfit.POLICE or (outfit == Outfit.PLAYER and wears_cap) \
		or (outfit == Outfit.CIVILIAN and not _is_female and _rng.randf() < CAP_SHARE)
	_wear("Piel", "HeadSkin", SKINS[sex], skin_color, hair_color)
	var shirt: MeshInstance3D = _wear("Camisa" if is_long else "Playera", "BodyShirt", CLOTH, shirt_color, shirt_color.lerp(Color(0.9, 0.88, 0.84), 0.75))
	if outfit == Outfit.CIVILIAN:
		var roll: float = _rng.randf()
		shirt.set_instance_shader_parameter(WEAVE, Weave.PLAID if is_long and roll < 0.4 else (Weave.STRIPES if roll < 0.2 else Weave.PLAIN))
	_drop("Playera" if is_long else "Camisa")
	var pants: MeshInstance3D = _wear("Pantalon", "LegsPants", CLOTH, pants_color, Color(0.6, 0.42, 0.2))
	pants.set_instance_shader_parameter(WEAVE, Weave.PLAIN if outfit == Outfit.POLICE else Weave.DENIM)
	var shoes: MeshInstance3D = _wear("Zapatos", "ShoesMesh", CLOTH, shoes_color, shoes_color if outfit == Outfit.POLICE else Color(0.75, 0.74, 0.7))
	shoes.set_instance_shader_parameter(WEAVE, Weave.SHOE)
	_wear("Ojos", "EyesMesh", EYES, Color.WHITE, Color.WHITE, 24.0).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var hair: MeshInstance3D = _wear("Pelo", "HairMesh", HAIR, hair_color, hair_color)
	hair.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if _is_female else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	if has_cap:
		hair.set_instance_shader_parameter(&"capped", 1.0)
		var tone: Color = cap_color if outfit == Outfit.PLAYER else (shirt_color.darkened(0.35) if outfit == Outfit.POLICE else CAP_TONES[_rng.randi() % CAP_TONES.size()])
		_wear("Gorra", "CapMesh", CLOTH, tone, tone.lightened(0.1))
	else:
		_drop("Gorra")
	_shadow_parts.clear()
	for child: Node in _skeleton.get_children():
		var part: MeshInstance3D = child as MeshInstance3D
		if part != null and part.cast_shadow != GeometryInstance3D.SHADOW_CASTING_SETTING_OFF:
			_shadow_parts.append(part)
	_build_animation()
	if outfit == Outfit.POLICE:
		var chest: BoneAttachment3D = BoneAttachment3D.new()
		chest.bone_name = "Chest"
		_skeleton.add_child(chest)
		_part(chest, "Badge", Vector3(0.055, 0.075, 0.012), Vector3(0.085, 0.12, 0.145), Color(0.85, 0.66, 0.2), 30.0)


func _update_shadow_tier(away_squared: float) -> void:
	var away: float = sqrt(away_squared)
	# El umbral se aleja al subir de nivel y se acerca al bajar: sin vaivén en el borde.
	var far_edge: float = SHADOW_FAR_DISTANCE + (SHADOW_HYSTERESIS if _shadow_tier < 2 else -SHADOW_HYSTERESIS)
	var mid_edge: float = SHADOW_MID_DISTANCE + (SHADOW_HYSTERESIS if _shadow_tier < 1 else -SHADOW_HYSTERESIS)
	var tier: int = 2 if away > far_edge else (1 if away > mid_edge else 0)
	if tier == _shadow_tier:
		return
	_shadow_tier = tier
	for part: MeshInstance3D in _shadow_parts:
		var keeps: bool = tier == 0 or (SHADOW_MID_PARTS if tier == 1 else SHADOW_FAR_PARTS).has(part.name)
		part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if keeps else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF


## Árbol de animación (a mano: advance() solo cuando toca), retoques y cuerpo físico.
func _build_animation() -> void:
	var host: Node = _skeleton.get_parent()
	var player: AnimationPlayer = AnimationPlayer.new()
	player.name = "Animaciones"
	player.add_animation_library(&"", ANIMATIONS)
	host.add_child(player)
	_tree = AnimationTree.new()
	_tree.name = "ArbolAnimacion"
	_tree.tree_root = TREES[1 if _is_female else 0]
	_tree.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	host.add_child(_tree)
	_tree.anim_player = _tree.get_path_to(player)
	_tree.active = true
	_tree.set(P_STATE, "suelo")  # sin estado pedido, la transición no reproduce nada
	_tree.set(P_JUMP_RATE, JUMP_RATE)
	_ragdoll = HumanoidRagdoll.new()
	_ragdoll.name = "Ragdoll"
	_skeleton.add_child(_ragdoll)
	_ragdoll.build(_skeleton)
	_rig = HumanoidRig.new()
	_rig.name = "Retoque"
	_rig.socket = weapon_socket
	_skeleton.add_child(_rig)
	_rig.setup(_skeleton, _to_body().affine_inverse())
	_skeleton.modifier_callback_mode_process = Skeleton3D.MODIFIER_CALLBACK_MODE_PROCESS_MANUAL
	_tree.advance(_rng.randf() * 4.0)  # que no respiren todos a la vez


## Deja lista una prenda del modelo: nombre público, material compartido y colores propios.
func _wear(piece: String, public_name: String, material: Material, color: Color, second: Color, range_end: float = -1.0) -> MeshInstance3D:
	var mesh: MeshInstance3D = _skeleton.get_node(piece) as MeshInstance3D
	mesh.name = public_name
	mesh.material_override = material
	mesh.visibility_range_end = range_end if range_end > 0.0 else visibility_end
	DetailRanges.soften(mesh)
	if material is ShaderMaterial:
		mesh.set_instance_shader_parameter(COLOR, color)
		if material != HAIR:
			mesh.set_instance_shader_parameter(SECOND, second)
	return mesh


func _drop(piece: String) -> void:
	_skeleton.get_node(piece).free()


func _to_body() -> Transform3D:
	var total: Transform3D = Transform3D.IDENTITY
	var node: Node3D = _skeleton
	while node != self:
		total = node.transform * total
		node = node.get_parent() as Node3D
	return total


## Accesorio rígido sujeto a un hueso.
func _part(parent: Node3D, part_name: String, size: Vector3, at: Vector3, color: Color, range_end: float) -> void:
	if _part_material == null:
		_part_material = ShaderMaterial.new()
		_part_material.shader = PART_SHADER
	var box: BoxMesh = BoxMesh.new()
	box.size = size
	box.material = _part_material
	var part: MeshInstance3D = MeshInstance3D.new()
	part.name = part_name
	part.mesh = box
	part.position = at
	part.visibility_range_end = range_end
	DetailRanges.soften(part)
	parent.add_child(part)
	part.set_instance_shader_parameter(COLOR, color)
