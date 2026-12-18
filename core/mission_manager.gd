class_name MissionManager
extends Node3D
## Mini-misiones (Sprint 5). Misión de prueba: "Encargo en el Centro".
##
##   1. IDLE        → solo se ve el marcador de inicio (amarillo). Pisarlo (a pie o
##                    conduciendo) inicia la misión.
##   2. TO_PICKUP   → llegar al punto de recogida A antes de pickup_time_limit s.
##   3. TO_DROPOFF  → llevar el paquete al punto de entrega B (dropoff_time_limit
##                    s; 0 = sin límite). Al llegar cobra `reward`.
##   4. COOLDOWN    → restart_delay s después (de éxito o fracaso) vuelve el
##                    marcador de inicio para repetirla.
## Falla si se acaba el tiempo o si arrestan al jugador (EventBus.player_busted).
##
## Emite en EventBus: mission_target_changed (marcador activo), mission_started, mission_objective_changed,
## mission_timer_updated (una vez por segundo), mission_completed y mission_failed.
## El dinero lo suma GameManager.add_money(); el HUD solo escucha señales.
##
## No es un Autoload: es un nodo del nivel. Sus marcadores se asignan por @export
## (en la escena son sus hijos):
##   MissionManager (Node3D, este script)
##   ├── StartMarker   (mission_marker.tscn) → start_marker
##   ├── PickupMarker  (mission_marker.tscn) → pickup_marker
##   └── DropoffMarker (mission_marker.tscn) → dropoff_marker

enum Stage { IDLE, TO_PICKUP, TO_DROPOFF, COOLDOWN }

const NO_TIME_LIMIT: int = -1

@export var start_marker: MissionMarker
@export var pickup_marker: MissionMarker
@export var dropoff_marker: MissionMarker

@export_group("Misión")
@export var mission_title: String = "Encargo en el Centro"
@export var pickup_objective: String = "Ve al punto de recogida A"
@export var dropoff_objective: String = "Lleva el paquete al punto de entrega B"
@export var pickup_time_limit: float = 45.0
## 0 = sin límite de tiempo para la entrega.
@export var dropoff_time_limit: float = 60.0
@export var reward: int = 300
@export var restart_delay: float = 5.0

var _stage: Stage = Stage.IDLE
var _time_left: float = 0.0
var _has_time_limit: bool = false
var _last_whole_second: int = NO_TIME_LIMIT
var _cooldown: float = 0.0


func _ready() -> void:
	for marker: MissionMarker in [start_marker, pickup_marker, dropoff_marker]:
		marker.player_reached.connect(_on_marker_reached)
	EventBus.player_busted.connect(_on_player_busted)
	_enter_idle.call_deferred()  # Diferido: el HUD (minimapa) se crea después.


func _process(delta: float) -> void:
	match _stage:
		Stage.TO_PICKUP, Stage.TO_DROPOFF:
			if not _has_time_limit:
				return
			_time_left -= delta
			if _time_left <= 0.0:
				_fail("Se acabó el tiempo")
				return
			_emit_timer()
		Stage.COOLDOWN:
			_cooldown -= delta
			if _cooldown <= 0.0:
				_enter_idle()


func get_stage() -> Stage:
	return _stage


func is_mission_active() -> bool:
	return _stage == Stage.TO_PICKUP or _stage == Stage.TO_DROPOFF


## Segundos que quedan del objetivo actual (-1 si no hay límite o no hay misión).
func get_time_left() -> float:
	return _time_left if is_mission_active() and _has_time_limit else float(NO_TIME_LIMIT)


func _enter_idle() -> void:
	_stage = Stage.IDLE
	start_marker.set_active(true)
	pickup_marker.set_active(false)
	dropoff_marker.set_active(false)
	EventBus.mission_target_changed.emit(start_marker)


func _on_marker_reached(marker: MissionMarker) -> void:
	if marker == start_marker and _stage == Stage.IDLE:
		_stage = Stage.TO_PICKUP
		start_marker.set_active(false)
		pickup_marker.set_active(true)
		EventBus.mission_target_changed.emit(pickup_marker)
		EventBus.mission_started.emit(mission_title, pickup_objective)
		_start_timer(pickup_time_limit)
	elif marker == pickup_marker and _stage == Stage.TO_PICKUP:
		_stage = Stage.TO_DROPOFF
		pickup_marker.set_active(false)
		dropoff_marker.set_active(true)
		EventBus.mission_target_changed.emit(dropoff_marker)
		EventBus.mission_objective_changed.emit(dropoff_objective)
		_start_timer(dropoff_time_limit)
	elif marker == dropoff_marker and _stage == Stage.TO_DROPOFF:
		dropoff_marker.set_active(false)
		GameManager.add_money(reward)
		EventBus.mission_completed.emit(reward)
		_enter_cooldown()


func _start_timer(time_limit: float) -> void:
	_has_time_limit = time_limit > 0.0
	_time_left = time_limit
	_last_whole_second = NO_TIME_LIMIT - 1  # Fuerza la primera emisión.
	if _has_time_limit:
		_emit_timer()
	else:
		EventBus.mission_timer_updated.emit(NO_TIME_LIMIT)


func _emit_timer() -> void:
	var whole_seconds: int = ceili(_time_left)
	if whole_seconds != _last_whole_second:
		_last_whole_second = whole_seconds
		EventBus.mission_timer_updated.emit(whole_seconds)


func _fail(reason: String) -> void:
	pickup_marker.set_active(false)
	dropoff_marker.set_active(false)
	EventBus.mission_failed.emit(reason)
	_enter_cooldown()


func _enter_cooldown() -> void:
	_stage = Stage.COOLDOWN
	_cooldown = restart_delay
	EventBus.mission_target_changed.emit(null)


func _on_player_busted(reason: String, _fine: int) -> void:
	if is_mission_active():
		_fail("Te arrestaron" if reason.contains("ARRESTADO") else "Quedaste herido")
