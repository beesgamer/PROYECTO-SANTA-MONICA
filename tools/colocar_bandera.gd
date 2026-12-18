extends SceneTree
## Pone la bandera de tela (entities/world/flag_cloth.gd) en el asta del Teatro del Pueblo.
## Lee la posición del asta de datos/calle_teatro.json. Se puede repetir: sustituye la anterior.
##   godot --headless --path . -s res://tools/colocar_bandera.gd
## Ejecutar después de place_calle.gd -- teatro (que trae el mástil sin tela).

const ZONE: String = "res://world/santa_monica/zone_01_centro.tscn"
const DATA: String = "res://tools/la_piedad/datos/calle_teatro.json"
const MAST: float = 15.5  # igual que MAST en build_calle_teatro.py


func _init() -> void:
	var data: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(DATA))
	var asta: Dictionary = data["asta"]
	var p: Array = asta["p"]
	var yaw: float = float(asta["yaw"])
	var zone: Node3D = (load(ZONE) as PackedScene).instantiate() as Node3D
	var parent: Node3D = zone.get_node("Suelo/ArtRoot/Calle_teatro") as Node3D
	var old: Node = parent.get_node_or_null("Bandera")
	if old != null:
		parent.remove_child(old)
		old.free()
	var flag: MeshInstance3D = MeshInstance3D.new()
	flag.name = "Bandera"
	flag.set_script(load("res://entities/world/flag_cloth.gd"))
	var basis: Basis = Basis(Vector3.UP, yaw)
	flag.transform = Transform3D(basis, Vector3(float(p[0]), float(p[1]), float(p[2])) + basis * Vector3(0.08, MAST - 0.25, 0.0))
	parent.add_child(flag)
	flag.owner = zone
	var packed: PackedScene = PackedScene.new()
	packed.pack(zone)
	ResourceSaver.save(packed, ZONE)
	print("bandera en ", flag.position)
	quit()
