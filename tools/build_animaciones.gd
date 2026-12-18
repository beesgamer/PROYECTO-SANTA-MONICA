extends SceneTree
## Biblioteca y árboles de animación de las personas, a partir de la captura de movimiento ya
## adaptada (tools/animaciones/retarget.py → clips.json).
##   godot --headless --path . -s res://tools/build_animaciones.gd
## Escribe assets/animations/persona_anims.res y persona_arbol_{a,b}.tres (b = andar y reposo de mujer).
## Las pistas usan los nombres de SkeletonProfileHumanoid: sirven para cualquier modelo importado
## con ese perfil.

const CLIPS: String = "res://tools/animaciones/clips.json"
const OUT: String = "res://assets/animations/"
const SKELETON: String = "Skeleton3D"
const PARENTS: Dictionary[String, String] = {
	"Spine": "Hips", "Chest": "Spine", "Neck": "Chest", "Head": "Neck",
	"LeftUpperArm": "Chest", "LeftLowerArm": "LeftUpperArm", "LeftHand": "LeftLowerArm", "LeftMiddleProximal": "LeftHand",
	"RightUpperArm": "Chest", "RightLowerArm": "RightUpperArm", "RightHand": "RightLowerArm", "RightMiddleProximal": "RightHand",
	"LeftUpperLeg": "Hips", "LeftLowerLeg": "LeftUpperLeg", "LeftFoot": "LeftLowerLeg",
	"RightUpperLeg": "Hips", "RightLowerLeg": "RightUpperLeg", "RightFoot": "RightLowerLeg",
}
## Dedos relajados (rad) que cuelgan de la mano.
const FINGER_CURL: float = 0.55
## Brazos algo separados del tronco: el actor iba en malla y los personajes llevan ropa.
const ARM_OPEN: float = 0.07
const UPPER_BODY: PackedStringArray = ["Spine", "Chest", "Neck", "Head", "LeftUpperArm", "LeftLowerArm", "LeftHand", "RightUpperArm", "RightLowerArm", "RightHand"]
const TORSO: PackedStringArray = ["Spine", "Chest"]

var _rest: Dictionary[String, Quaternion] = {}


func _init() -> void:
	var model: Node = (load("res://assets/models/people/persona_male.glb") as PackedScene).instantiate()
	var skeleton: Skeleton3D = model.find_children("*", "Skeleton3D", true, false)[0] as Skeleton3D
	for bone: int in skeleton.get_bone_count():
		_rest[skeleton.get_bone_name(bone)] = skeleton.get_bone_global_rest(bone).basis.get_rotation_quaternion()
	model.free()
	var data: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(CLIPS)) as Dictionary
	var bones: Array = data["huesos"] as Array
	var clips: Dictionary = data["clips"] as Dictionary
	var library: AnimationLibrary = AnimationLibrary.new()
	var gait: Dictionary = {}
	for clip_name: String in clips:
		var clip: Dictionary = clips[clip_name] as Dictionary
		library.add_animation(clip_name, _build_clip(clip, bones))
		if clip.has("ciclo"):
			var velocity: Array = clip["velocidad"] as Array
			gait[clip_name] = Vector3(-float(velocity[0]), float(velocity[1]), float(clip["ciclo"]))
	library.set_meta(&"pasos", gait)  # derecha, adelante (m/s) y segundos por ciclo del actor
	library.set_meta(&"cabeza_tumbado", float((clips["levantarse"] as Dictionary)["cabeza"]))  # rumbo de la cabeza al empezar a levantarse
	_save(library, OUT + "persona_anims.res")
	for variant: Array in [["a", "caminar", "reposo"], ["b", "caminar_b", "reposo_b"]]:
		_save(_build_tree(gait, variant[1] as String, variant[2] as String), OUT + "persona_arbol_%s.tres" % variant[0])
	print("animaciones: ", library.get_animation_list())
	quit()


func _save(resource: Resource, path: String) -> void:
	var error: Error = ResourceSaver.save(resource, path)
	if error != OK:
		push_error("No se pudo guardar %s" % path)


func _build_clip(clip: Dictionary, bones: Array) -> Animation:
	var animation: Animation = Animation.new()
	animation.length = float(clip["largo"])
	animation.loop_mode = Animation.LOOP_LINEAR if bool(clip["bucle"]) else Animation.LOOP_NONE
	var rotations: Array = clip["q"] as Array
	var positions: Array = clip["p"] as Array
	var last: int = rotations.size() - 1
	var tracks: Dictionary[String, int] = {}
	for bone: String in _rest:
		tracks[bone] = animation.add_track(Animation.TYPE_ROTATION_3D)
		animation.track_set_path(tracks[bone], NodePath("%s:%s" % [SKELETON, bone]))
	var hips: int = animation.add_track(Animation.TYPE_POSITION_3D)
	animation.track_set_path(hips, NodePath(SKELETON + ":Hips"))
	var previous: Dictionary[String, Quaternion] = {}
	for key: int in last + 1:
		var time: float = animation.length * key / last
		var frame: Array = rotations[key] as Array
		var global: Dictionary[String, Quaternion] = {}
		for index: int in bones.size():
			var q: Array = frame[index] as Array
			var bone: String = bones[index] as String
			var delta: Quaternion = Quaternion(float(q[0]), float(q[1]), float(q[2]), float(q[3])).normalized()
			if bone.ends_with("Arm"):
				delta = Quaternion(Vector3.BACK, ARM_OPEN if bone.begins_with("Left") else -ARM_OPEN) * delta
			global[bone] = delta * _rest[bone]
			if bone.ends_with("Hand"):
				var side: String = bone.trim_suffix("Hand")
				var curl: Quaternion = Quaternion(Vector3.BACK, -FINGER_CURL if side == "Left" else FINGER_CURL)
				global[side + "MiddleProximal"] = delta * curl * _rest[side + "MiddleProximal"]
		for bone: String in global:
			var local: Quaternion = global[bone]
			if PARENTS.has(bone):
				local = (global[PARENTS[bone]].inverse() * local).normalized()
			if previous.has(bone) and previous[bone].dot(local) < 0.0:
				local = -local
			previous[bone] = local
			animation.rotation_track_insert_key(tracks[bone], time, local)
		var p: Array = positions[key] as Array
		animation.position_track_insert_key(hips, time, Vector3(float(p[0]), float(p[1]), float(p[2])))
	return animation


