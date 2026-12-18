class_name PoliceSedan
extends SedanBase
## Patrulla robada que conduce el jugador: un SedanBase con arte de policía y sirena.
##
## La sirena se alterna con EventBus.action_siren_pressed (tecla H, L3 o botón táctil)
## mientras la conduce el jugador, y se apaga al bajar. Encendida, emite
## EventBus.siren_pulse cada PULSE_INTERVAL s: los coches de tráfico que tiene delante
## se apartan. Cada cambio se anuncia con vehicle_siren_changed (botón táctil).
##
## Escena: res://entities/vehicles/police_sedan.tscn (hereda de sedan_base.tscn). Su
## arte vive en PoliceArtRoot; el ArtRoot heredado queda oculto. Añade SirenMount.

const PULSE_INTERVAL: float = 0.4

var siren_active: bool = false

var _pulse_timer: float = 0.0

@onready var _siren: SirenLights = $SirenMount


func _ready() -> void:
	super()
	_art.add_mount(_siren)
	EventBus.action_siren_pressed.connect(_on_siren_pressed)


func _physics_process(delta: float) -> void:
	super(delta)
	if not siren_active:
		return
	_pulse_timer -= delta
	if _pulse_timer <= 0.0:
		_pulse_timer = PULSE_INTERVAL
		EventBus.siren_pulse.emit(global_position, -global_basis.z)


func set_siren_active(is_active_now: bool) -> void:
	if is_active_now == siren_active:
		return
	siren_active = is_active_now
	_pulse_timer = 0.0
	_siren.set_active(is_active_now)
	EventBus.vehicle_siren_changed.emit(self, is_active_now)


func _set_driven(is_driven_now: bool) -> void:
	super(is_driven_now)
	if not is_driven_now:
		set_siren_active(false)


func _on_siren_pressed() -> void:
	if is_driven():
		set_siren_active(not siren_active)
