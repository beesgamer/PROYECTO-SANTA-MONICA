class_name ArtUtils
extends RefCounted
## Búsqueda de piezas dentro de un ArtRoot por nombre. Ningún script guarda rutas a
## las mallas: si el modelo trae la pieza se usa y, si no, se ignora. Así un .glb
## sustituye al arte provisional sin tocar código (ver res://docs/ART_PIPELINE.md).


## Mallas bajo `root` cuyo nombre encaja con `pattern` (p. ej. "Taillight*").
static func find_meshes(root: Node, pattern: String) -> Array[MeshInstance3D]:
	var meshes: Array[MeshInstance3D] = []
	for node: Node in root.find_children(pattern, "MeshInstance3D", true, false):
		meshes.append(node as MeshInstance3D)
	return meshes


## Para lo que se mueve o aparece y desaparece: recibe la luz de SDFGI pero no entra en su
## volumen. Con el modo estático (el de por defecto) cada coche dejaría sombras fantasma y
## obligaría a recalcularlo. Llamarlo al final de _ready(), con las piezas ya creadas.
static func set_dynamic_gi(root: Node) -> void:
	var own: GeometryInstance3D = root as GeometryInstance3D
	if own != null:
		own.gi_mode = GeometryInstance3D.GI_MODE_DYNAMIC
	for node: Node in root.find_children("*", "GeometryInstance3D", true, false):
		(node as GeometryInstance3D).gi_mode = GeometryInstance3D.GI_MODE_DYNAMIC


## Primer Node3D bajo `root` con ese nombre exacto, o null.
static func find_node3d(root: Node, node_name: String) -> Node3D:
	return root.find_child(node_name, true, false) as Node3D
