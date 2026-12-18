extends SceneTree
## Asigna el asfalto y la losa de las calles vestidas al suelo de una zona. No toca mallas ni colisiones.
##    godot --headless --path . -s res://tools/suelo_zona.gd -- zone_02_cuestas

const MATERIALS: Dictionary[String, String] = {
	"Asfalto_": "res://assets/materials/streets/asfalto_escaneado.tres",
	"Tierra_": "res://assets/materials/world/pasto_suelo.tres",
	"Banquetas_": "res://assets/materials/streets/calles_suelo_banqueta.tres",
}


func _init() -> void:
	_run.call_deferred()  # los Autoloads ya están cargados


func _run() -> void:
	var path: String = "res://world/santa_monica/%s.tscn" % OS.get_cmdline_user_args()[0]
	var zone: Node = (load(path) as PackedScene).instantiate(PackedScene.GEN_EDIT_STATE_MAIN)
	var count: int = 0
	for child: Node in zone.get_node("Suelo/ArtRoot").get_children():
		var mesh_node: MeshInstance3D = child as MeshInstance3D
		if mesh_node == null:
			continue
		for prefix: String in MATERIALS:
			if mesh_node.name.begins_with(prefix):
				mesh_node.material_override = load(MATERIALS[prefix]) as Material
				count += 1
	var packed: PackedScene = PackedScene.new()
	packed.pack(zone)
	var uid: int = ResourceLoader.get_resource_uid(path)
	var error: Error = ResourceSaver.save(packed, path)
	if uid != ResourceUID.INVALID_ID:
		ResourceSaver.set_uid(path, uid)  # el nivel la referencia por UID
	print("suelo de %s: %d mallas, guardado %s" % [path.get_file(), count, error_string(error)])
	zone.free()
	quit(0 if error == OK else 1)
