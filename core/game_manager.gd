extends Node
## Estado global del jugador durante la sesión (Autoload "GameManager").
##
## Es la única fuente de verdad de salud, dinero y estado policial: nadie más los
## modifica. Cada cambio se anuncia en EventBus (player_health_changed,
## player_money_changed, wanted_level_changed, player_busted).
## Quien necesite el valor inicial (p. ej. el HUD) lo lee de las propiedades.
##
## Estado policial:
##   Reporte: un delito solo cuenta si hay testigos (grupo WITNESS_GROUP: peatones,
##   oficiales o patrullas) a menos de WITNESS_RADIUS m del jugador. Sin estrellas
##   tardan REPORT_TIME s en avisar; si el jugador se aleja de todos ellos (o ya no
##   pueden hablar) antes de ese tiempo, el reporte se cancela. Con estrellas, la
##   policía ya está al tanto: los delitos con testigos suman al momento.
##   Calor (heat_points): cada HEAT_PER_STAR puntos dan una estrella (WantedTier). Un
##   mismo reporte da como mucho una. Sin estrellas se enfría poco a poco.
##   get_star_progress() (0..1) es el avance hacia la siguiente estrella.
##   Evasión: si nadie ve al jugador (EventBus.police_sighting) corre una cuenta atrás
##   de evasion_time segundos con is_evading = true. Al llegar a 0 se limpia la
##   búsqueda; si lo vuelven a ver, se reinicia.
##   Arresto: un oficial lo tiene al alcance (EventBus.officer_arrest_contact)
##   arrest_time segundos seguidos; o salud 0 (con o sin estrellas). Cobra la fianza,
##   restaura la salud, limpia la búsqueda y emite player_busted.
##
## Debe cargarse DESPUÉS de EventBus en la lista de Autoloads.
## No declarar class_name aquí: chocaría con el nombre del Autoload.

const STARTING_HEALTH: float = 100.0
const STARTING_MONEY: int = 250
const PLAYER_GROUP: StringName = &"player"

## Niveles de búsqueda. MILITARY_3 está reservado para las oleadas del ejército.
enum WantedTier { NONE = 0, PATROL_1 = 1, PATROL_2 = 2, MILITARY_3 = 3 }

## Nivel más alto que se puede alcanzar por ahora.
const MAX_TIER: WantedTier = WantedTier.PATROL_2
const HEAT_PER_STAR: float = 100.0
const HEAT_PER_SHOT: float = 10.0
const HEAT_PER_MINOR_CRIME: float = 15.0
const HEAT_PER_SERIOUS_CRIME: float = 60.0
const HEAT_PER_PEDESTRIAN_HIT: float = 25.0
## Segundos que se recuerda un avistamiento (cubre el intervalo entre comprobaciones).
const SIGHT_MEMORY: float = 0.5
## Igual para el contacto de arresto: más corto, se emite en cada paso de física.
const ARREST_CONTACT_MEMORY: float = 0.1

const WITNESS_GROUP: StringName = &"witnesses"
const WITNESS_RADIUS: float = 30.0
const REPORT_TIME: float = 3.0
const REPORT_CHECK_INTERVAL: float = 0.25
const SUBTITLE_TIME: float = 3.0
const PROGRESS_STEP: float = 0.02

## Calor que se enfría por segundo mientras no hay estrellas.
var heat_decay_per_second: float = 2.0
## Segundos de evasión sin ser visto para perder la estrella.
var evasion_time: float = 12.0
## Segundos tras ganar la estrella en los que la policía conoce tu posición.
var initial_alert_time: float = 4.0
var arrest_time: float = 1.2
## true mientras se aplica un daño que no causó el jugador (explosión provocada por la
## policía): las víctimas no cuentan como delitos suyos.
var ignores_offenses: bool = false
var bail_fine: int = 100

var health: float = STARTING_HEALTH
var max_health: float = STARTING_HEALTH
var money: int = STARTING_MONEY