func _clip(clip_name: String) -> AnimationNodeAnimation:
	var node: AnimationNodeAnimation = AnimationNodeAnimation.new()
	node.animation = StringName(clip_name)
	return node


## reposo ─┐
## pasos → cadencia → mover → torso (apuntar) → impacto (susto) → [suelo] estado → aterrizaje → salida
##                                                     salto → [aire]   levantarse → [levantarse]
func _build_tree(gait: Dictionary, walk: String, idle: String) -> AnimationNodeBlendTree:
	var steps: AnimationNodeBlendSpace2D = AnimationNodeBlendSpace2D.new()
	steps.min_space = Vector2(-3.5, -3.5)
	steps.max_space = Vector2(3.5, 6.5)
	steps.x_label = "derecha m/s"
	steps.y_label = "adelante m/s"
	steps.sync = true
	for clip_name: String in [walk, "trotar", "correr", "atras", "atras_trote", "lado_der", "lado_izq", "lado_der_trote", "lado_izq_trote"]:
		var velocity: Vector3 = gait[clip_name] as Vector3
		steps.add_blend_point(_clip(clip_name), Vector2(velocity.x, velocity.y), -1, StringName(clip_name))
	var tree: AnimationNodeBlendTree = AnimationNodeBlendTree.new()
	tree.add_node(&"pasos", steps, Vector2(0, 200))
	tree.add_node(&"cadencia", AnimationNodeTimeScale.new(), Vector2(200, 200))
	tree.add_node(&"reposo", _clip(idle), Vector2(200, 0))
	tree.add_node(&"mover", AnimationNodeBlend2.new(), Vector2(400, 100))
	tree.add_node(&"apuntar", _clip("apuntar"), Vector2(400, 300))
	tree.add_node(&"torso", _filtered(AnimationNodeBlend2.new(), TORSO), Vector2(600, 100))
	tree.add_node(&"susto", _clip("susto"), Vector2(600, 300))
	var flinch: AnimationNodeOneShot = AnimationNodeOneShot.new()
	flinch.fadein_time = 0.08
	flinch.fadeout_time = 0.35
	tree.add_node(&"impacto", _filtered(flinch, UPPER_BODY), Vector2(800, 100))
	tree.add_node(&"salto", _clip("salto"), Vector2(800, 300))
	tree.add_node(&"salto_ritmo", AnimationNodeTimeScale.new(), Vector2(1000, 300))
	tree.add_node(&"levantarse", _clip("levantarse"), Vector2(1000, 450))
	var state: AnimationNodeTransition = AnimationNodeTransition.new()
	state.input_count = 3
	for index: int in 3:
		state.set("input_%d/name" % index, ["suelo", "aire", "levantarse"][index])
		state.set_input_reset(index, index != 0)
	state.xfade_time = 0.14
	tree.add_node(&"estado", state, Vector2(1200, 200))
	tree.add_node(&"aterrizar", _clip("aterrizar"), Vector2(1200, 400))
	var landing: AnimationNodeOneShot = AnimationNodeOneShot.new()
	landing.fadein_time = 0.06
	landing.fadeout_time = 0.3
	tree.add_node(&"aterrizaje", landing, Vector2(1400, 200))
	for link: Array in [["cadencia", 0, "pasos"], ["mover", 0, "reposo"], ["mover", 1, "cadencia"], ["torso", 0, "mover"], ["torso", 1, "apuntar"],
			["impacto", 0, "torso"], ["impacto", 1, "susto"], ["salto_ritmo", 0, "salto"], ["estado", 0, "impacto"], ["estado", 1, "salto_ritmo"], ["estado", 2, "levantarse"],
			["aterrizaje", 0, "estado"], ["aterrizaje", 1, "aterrizar"], ["output", 0, "aterrizaje"]]:
		tree.connect_node(StringName(link[0] as String), int(link[1]), StringName(link[2] as String))
	return tree


func _filtered(node: AnimationNode, bones: PackedStringArray) -> AnimationNode:
	node.filter_enabled = true
	for bone: String in bones:
		node.set_filter_path(NodePath("%s:%s" % [SKELETON, bone]), true)
	return node
