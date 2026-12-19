class_name HumanoidRig
extends SkeletonModifier3D
## Retoque del esqueleto después de la animación capturada (lo crea y alimenta HumanoidBody):
##   1. Al levantarse, funde la postura en que quedó el ragdoll con la animación.
##   2. Empujón del torso al recibir un impacto, en la dirección del golpe.
##   3. Al apuntar, pecho y cabeza miran a la mira (con su inclinación).
##   4. Arma: la mano derecha manda. Los brazos llegan con IK de dos huesos y el socket se cuelga
##      de la mano, así que el arma nunca se separa de ella. Pistola sin apuntar = brazo libre con
##      la animación, apartado del cuerpo; subfusil = a dos manos en diagonal.
##   5. Gestos: agacharse cubriéndose la cabeza (piernas con la misma IK, los pies no se mueven) y
##      manos arriba. 6. Cuello y cabeza miran a un punto, sin pasar de lo que gira un cuello.
## Trabaja en el espacio del esqueleto (frente +Z, derecha -X), con los nombres de
## SkeletonProfileHumanoid.

const SIDES: PackedStringArray = ["Right", "Left"]
const GRIP_POINT: Vector3 = Vector3(0.0, -0.03, 0.012)
const FINGER_GRIP: float = 1.3
## Posturas del arma en el espacio del cuerpo (frente -Z, origen en la empuñadura).
const AIM_PISTOL: Transform3D = Transform3D(Basis.IDENTITY, Vector3(0.05, 1.4, -0.47))
const AIM_RIFLE: Transform3D = Transform3D(Basis.IDENTITY, Vector3(0.1, 1.35, -0.27))
const LOW_RIFLE_POSITION: Vector3 = Vector3(0.17, 1.07, -0.25)
const LOW_RIFLE_PITCH: float = -0.65
const LOW_RIFLE_YAW: float = 0.5
const AIM_PIVOT: Vector3 = Vector3(0.1, 1.4, 0.0)
## Giro del pecho al apuntar (hombro derecho atrás).
const CHEST_YAW_PISTOL: float = -0.1
const CHEST_YAW_RIFLE: float = -0.4
## Distancia lateral mínima (m) de la mano armada al eje del cuerpo, sin apuntar.
const HAND_CLEARANCE: float = 0.29
const RECOIL_DECAY: float = 13.0
const FLINCH_DECAY: float = 7.0
## Agachado: cuánto baja y se atrasa la cadera (m) y cuánto se dobla la espalda (rad).
const COWER_DROP: float = 0.4
const COWER_BACK: float = 0.1
const COWER_BEND: float = 0.5
## Lo más que gira la mirada (rad) a los lados y arriba o abajo, y la parte que pone el cuello.
const LOOK_YAW_MAX: float = 1.25
const LOOK_PITCH_MAX: float = 0.5
const LOOK_NECK_SHARE: float = 0.4
const NECK_LEAN: float = 0.12

var socket: Node3D
var support: Vector3 = Vector3.ZERO
var two_handed: bool = false
var weapon_weight: float = 0.0
var aim_weight: float = 0.0
var aim_pitch: float = 0.0
## Gestos y mirada, de 0 a 1 (los suaviza HumanoidBody).
var hands_up_weight: float = 0.0
var cower_weight: float = 0.0
var look_weight: float = 0.0
## Hacia dónde mira (rad) respecto al frente del cuerpo: + = izquierda y arriba.
var look_yaw: float = 0.0
var look_pitch: float = 0.0

