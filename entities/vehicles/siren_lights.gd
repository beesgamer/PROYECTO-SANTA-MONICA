class_name SirenLights
extends Marker3D
## Torreta de sirena (nodo SirenMount, fuera de ArtRoot): alterna sus hijos LightRed y
## LightBlue. La usan PoliceCar y PoliceSedan. Apagada no procesa nada.

const FLASH_INTERVAL: float = 0.18

var _interval: float = FLASH_INTERVAL
var _timer: float = 0.0

@onready var _light_red: Node3D = $LightRed
@onready var _light_blue: Node3D = $LightBlue


func _ready() -> void:
	set_active(false)


func _process(delta: float) -> void:
	_timer -= delta
	if _timer <= 0.0:
		_timer = _interval
		_light_red.visible = not _light_red.visible
		_light_blue.visible = not _light_red.visible


## is_fast: parpadeo doble de rápido (bloqueo policial).
func set_active(is_active_now: bool, is_fast: bool = false) -> void:
	_interval = FLASH_INTERVAL * (0.5 if is_fast else 1.0)
	_timer = _interval
	_light_red.visible = is_active_now
	_light_blue.visible = false
	set_process(is_active_now)


func is_active() -> bool:
	return is_processing()
