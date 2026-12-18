class_name HumanoidRagdoll
extends PhysicalBoneSimulator3D
## Cuerpo físico de una persona: 14 PhysicalBone3D creados una sola vez (los crea HumanoidBody) y
## fuera del espacio físico mientras no se usan (process_mode desactivado = sin coste).
##
## Los huesos chocan con el mundo y los vehículos, pero nadie choca contra ellos (capa 0): un
## cuerpo en el suelo no frena un coche ni para una bala.

## hueso, radio (m), hueso donde termina ("" = usa el largo), largo, masa (kg), articulación.
enum Link { FREE, CONE, HINGE }
const PARTS: Array[Array] = [
	["Hips", 0.12, "", 0.14, 13.0, Link.FREE, 0.0, 0.0],
	["Spine", 0.12, "Chest", 0.0, 10.0, Link.CONE, 11.0, 12.0],
	["Chest", 0.13, "", 0.2, 16.0, Link.CONE, 11.0, 12.0],
	["Head", 0.095, "", 0.2, 5.0, Link.CONE, 35.0, 35.0],
	["LeftUpperArm", 0.045, "LeftLowerArm", 0.0, 2.4, Link.CONE, 75.0, 40.0],
	["LeftLowerArm", 0.038, "", 0.34, 1.8, Link.HINGE, 0.0, 135.0],
	["RightUpperArm", 0.045, "RightLowerArm", 0.0, 2.4, Link.CONE, 75.0, 40.0],
	["RightLowerArm", 0.038, "", 0.34, 1.8, Link.HINGE, 0.0, 135.0],
	["LeftUpperLeg", 0.07, "LeftLowerLeg", 0.0, 8.0, Link.CONE, 36.0, 20.0],
	["LeftLowerLeg", 0.05, "LeftFoot", 0.0, 4.0, Link.HINGE, 0.0, 130.0],
	["RightUpperLeg", 0.07, "RightLowerLeg", 0.0, 8.0, Link.CONE, 36.0, 20.0],
	["RightLowerLeg", 0.05, "RightFoot", 0.0, 4.0, Link.HINGE, 0.0, 130.0],
	["LeftFoot", 0.038, "", 0.18, 1.2, Link.CONE, 25.0, 10.0],
	["RightFoot", 0.038, "", 0.18, 1.2, Link.CONE, 25.0, 10.0],
]

var _skeleton: Skeleton3D
var _bodies: Array[PhysicalBone3D] = []
var _bones: PackedInt32Array = PackedInt32Array()


func build(skeleton: Skeleton3D) -> void:
	_skeleton = skeleton
	for part: Array in PARTS:
		var bone_name: String = part[0] as String
		var bone: int = skeleton.find_bone(bone_name)
		var radius: float = part[1] as float
		var length: float = part[3] as float
		if part[2] != "":
			length = skeleton.get_bone_rest(skeleton.find_bone(part[2] as String)).origin.length()
		var body: PhysicalBone3D = PhysicalBone3D.new()
		body.name = "Fisico" + bone_name
		body.set(&"bone_name", bone_name)
		body.body_offset = Transform3D(Basis.IDENTITY, Vector3(0.0, length * 0.5, 0.0))
		body.mass = part[4] as float
		body.friction = 0.9
		body.linear_damp = 0.15
		body.angular_damp = 2.5
		body.collision_layer = 0
		body.collision_mask = PhysicsLayers.WORLD | PhysicsLayers.VEHICLES
		body.disable_mode = CollisionObject3D.DISABLE_MODE_REMOVE
		_set_joint(body, part[5] as Link, part[6] as float, part[7] as float, bone_name)
		var capsule: CapsuleShape3D = CapsuleShape3D.new()
		capsule.radius = radius
		capsule.height = maxf(length + radius, radius * 2.01)
		var shape: CollisionShape3D = CollisionShape3D.new()
		shape.shape = capsule
		body.add_child(shape)
		add_child(body)
		_bodies.append(body)
		_bones.append(bone)
	active = false
	process_mode = Node.PROCESS_MODE_DISABLED