var _skeleton: Skeleton3D
var _body_to_skeleton: Transform3D = Transform3D.IDENTITY
var _chest: int = -1
var _spine: int = -1
var _head: int = -1
var _hips: int = -1
var _neck: int = -1
var _thigh: PackedInt32Array = PackedInt32Array()
var _shin: PackedInt32Array = PackedInt32Array()
var _foot: PackedInt32Array = PackedInt32Array()
var _upper: PackedInt32Array = PackedInt32Array()
var _lower: PackedInt32Array = PackedInt32Array()
var _hand: PackedInt32Array = PackedInt32Array()
var _finger: PackedInt32Array = PackedInt32Array()
## Ejes de la mano en su propio espacio: dedos, palma y pulgar (columnas).
var _hand_axes: Array[Basis] = []
var _finger_rest: Array[Transform3D] = []
var _chest_rest: Transform3D = Transform3D.IDENTITY
var _recoil: float = 0.0
var _flinch: float = 0.0
var _flinch_axis: Vector3 = Vector3.RIGHT
var _snapshot: Array[Transform3D] = []
var _snapshot_time: float = 0.0
var _snapshot_length: float = 1.0


func setup(skeleton: Skeleton3D, body_to_skeleton: Transform3D) -> void:
	_skeleton = skeleton
	_body_to_skeleton = body_to_skeleton
	_chest = skeleton.find_bone("Chest")
	_spine = skeleton.find_bone("Spine")
	_head = skeleton.find_bone("Head")
	_hips = skeleton.find_bone("Hips")
	_neck = skeleton.find_bone("Neck")
	_chest_rest = skeleton.get_bone_global_rest(_chest)
	for index: int in SIDES.size():
		var side: String = SIDES[index]
		_upper.append(skeleton.find_bone(side + "UpperArm"))
		_lower.append(skeleton.find_bone(side + "LowerArm"))
		_hand.append(skeleton.find_bone(side + "Hand"))
		_thigh.append(skeleton.find_bone(side + "UpperLeg"))
		_shin.append(skeleton.find_bone(side + "LowerLeg"))
		_foot.append(skeleton.find_bone(side + "Foot"))
		_finger.append(skeleton.find_bone(side + "MiddleProximal"))
		var rest: Transform3D = skeleton.get_bone_global_rest(_hand[index])
		# Pose en T: dedos hacia fuera, palma abajo, pulgar al frente.
		var fingers: Vector3 = Vector3.LEFT if index == 0 else Vector3.RIGHT
		_hand_axes.append(rest.basis.inverse() * Basis(fingers, Vector3.DOWN, Vector3.BACK))
		_finger_rest.append(rest.affine_inverse() * skeleton.get_bone_global_rest(_finger[index]))


func kick() -> void:
	_recoil = 1.0


## `push` en el espacio del cuerpo: hacia dónde empuja el golpe.
func flinch(push: Vector3, amount: float) -> void:
	var direction: Vector3 = _body_to_skeleton.basis * Vector3(push.x, 0.0, push.z)
	if direction.length_squared() < 0.0001:
		return
	_flinch_axis = Vector3.UP.cross(direction.normalized())
	_flinch = amount


## Postura local de cada hueso desde la que se funde hacia la animación en `seconds`.
func blend_from(poses: Array[Transform3D], seconds: float) -> void:
	_snapshot = poses
	_snapshot_time = seconds
	_snapshot_length = seconds


func clear() -> void:
	_snapshot_time = 0.0
	_recoil = 0.0
	_flinch = 0.0


func _process_modification_with_delta(delta: float) -> void:
	if _skeleton == null:
		return
	if _snapshot_time > 0.0:
		_blend_snapshot(delta)
	if _flinch > 0.01:
		var bend: Quaternion = Quaternion(_flinch_axis, _flinch * 0.4)
		_turn(_spine, bend)
		_flinch *= exp(-FLINCH_DECAY * delta)
	_recoil *= exp(-RECOIL_DECAY * delta)
	if cower_weight > 0.01:
		_pose_cower()
	if hands_up_weight > 0.01:
		_pose_hands_up()
	if look_weight > 0.01:
		_pose_look()
	if weapon_weight > 0.001 and socket != null:
		_pose_weapon()


