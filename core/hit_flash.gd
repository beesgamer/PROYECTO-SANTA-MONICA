class_name HitFlash
extends RefCounted
## Destello breve de impacto sobre todas las mallas de un ArtRoot. Usa
## material_overlay con materiales compartidos: funciona con cualquier modelo y no
## toca sus materiales.

const DURATION: float = 0.08
const HIT_COLOR: Color = Color(1.0, 1.0, 1.0, 0.85)
const FATAL_COLOR: Color = Color(1.0, 0.1, 0.05, 0.85)

var _meshes: Array[MeshInstance3D] = []
var _time_left: float = 0.0


func _init(art_root: Node3D) -> void:
	_meshes = ArtUtils.find_meshes(art_root, "*")


## Blanco si sobrevive, rojo si el golpe es mortal.
func start(is_fatal: bool) -> void:
	_time_left = DURATION
	_set_overlay(MaterialLibrary.get_flash(FATAL_COLOR if is_fatal else HIT_COLOR))


func update(delta: float) -> void:
	if _time_left <= 0.0:
		return
	_time_left -= delta
	if _time_left <= 0.0:
		_set_overlay(null)


func clear() -> void:
	if _time_left > 0.0:
		_time_left = 0.0
		_set_overlay(null)


func is_active() -> bool:
	return _time_left > 0.0


func _set_overlay(material: Material) -> void:
	for mesh: MeshInstance3D in _meshes:
		mesh.material_overlay = material
