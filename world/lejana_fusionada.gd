@tool
class_name LejanaFusionada
extends MeshInstance3D
## Versión lejana de varios edificios vecinos de una calle en una sola malla (un draw call en vez de uno
## por edificio). La crea tools/fusionar_lejanas.gd; los edificios siguen siendo instancias sueltas.
##
## Usa el HLOD de Godot: esta malla es la `visibility_parent` de los *Lejos de sus edificios, así que el
## motor los oculta mientras ella se ve (a partir de visibility_range_begin) y los devuelve al acercarse.

## Nombres de los edificios fusionados (hermanos de este nodo).
@export var buildings: PackedStringArray = PackedStringArray()


func _ready() -> void:
	for building_name: String in buildings:
		var building: Node = get_parent().get_node_or_null(NodePath(building_name))
		if building == null:
			continue
		for child: Node in building.get_children():
			var far_mesh: MeshInstance3D = child as MeshInstance3D
			if far_mesh != null and String(far_mesh.name).ends_with("Lejos"):
				far_mesh.visibility_parent = far_mesh.get_path_to(self)
