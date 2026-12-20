class_name DetailRanges
extends Node
## Distancias a las que aparece y desaparece cada objeto del mundo (visibility_range), sin saltos.
##
## Las escenas y los .import traen distancias base (45 m para las fachadas, 80 m para la plaza…) y
## cortes secos. Aquí, una sola vez al cargar y cada vez que cambia la calidad gráfica, se alejan
## según `near_scale` / `far_scale` y se funden:
## - Relevo entre detalle y versión lejana (nodos hermanos: uno acaba donde empieza el otro): la
##   lejana entra antes, ya opaca, y la de detalle se desvanece encima. Nunca se ve un hueco.
## - Objetos sueltos (puertas, bancas, coches, personas): se desvanecen al llegar a su límite.
##
## Lo crea GraphicsSettings, que llama a apply(). Personas y vehículos no entran: ponen sus
## distancias y llaman a soften() al crearse (HumanoidBody, VehicleArt). El pasto y los chorros de
## las fuentes tampoco: se desvanecen en su shader.

## Desde esta distancia base se usa far_scale.
const MIN_FAR: float = 100.0
## Metros que dura el fundido de un relevo, y parte de la distancia en los objetos sueltos.
const BLEND: float = 9.0
const SOLO_BLEND: float = 0.14
## La distancia se mide al centro de cada malla: el de la lejana no coincide justo con el de la cercana.
const CENTER_SLACK: float = 2.5
## Nodo que pone tools/sembrar_pasto.gd.
const GRASS_HOLDER: StringName = &"PastoSembrado"


class Entry:
	var node: GeometryInstance3D
	var begin: float
	var end: float
	## Detalle con versión lejana al lado, o versión lejana de algo.
	var is_paired: bool


var _ranges: Array[Entry] = []


## Guarda las distancias base de todo lo que cuelga de `root`.
func collect(root: Node) -> void:
	_ranges.clear()
	var ends: Dictionary[Node, PackedFloat32Array] = {}
	var begins: Dictionary[Node, PackedFloat32Array] = {}
	for child: Node in root.find_children("*", "GeometryInstance3D", true, false):
		var node: GeometryInstance3D = child as GeometryInstance3D
		if node.visibility_range_begin <= 0.0 and node.visibility_range_end <= 0.0 or _fades_alone(node, root):
			continue
		var entry: Entry = Entry.new()
		entry.node = node
		entry.begin = node.visibility_range_begin
		entry.end = node.visibility_range_end
		_ranges.append(entry)
		var parent: Node = node.get_parent()
		if entry.begin > 0.0:
			begins.get_or_add(parent, PackedFloat32Array()).append(entry.begin)
		else:
			ends.get_or_add(parent, PackedFloat32Array()).append(entry.end)
	for entry: Entry in _ranges:
		var others: Dictionary[Node, PackedFloat32Array] = ends if entry.begin > 0.0 else begins
		var edge: float = entry.begin if entry.begin > 0.0 else entry.end
		var parent: Node = entry.node.get_parent()
		entry.is_paired = others.has(parent) and others[parent].has(edge)


func apply(near_scale: float, far_scale: float) -> void:
	for entry: Entry in _ranges:
		if not is_instance_valid(entry.node):
			continue
		var node: GeometryInstance3D = entry.node
		if entry.begin > 0.0:
			# Las fusionadas (Lejanas_N) no tienen pareja: solo se alejan lo mismo que sus edificios.
			var step: float = _get_step(entry.begin, near_scale)
			node.visibility_range_begin = entry.begin + step - (BLEND + CENTER_SLACK if entry.is_paired else 0.0)
			node.visibility_range_begin_margin = 0.0
		if entry.end <= 0.0:
			continue
		if entry.begin <= 0.0 and entry.is_paired:
			node.visibility_range_end = entry.end + _get_step(entry.end, near_scale)
			_fade(node, BLEND)
		else:
			node.visibility_range_end = entry.end * (far_scale if entry.end > MIN_FAR else near_scale)
			soften(node)


static func _fades_alone(node: Node, root: Node) -> bool:
	if node is FountainJets or node is CPUParticles3D or node.get_parent().name == GRASS_HOLDER:
		return true
	var ancestor: Node = node.get_parent()
	while ancestor != null and ancestor != root:
		if ancestor is PhysicsBody3D and not (ancestor is StaticBody3D and not ancestor is AnimatableBody3D):
			return true
		ancestor = ancestor.get_parent()
	return false


## Fundido al llegar al límite de distancia que ya tiene el nodo.
static func soften(node: GeometryInstance3D) -> void:
	if node.visibility_range_end > 0.0:
		_fade(node, node.visibility_range_end * SOLO_BLEND)


static func _fade(node: GeometryInstance3D, blend: float) -> void:
	node.visibility_range_end_margin = blend
	node.visibility_range_fade_mode = GeometryInstance3D.VISIBILITY_RANGE_FADE_SELF


## Metros que se aleja un relevo. Todos los de una fachada (45 m) y su fusionada avanzan igual.
static func _get_step(edge: float, near_scale: float) -> float:
	return minf(edge, 45.0) * (near_scale - 1.0)