func _blend_snapshot(delta: float) -> void:
	var weight: float = smoothstep(0.0, 1.0, _snapshot_time / _snapshot_length)
	_snapshot_time -= delta
	for bone: int in _snapshot.size():
		_skeleton.set_bone_pose(bone, _skeleton.get_bone_pose(bone).interpolate_with(_snapshot[bone], weight))


func _turn(bone: int, turn: Quaternion) -> void:
	var pose: Transform3D = _skeleton.get_bone_global_pose(bone)
	pose.basis = Basis(turn) * pose.basis
	_skeleton.set_bone_global_pose(bone, pose)


## Lleva el giro del hueso (respecto a su reposo) hacia `desired`.
func _steer(bone: int, desired: Quaternion, weight: float) -> void:
	var pose: Transform3D = _skeleton.get_bone_global_pose(bone)
	var target: Quaternion = desired * _skeleton.get_bone_global_rest(bone).basis.get_rotation_quaternion()
	pose.basis = Basis(pose.basis.get_rotation_quaternion().slerp(target, weight))
	_skeleton.set_bone_global_pose(bone, pose)


## En cuclillas con las manos en la nuca. Los pies se quedan donde los puso la animación.
func _pose_cower() -> void:
	var feet: Array[Transform3D] = [_skeleton.get_bone_global_pose(_foot[0]), _skeleton.get_bone_global_pose(_foot[1])]
	var hips: Transform3D = _skeleton.get_bone_global_pose(_hips)
	hips.origin += Vector3(0.0, -COWER_DROP, -COWER_BACK) * cower_weight
	_skeleton.set_bone_global_pose(_hips, hips)
	for side: int in SIDES.size():
		_bend(_thigh[side], _shin[side], _foot[side], feet[side], Vector3(-0.25 if side == 0 else 0.25, 0.1, 1.0), 1.0)
	var bend: Quaternion = Quaternion(Vector3.RIGHT, COWER_BEND * cower_weight)
	_turn(_spine, bend)
	_turn(_chest, Quaternion(Vector3.RIGHT, COWER_BEND * 0.6 * cower_weight))
	var head: Vector3 = _skeleton.get_bone_global_pose(_head).origin
	for side: int in SIDES.size():
		var out: float = -1.0 if side == 0 else 1.0
		var hand: Basis = _hand_basis(side, Vector3(-out * 0.75, 0.55, -0.35), Vector3(-out * 0.5, -0.75, -0.2))
		_reach(side, Transform3D(hand, head + Vector3(out * 0.13, 0.13, 0.0)), Vector3(out * 0.75, -0.35, 0.8), cower_weight)


## Manos a la altura de la cabeza, palmas al frente.
func _pose_hands_up() -> void:
	for side: int in SIDES.size():
		var out: float = -1.0 if side == 0 else 1.0
		var shoulder: Vector3 = _skeleton.get_bone_global_pose(_upper[side]).origin
		var hand: Basis = _hand_basis(side, Vector3(out * 0.12, 1.0, -0.05), Vector3(0.0, 0.05, 1.0))
		_reach(side, Transform3D(hand, shoulder + Vector3(out * 0.17, 0.2, 0.17)), Vector3(out, -0.75, 0.05), hands_up_weight)


## Giro absoluto, no sumado: en reposo el actor ya miraba a los lados y el cuello se pasaba de vuelta.
func _pose_look() -> void:
	var yaw: float = clampf(look_yaw, -LOOK_YAW_MAX, LOOK_YAW_MAX)
	var pitch: float = clampf(look_pitch, -LOOK_PITCH_MAX, LOOK_PITCH_MAX)
	var weight: float = look_weight * (1.0 - cower_weight)
	_steer(_neck, Quaternion(Vector3.UP, yaw * LOOK_NECK_SHARE) * Quaternion(Vector3.LEFT, pitch * LOOK_NECK_SHARE - NECK_LEAN), weight * 0.8)
	_steer(_head, Quaternion(Vector3.UP, yaw) * Quaternion(Vector3.LEFT, pitch), weight)


