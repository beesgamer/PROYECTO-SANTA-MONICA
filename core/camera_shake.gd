class_name CameraShake
extends RefCounted
## Micro-sacudida de una Camera3D. La usan Player y SedanBase con su método
## shake(intensity, duration).
##
## Mueve solo h_offset / v_offset: no toca la transformación de la cámara, así que
## ni el SpringArm3D ni la puntería (WeaponSystem usa global_position y
## global_basis) se ven afectados.

const FREQUENCY_X: float = 71.0
const FREQUENCY_Y: float = 59.0
const EXPLOSION_INTENSITY: float = 0.45
const EXPLOSION_DURATION: float = 0.7
## Distancia (m) a la que una explosión deja de notarse.
const EXPLOSION_RANGE: float = 45.0

var _camera: Camera3D
var _intensity: float = 0.0
var _duration: float = 0.0
var _time_left: float = 0.0
var _phase: float = 0.0


func _init(camera: Camera3D) -> void:
	_camera = camera


## intensity: desplazamiento máximo en metros. Una sacudida más débil que la que
## está en curso se ignora; una más fuerte la sustituye.
func start(intensity: float, duration: float) -> void:
	if intensity <= 0.0 or duration <= 0.0 or intensity < _get_amplitude():
		return
	_intensity = intensity
	_duration = duration
	_time_left = duration
	_phase = randf() * TAU


## Intensidad (m) de la sacudida de una explosión a `distance` metros.
static func get_explosion_intensity(distance: float) -> float:
	return EXPLOSION_INTENSITY * clampf(1.0 - distance / EXPLOSION_RANGE, 0.0, 1.0)


func update(delta: float) -> void:
	if _time_left <= 0.0:
		return
	_time_left -= delta
	if _time_left <= 0.0:
		stop()
		return
	var amplitude: float = _get_amplitude()
	_camera.h_offset = sin(_time_left * FREQUENCY_X + _phase) * amplitude
	_camera.v_offset = sin(_time_left * FREQUENCY_Y + _phase * 2.0) * amplitude


func stop() -> void:
	_time_left = 0.0
	_camera.h_offset = 0.0
	_camera.v_offset = 0.0


func _get_amplitude() -> float:
	if _time_left <= 0.0:
		return 0.0
	var life: float = _time_left / _duration
	return _intensity * life * life