var wanted_stars: int = 0
var heat_points: float = 0.0
var evasion_timer: float = 0.0

var _is_evading: bool = false
var _alert_timer: float = 0.0
var _sight_timer: float = 0.0
var _arrest_contact_timer: float = 0.0
var _arrest_timer: float = 0.0
var _bust_pending: bool = false
var _last_progress: float = 0.0
var _report_timer: float = 0.0
var _report_check_timer: float = 0.0
var _report_heat: float = 0.0
var _report_witnesses: Array[Node3D] = []
var _player_vehicle: Node3D = null
var _last_shot_msec: int = -100000


func _ready() -> void:
	EventBus.crime_committed.connect(_on_crime_committed)
	EventBus.weapon_fired.connect(_on_weapon_fired)
	EventBus.pedestrian_hit.connect(_on_pedestrian_hit)
	EventBus.police_sighting.connect(_on_police_sighting)
	EventBus.officer_arrest_contact.connect(_on_officer_arrest_contact)
	EventBus.player_entered_vehicle.connect(_on_player_entered_vehicle)
	EventBus.player_exited_vehicle.connect(_on_player_exited_vehicle)


func _process(delta: float) -> void:
	if _report_timer > 0.0:
		_update_report(delta)
	if wanted_stars == 0:
		heat_points = maxf(heat_points - heat_decay_per_second * delta, 0.0)
		_emit_progress()
		return

	_alert_timer = maxf(_alert_timer - delta, 0.0)
	_sight_timer = maxf(_sight_timer - delta, 0.0)
	_arrest_contact_timer = maxf(_arrest_contact_timer - delta, 0.0)

	if _arrest_contact_timer > 0.0:
		_arrest_timer += delta
		if _arrest_timer >= arrest_time:
			_bust("¡ARRESTADO!")
			return
	else:
		_arrest_timer = 0.0

	var is_seen: bool = _alert_timer > 0.0 or _sight_timer > 0.0
	if is_seen:
		evasion_timer = evasion_time
		_set_wanted(wanted_stars, false)
		return
	evasion_timer -= delta
	if evasion_timer <= 0.0:
		clear_wanted()
	else:
		_set_wanted(wanted_stars, true)


## Resta salud (mínimo 0). Devuelve la salud resultante.
func take_damage(amount: float) -> float:
	if amount <= 0.0 or health <= 0.0:
		return health
	EventBus.player_damaged.emit(minf(amount, health))
	_set_health(health - amount)
	return health


## Suma salud (máximo max_health). Devuelve cuánto se curó realmente (0 si ya estaba al máximo).
func heal(amount: float) -> float:
	if amount <= 0.0:
		return 0.0
	var previous: float = health
	_set_health(health + amount)
	return health - previous


## Suma dinero (negativo para gastar; nunca baja de 0).
func add_money(amount: int) -> void:
	if amount == 0:
		return
	money = maxi(money + amount, 0)
	EventBus.player_money_changed.emit(money)


## Fija el dinero total (al cargar la partida guardada).
func set_money(amount: int) -> void:
	money = maxi(amount, 0)
	EventBus.player_money_changed.emit(money)


## Gasta dinero solo si alcanza. Devuelve true si se pudo pagar.
func try_spend_money(amount: int) -> bool:
	if amount < 0 or money < amount:
		return false
	add_money(-amount)
	return true


func is_dead() -> bool:
	return health <= 0.0


## Restablece salud, dinero y estado policial (p. ej. al reiniciar la partida).
func reset_session() -> void:
	max_health = STARTING_HEALTH
	_set_health(STARTING_HEALTH)
	money = STARTING_MONEY
	EventBus.player_money_changed.emit(money)
	clear_wanted()


# --- Estado policial -------------------------------------------------------------