func _pose_weapon() -> void:
	if aim_weight > 0.01:
		var tilt: Quaternion = Quaternion(Vector3.LEFT, aim_pitch)
		var yaw: float = CHEST_YAW_RIFLE if two_handed else CHEST_YAW_PISTOL
		_steer(_chest, Quaternion(Vector3.LEFT, aim_pitch * 0.45 - 0.06) * Quaternion(Vector3.UP, yaw), aim_weight * 0.8)
		_steer(_head, tilt * Quaternion(Vector3.BACK, 0.06 if two_handed else 0.0), aim_weight * 0.85)
	var gun: Transform3D = _body_to_skeleton * _gun_pose()
	# El arma acompaña al pecho: respira y acusa el paso con él.
	gun.origin += (_skeleton.get_bone_global_pose(_chest).origin - _chest_rest.origin) * Vector3(0.5, 1.0, 0.5)
	var hold: float = weapon_weight if two_handed else weapon_weight * aim_weight
	if hold < 0.99:
		_clear_hand(weapon_weight * (1.0 - hold))
	var right_in_gun: Transform3D = _hand_in_gun(0, GRIP_POINT, Vector3(0.0, -0.12, -1.0), Vector3.LEFT)
	if hold > 0.001:
		_reach(0, gun * right_in_gun, Vector3(-0.75, -1.0, -0.25), hold)
		var left_in_gun: Transform3D = _hand_in_gun(1, support, Vector3(0.45, 0.1, -0.9), Vector3(0.5, 0.85, 0.0)) if two_handed \
			else _hand_in_gun(1, support + Vector3(-0.012, -0.018, -0.012), Vector3(0.12, -0.2, -0.97), Vector3(0.95, 0.2, 0.1))
		_reach(1, gun * left_in_gun, Vector3(0.65, -1.0, -0.1), hold)
		_close_fingers(1, hold)
	_close_fingers(0, weapon_weight)
	socket.global_transform = _skeleton.global_transform * _skeleton.get_bone_global_pose(_hand[0]) * right_in_gun.affine_inverse()


func _gun_pose() -> Transform3D:
	var aim: Transform3D = AIM_RIFLE if two_handed else AIM_PISTOL
	var tilt: Basis = Basis(Vector3.RIGHT, aim_pitch)
	aim = Transform3D(tilt, AIM_PIVOT + tilt * (aim.origin - AIM_PIVOT))
	aim = aim * Transform3D(Basis(Vector3.RIGHT, _recoil * (0.05 if two_handed else 0.13)), Vector3(0.0, _recoil * 0.008, _recoil * 0.035))
	if not two_handed:
		return aim
	var low: Transform3D = Transform3D(Basis(Vector3.UP, LOW_RIFLE_YAW) * Basis(Vector3.RIGHT, LOW_RIFLE_PITCH), LOW_RIFLE_POSITION)
	return low.interpolate_with(aim, aim_weight)


## Dónde va la muñeca respecto al arma para que la palma cierre sobre `point`.
func _hand_in_gun(side: int, point: Vector3, fingers: Vector3, palm: Vector3) -> Transform3D:
	var f: Vector3 = fingers.normalized()
	var n: Vector3 = (palm - f * palm.dot(f)).normalized()
	return Transform3D(_hand_basis(side, fingers, palm), point - f * 0.08 - n * 0.032)


## Giro de la mano con los dedos hacia `fingers` y la palma hacia `palm`.
func _hand_basis(side: int, fingers: Vector3, palm: Vector3) -> Basis:
	var f: Vector3 = fingers.normalized()
	var n: Vector3 = (palm - f * palm.dot(f)).normalized()
	var thumb: Vector3 = f.cross(n) * (1.0 if side == 0 else -1.0)
	return Basis(f, n, thumb) * _hand_axes[side].inverse()


