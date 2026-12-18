class_name VehicleTaillight
extends OmniLight3D
## Luz roja de freno que ilumina el pavimento y los coches de detrás (nodo
## TaillightOmni de cada vehículo, fuera de ArtRoot, sin sombras).
##
## Como mucho brillan MAX_LIT a la vez, las más cercanas a la cámara. Mientras el coche
## frena se revisa el reparto cada CHECK_INTERVAL s; apagada no procesa nada.

const MAX_LIT: int = 12
const MAX_CAMERA_DISTANCE: float = 45.0
const CHECK_INTERVAL: float = 0.25

static var _lit: Array[VehicleTaillight] = []

var _check_timer: float = 0.0


func _ready() -> void:
	visible = false
	set_process(false)


func _exit_tree() -> void:
	_switch_off()


func _process(delta: float) -> void:
	_check_timer -= delta
	if _check_timer <= 0.0:
		_update_budget()


func set_lit(is_lit: bool) -> void:
	set_process(is_lit)
	if is_lit:
		_update_budget()
	else:
		_switch_off()


func _update_budget() -> void:
	_check_timer = CHECK_INTERVAL
	var distance: float = _get_camera_distance()
	if distance > MAX_CAMERA_DISTANCE:
		_switch_off()
		return
	if visible:
		return
	if _lit.size() >= MAX_LIT:
		var farthest: VehicleTaillight = _lit[0]
		for light: VehicleTaillight in _lit:
			if light._get_camera_distance() > farthest._get_camera_distance():
				farthest = light
		if farthest._get_camera_distance() <= distance:
			return
		farthest._switch_off()
	visible = true
	_lit.append(self)


func _switch_off() -> void:
	visible = false
	_lit.erase(self)


func _get_camera_distance() -> float:
	var camera: Camera3D = get_viewport().get_camera_3d()
	return camera.global_position.distance_to(global_position) if camera != null else 0.0