## Suma calor policial sin pasar por testigos; cada HEAT_PER_STAR da una estrella. Con
## estrellas, cada delito nuevo reinicia la cuenta de evasión.
func add_heat(amount: float) -> void:
	if amount <= 0.0 or _bust_pending:
		return
	heat_points = minf(heat_points + amount, HEAT_PER_STAR * MAX_TIER)
	var stars: int = maxi(mini(floori(heat_points / HEAT_PER_STAR), MAX_TIER), wanted_stars)
	if stars > 0:
		evasion_timer = evasion_time
	if stars > wanted_stars:
		_alert_timer = initial_alert_time
		_set_wanted(stars, false)
	else:
		_emit_progress()


## 0..1: avance hacia la siguiente estrella (0 si ya está en el nivel máximo).
func get_star_progress() -> float:
	if wanted_stars >= MAX_TIER:
		return 0.0
	return clampf(heat_points / HEAT_PER_STAR - wanted_stars, 0.0, 1.0)


func is_report_pending() -> bool:
	return _report_timer > 0.0


## Segundos desde el último disparo del jugador (los oficiales no tiran a quien se rinde).
func get_seconds_since_player_shot() -> float:
	return float(Time.get_ticks_msec() - _last_shot_msec) / 1000.0


# --- Testigos y reportes ----------------------------------------------------------

## Delito del jugador: cuenta al momento si ya lo buscan; si no, empieza un reporte.
func _register_offense(amount: float) -> void:
	if amount <= 0.0 or _bust_pending or ignores_offenses:
		return
	var witnesses: Array[Node3D] = _find_witnesses()
	if witnesses.is_empty():
		return
	if wanted_stars > 0:
		add_heat(amount)
		return
	_report_heat = minf(_report_heat + amount, HEAT_PER_STAR)
	for witness: Node3D in witnesses:
		if not _report_witnesses.has(witness):
			_report_witnesses.append(witness)
	if _report_timer <= 0.0:
		_report_timer = REPORT_TIME
		_report_check_timer = REPORT_CHECK_INTERVAL
		EventBus.subtitle_requested.emit("[Testigo]: ¡Reportando disturbios al 911!", REPORT_TIME)


func _update_report(delta: float) -> void:
	_report_timer -= delta
	_report_check_timer -= delta
	if _report_check_timer <= 0.0 or _report_timer <= 0.0:
		_report_check_timer = REPORT_CHECK_INTERVAL
		if not _has_report_witness():
			_clear_report()
			EventBus.subtitle_requested.emit("[Radio]: Sin confirmación visual.", SUBTITLE_TIME)
			return
	if _report_timer <= 0.0:
		var heat: float = _report_heat
		_clear_report()
		add_heat(heat)
		var message: String = "[Radio]: Unidad en camino." if wanted_stars > 0 else "[Radio]: Reporte recibido, estaremos atentos."
		EventBus.subtitle_requested.emit(message, SUBTITLE_TIME)


func _clear_report() -> void:
	_report_timer = 0.0
	_report_heat = 0.0
	_report_witnesses.clear()


func _find_witnesses() -> Array[Node3D]:
	var witnesses: Array[Node3D] = []
	for node: Node in get_tree().get_nodes_in_group(WITNESS_GROUP):
		var witness: Node3D = node as Node3D
		if witness != null and _can_witness(witness):
			witnesses.append(witness)
	return witnesses


func _has_report_witness() -> bool:
	for index: int in _report_witnesses.size():
		if is_instance_valid(_report_witnesses[index]) and _can_witness(_report_witnesses[index]):
			return true
	return false


func _can_witness(witness: Node3D) -> bool:
	if not bool(witness.call(&"can_witness")):
		return false
	return witness.global_position.distance_to(_get_player_position()) <= WITNESS_RADIUS


## Posición real del jugador: la de su coche si conduce.
func _get_player_position() -> Vector3:
	if is_instance_valid(_player_vehicle):
		return _player_vehicle.global_position
	var player: Node3D = get_tree().get_first_node_in_group(PLAYER_GROUP) as Node3D
	return player.global_position if player != null else Vector3.INF