## Sin apuntar, la mano armada no se mete en el muslo ni en el torso.
func _clear_hand(weight: float) -> void:
	var hand: Transform3D = _skeleton.get_bone_global_pose(_hand[0])
	if hand.origin.x <= -HAND_CLEARANCE:
		return
	var elbow: Vector3 = _skeleton.get_bone_global_pose(_lower[0]).origin
	var shoulder: Vector3 = _skeleton.get_bone_global_pose(_upper[0]).origin
	hand.origin.x = -HAND_CLEARANCE
	_reach(0, hand, elbow - (shoulder + hand.origin) * 0.5 + Vector3(-0.06, 0.0, 0.0), weight)


## Brazo: lleva la muñeca a `target` con el codo hacia `pole`.
func _reach(side: int, target: Transform3D, pole: Vector3, weight: float) -> void:
	_bend(_upper[side], _lower[side], _hand[side], target, pole, weight)


## IK analítica de dos huesos: lleva `end_bone` a `target` doblando hacia `pole`.
func _bend(upper_bone: int, lower_bone: int, end_bone: int, target: Transform3D, pole: Vector3, weight: float) -> void:
	var upper: Transform3D = _skeleton.get_bone_global_pose(upper_bone)
	var lower: Transform3D = _skeleton.get_bone_global_pose(lower_bone)
	var hand: Transform3D = _skeleton.get_bone_global_pose(end_bone)
	var upper_length: float = upper.origin.distance_to(lower.origin)
	var lower_length: float = lower.origin.distance_to(hand.origin)
	var goal: Vector3 = hand.origin.lerp(target.origin, weight)
	var to_goal: Vector3 = goal - upper.origin
	var distance: float = clampf(to_goal.length(), absf(upper_length - lower_length) + 0.02, upper_length + lower_length - 0.003)
	var direction: Vector3 = to_goal.normalized()
	var current_pole: Vector3 = lower.origin - (upper.origin + hand.origin) * 0.5
	var bend_to: Vector3 = current_pole.normalized().lerp(pole.normalized(), weight)
	var bend: Vector3 = (bend_to - direction * bend_to.dot(direction)).normalized()
	var along: float = (upper_length * upper_length - lower_length * lower_length + distance * distance) / (2.0 * distance)
	var height: float = sqrt(maxf(upper_length * upper_length - along * along, 0.0))
	var elbow: Vector3 = upper.origin + direction * along + bend * height
	var wrist: Vector3 = upper.origin + direction * distance
	var hand_rotation: Quaternion = hand.basis.get_rotation_quaternion().slerp(target.basis.get_rotation_quaternion(), weight)
	upper.basis = Basis(Quaternion((lower.origin - upper.origin).normalized(), (elbow - upper.origin).normalized())) * upper.basis
	_skeleton.set_bone_global_pose(upper_bone, upper)
	lower = _skeleton.get_bone_global_pose(lower_bone)
	hand = _skeleton.get_bone_global_pose(end_bone)
	lower.basis = Basis(Quaternion((hand.origin - lower.origin).normalized(), (wrist - lower.origin).normalized())) * lower.basis
	_skeleton.set_bone_global_pose(lower_bone, lower)
	hand = _skeleton.get_bone_global_pose(end_bone)
	hand.basis = Basis(hand_rotation)
	_skeleton.set_bone_global_pose(end_bone, hand)


func _close_fingers(side: int, weight: float) -> void:
	var hand: Transform3D = _skeleton.get_bone_global_pose(_hand[side])
	var axes: Basis = hand.basis * _hand_axes[side]
	var straight: Transform3D = hand * _finger_rest[side]
	var closed: Basis = Basis(axes.x.cross(axes.y).normalized(), FINGER_GRIP) * straight.basis
	var pose: Transform3D = _skeleton.get_bone_global_pose(_finger[side])
	pose.basis = Basis(pose.basis.get_rotation_quaternion().slerp(closed.get_rotation_quaternion(), weight))
	_skeleton.set_bone_global_pose(_finger[side], pose)