## Los huesos del perfil crecen hacia su +Y. El cono de Godot gira sobre X y la bisagra sobre Z.
func _set_joint(body: PhysicalBone3D, link: Link, swing: float, limit: float, bone_name: String) -> void:
	match link:
		Link.CONE:
			body.joint_type = PhysicalBone3D.JOINT_TYPE_CONE
			body.joint_rotation = Vector3(0.0, 0.0, PI * 0.5)
			body.set(&"joint_constraints/swing_span", swing)
			body.set(&"joint_constraints/twist_span", limit)
		Link.HINGE:
			body.joint_type = PhysicalBone3D.JOINT_TYPE_HINGE
			# Rodilla: dobla hacia atrás. Codo: hacia delante (en la pose en T, sobre la vertical).
			var rest: Basis = _skeleton.get_bone_global_rest(_skeleton.find_bone(bone_name)).basis.orthonormalized()
			var axis: Vector3 = Vector3.RIGHT
			if bone_name.ends_with("Arm"):
				axis = Vector3.DOWN if bone_name.begins_with("Left") else Vector3.UP
			var z: Vector3 = rest.inverse() * axis
			var y: Vector3 = Vector3.UP
			body.joint_rotation = Basis(y.cross(z).normalized(), y, z).orthonormalized().get_euler()
			body.set(&"joint_constraints/angular_limit_enabled", true)
			# La bisagra de Godot cuenta el ángulo al revés que el giro del hueso.
			body.set(&"joint_constraints/angular_limit_lower", -limit)
			body.set(&"joint_constraints/angular_limit_upper", 0.0)


## `velocity`: la que llevaba la persona. `push`: cambio de velocidad (m/s) del golpe, que se reparte
## con más fuerza cerca de `height` (m sobre los pies; 0.5 = defensa de un coche, 1.2 = una bala).
func start(velocity: Vector3, push: Vector3, height: float) -> void:
	process_mode = Node.PROCESS_MODE_INHERIT
	active = true
	var to_world: Transform3D = _skeleton.global_transform
	for index: int in _bodies.size():
		_bodies[index].global_transform = to_world * _skeleton.get_bone_global_pose(_bones[index]) * _bodies[index].body_offset
	physical_bones_start_simulation()
	var ground: float = to_world.origin.y
	for index: int in _bodies.size():
		var body: PhysicalBone3D = _bodies[index]
		var near: float = exp(-pow((body.global_position.y - ground - height) / 0.45, 2.0))
		body.linear_velocity = velocity + push * (0.45 + 0.75 * near)
		body.angular_velocity = Vector3.UP.cross(push) * (0.35 if height > 0.8 else -0.35)
		if height > 0.8:
			body.linear_velocity += _get_buckle(index, to_world.basis.z)


## Al recibir un tiro las piernas ceden: rodillas adelante, cadera abajo.
func _get_buckle(index: int, front: Vector3) -> Vector3:
	var bone_name: String = PARTS[index][0] as String
	if bone_name.ends_with("UpperLeg"):
		return front * 1.6 + Vector3.DOWN * 0.8
	if bone_name.ends_with("LowerLeg"):
		return front * 0.6
	if bone_name == "Hips" or bone_name == "Spine":
		return Vector3.DOWN * 1.4
	return Vector3.ZERO


func stop() -> void:
	if is_simulating_physics():
		physical_bones_stop_simulation()
	active = false
	process_mode = Node.PROCESS_MODE_DISABLED


func get_hips_position() -> Vector3:
	return _bodies[0].global_position


func get_speed() -> float:
	var fastest: float = 0.0
	for body: PhysicalBone3D in _bodies:
		fastest = maxf(fastest, body.linear_velocity.length_squared())
	return sqrt(fastest)


## Transformación global de cada hueso simulado.
func get_bone_transforms() -> Dictionary[int, Transform3D]:
	var result: Dictionary[int, Transform3D] = {}
	for index: int in _bodies.size():
		result[_bones[index]] = (_bodies[index].global_transform * _bodies[index].body_offset.affine_inverse()).orthonormalized()
	return result