## Limpia la búsqueda (evasión lograda, arresto o reinicio).
func clear_wanted() -> void:
	heat_points = 0.0
	_clear_report()
	evasion_timer = 0.0
	_alert_timer = 0.0
	_sight_timer = 0.0
	_arrest_contact_timer = 0.0
	_arrest_timer = 0.0
	_set_wanted(0, false)


func is_evading() -> bool:
	return _is_evading


## 0..1: cuánto falta para que las patrullas cercanas completen el arresto.
func get_arrest_progress() -> float:
	return clampf(_arrest_timer / arrest_time, 0.0, 1.0) if arrest_time > 0.0 else 0.0


func _set_wanted(stars: int, evading: bool) -> void:
	var clamped_stars: int = clampi(stars, EventBus.MIN_WANTED_LEVEL, EventBus.MAX_WANTED_LEVEL)
	var clamped_evading: bool = evading and clamped_stars > 0
	if clamped_stars == wanted_stars and clamped_evading == _is_evading:
		_emit_progress()
		return
	wanted_stars = clamped_stars
	_is_evading = clamped_evading
	_last_progress = get_star_progress()
	EventBus.wanted_level_changed.emit(wanted_stars, _last_progress, _is_evading)


## Anuncia el avance hacia la siguiente estrella solo si cambió de forma visible.
func _emit_progress() -> void:
	var progress: float = get_star_progress()
	if absf(progress - _last_progress) < PROGRESS_STEP and (progress > 0.0 or _last_progress == 0.0):
		return
	_last_progress = progress
	EventBus.wanted_level_changed.emit(wanted_stars, progress, _is_evading)


## Arresto o herida grave: fianza, salud completa y reaparición (diferido para no
## emitir señales en mitad de quien causó el daño).
func _bust(reason: String) -> void:
	if _bust_pending:
		return
	_bust_pending = true
	_finish_bust.call_deferred(reason)


func _finish_bust(reason: String) -> void:
	var fine: int = mini(bail_fine, money)
	add_money(-fine)
	_set_health(max_health)
	clear_wanted()
	_bust_pending = false
	EventBus.player_busted.emit(reason, fine)


func _set_health(value: float) -> void:
	var clamped: float = clampf(value, 0.0, max_health)
	if is_equal_approx(clamped, health):
		return
	health = clamped
	EventBus.player_health_changed.emit(health, max_health)
	if health <= 0.0:
		_bust("¡ARRESTADO!" if wanted_stars > 0 else "¡HERIDO!")


func _on_crime_committed(severity: int, _location: Vector3) -> void:
	_register_offense(HEAT_PER_SERIOUS_CRIME if severity >= EventBus.CRIME_SEVERITY_SERIOUS else HEAT_PER_MINOR_CRIME)


func _on_weapon_fired(shooter: Node3D, _weapon_id: StringName, _origin: Vector3, _direction: Vector3) -> void:
	if shooter != null and shooter.is_in_group(PLAYER_GROUP):
		_last_shot_msec = Time.get_ticks_msec()
		_register_offense(HEAT_PER_SHOT)


func _on_pedestrian_hit(_pedestrian: Node3D, _damage: float, _is_fatal: bool) -> void:
	_register_offense(HEAT_PER_PEDESTRIAN_HIT)


func _on_police_sighting(_distance: float, _target_speed: float) -> void:
	if wanted_stars > 0:
		_sight_timer = SIGHT_MEMORY


func _on_officer_arrest_contact() -> void:
	if wanted_stars > 0:
		_arrest_contact_timer = ARREST_CONTACT_MEMORY


func _on_player_entered_vehicle(vehicle: Node3D) -> void:
	_player_vehicle = vehicle


func _on_player_exited_vehicle(_vehicle: Node3D) -> void:
	_player_vehicle = null
