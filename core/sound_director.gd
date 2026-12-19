class_name SoundDirector
extends Node
## Todo el sonido del juego (lo crea res://ui/hud.gd, así funciona en cualquier nivel con HUD).
##
## Nadie lo llama: escucha EventBus y mira el grupo VehicleHealth.GROUP. Los reproductores se crean
## una sola vez en _ready() y se reutilizan:
##   - Golpes sueltos (disparos, choques, claxon, gritos…): ONE_SHOTS reproductores 3D por turno.
##   - Motores: ENGINE_VOICES voces (ralentí + marcha) para los coches en marcha más cercanos. El
##     tono sale de la velocidad con marchas simuladas (GEAR_TOPS) y de VehicleModel.engine_*.
##   - Sirenas (2), rechinido de llantas del coche conducido y fuentes (WaterVolume.GROUP).
##   - Ambiente: calle de día, calle con gente y grillos de noche, según la hora; baja en interiores.
##
## Buses creados por código: Ambiente, Motores y Efectos, hacia Master con limitador. El volumen se
## elige en la pausa (EventBus.sound_volume_requested) y se guarda en user://sonido.cfg.
##
## Sonidos: assets/audio/, CC0 de Freesound, preparados con tools/preparar_sonidos.py.

const DIR: String = "res://assets/audio/"
const CONFIG_PATH: String = "user://sonido.cfg"
const VOLUME_STEPS: PackedInt32Array = [100, 70, 40, 0]
const ONE_SHOTS: int = 16
const ENGINE_VOICES: int = 5
const SIREN_VOICES: int = 2
const ENGINE_RANGE: float = 55.0
const SIREN_RANGE: float = 220.0
const SCAN_INTERVAL: float = 0.25
## Velocidad (m/s) en la que termina cada marcha.
const GEAR_TOPS: PackedFloat32Array = [6.5, 12.0, 19.0, 30.0]
const STEP_WALK: float = 1.45
const STEP_RUN: float = 2.2
const BELL_HOURS: PackedInt32Array = [8, 12, 15, 18]
## Torre del Santuario (coordenadas del mapa, docs/BLENDER_MAP_PIPELINE.md).
const BELL_POSITION: Vector3 = Vector3(-252.0, 40.0, 38.0)
const SILENT_DB: float = -60.0

const STEPS: Array[AudioStream] = [
	preload("res://assets/audio/paso_1.ogg"), preload("res://assets/audio/paso_2.ogg"), preload("res://assets/audio/paso_3.ogg"),
	preload("res://assets/audio/paso_4.ogg"), preload("res://assets/audio/paso_5.ogg"), preload("res://assets/audio/paso_6.ogg"),
]
const PUNCHES: Array[AudioStream] = [preload("res://assets/audio/punetazo_a.ogg"), preload("res://assets/audio/punetazo_b.ogg")]
const GROANS: Array[AudioStream] = [preload("res://assets/audio/quejido_a.ogg"), preload("res://assets/audio/quejido_b.ogg")]
const SCREAMS_MALE: Array[AudioStream] = [preload("res://assets/audio/grito_hombre.ogg"), preload("res://assets/audio/quejido_b.ogg")]
const SCREAMS_FEMALE: Array[AudioStream] = [preload("res://assets/audio/grito_mujer_a.ogg"), preload("res://assets/audio/grito_mujer_b.ogg")]
const HORNS: Array[AudioStream] = [preload("res://assets/audio/claxon_a.ogg"), preload("res://assets/audio/claxon_b.ogg")]
## Los demás, cargados al empezar: leer del disco a mitad del juego daba tirones.
const LOOPS: PackedStringArray = ["motor_ralenti", "motor_marcha", "motor_v8", "llantas", "sirena", "calle_dia", "calle_viva", "noche_grillos", "fuente"]
const SINGLES: PackedStringArray = ["choque_fuerte", "choque_leve", "recarga", "gatillo_seco", "explosion", "puerta_coche", "compra", "chapuzon", "campana"]
const SHOTS: Dictionary[StringName, AudioStream] = {
	&"pistol_9mm": preload("res://assets/audio/pistola.ogg"),
	&"police_pistol": preload("res://assets/audio/pistola.ogg"),
	&"smg": preload("res://assets/audio/subfusil.ogg"),
}


## Motor de un coche: dos bucles cuyo tono y volumen se cruzan con las revoluciones.
class EngineVoice:
	var vehicle: Node3D
	var idle: AudioStreamPlayer3D
	var running: AudioStreamPlayer3D
	var gear: int = 0
	var rpm: float = 0.0
	var load_amount: float = 0.0
	var last_speed: float = 0.0
	var fade: float = 0.0
	var pitch: float = 1.0


var _sounds: Dictionary[String, AudioStream] = {}
var _volume: int = 100
var _listener_in_vehicle: Node3D
var _player: CharacterBody3D
var _step_distance: float = 0.0
var _last_step: int = -1
var _in_water: bool = false
var _scan_timer: float = 0.0
var _scream_timer: float = 0.0
var _groan_timer: float = 0.0
var _next_shot: int = 0
var _hour: float = 12.0
var _interior: float = 0.0
var _is_inside: bool = false
var _rng: RandomNumberGenerator = RandomNumberGenerator.new()
var _shots: Array[AudioStreamPlayer3D] = []
var _voices: Array[EngineVoice] = []
var _sirens: Array[AudioStreamPlayer3D] = []
var _siren_targets: Array[Node3D] = []
var _skid: AudioStreamPlayer3D
var _street: AudioStreamPlayer
var _crowd: AudioStreamPlayer
var _night: AudioStreamPlayer
var _cash: AudioStreamPlayer


func _ready() -> void:
	for sound: String in LOOPS + SINGLES:
		_sounds[sound] = load(DIR + sound + ".ogg") as AudioStream
	for sound: String in LOOPS:
		(_sounds[sound] as AudioStreamOggVorbis).loop = true
	_create_buses()
	for index: int in ONE_SHOTS:
		_shots.append(_create_player_3d("Shot%d" % index, null, &"Efectos", 9.0, 120.0))
	for index: int in ENGINE_VOICES:
		var voice: EngineVoice = EngineVoice.new()
		voice.idle = _create_player_3d("EngineIdle%d" % index, _sounds["motor_ralenti"], &"Motores", 4.5, ENGINE_RANGE + 10.0)
		voice.running = _create_player_3d("EngineRun%d" % index, _sounds["motor_marcha"], &"Motores", 4.5, ENGINE_RANGE + 10.0)
		_voices.append(voice)
	for index: int in SIREN_VOICES:
		_sirens.append(_create_player_3d("Siren%d" % index, _sounds["sirena"], &"Efectos", 16.0, SIREN_RANGE))
		_sirens[index].pitch_scale = 1.0 + 0.045 * index
		_siren_targets.append(null)
	_skid = _create_player_3d("Skid", _sounds["llantas"], &"Efectos", 7.0, 70.0)
	_street = _create_player("Street", _sounds["calle_dia"])
	_crowd = _create_player("Crowd", _sounds["calle_viva"])
	_night = _create_player("Night", _sounds["noche_grillos"])
	_cash = _create_player("Cash", _sounds["compra"])
	_cash.bus = &"Efectos"
	for player: AudioStreamPlayer in [_street, _crowd, _night]:
		player.volume_db = SILENT_DB
		player.play()
	_connect_events()
	_load_volume()
	_start_fountains.call_deferred()


## Cortar los bucles al salir suelta sus recursos.
func _exit_tree() -> void:
	for node: Node in get_children():
		if node is AudioStreamPlayer:
			(node as AudioStreamPlayer).stop()
		elif node is AudioStreamPlayer3D:
			(node as AudioStreamPlayer3D).stop()


func _process(delta: float) -> void:
	_scream_timer = maxf(_scream_timer - delta, 0.0)
	_groan_timer = maxf(_groan_timer - delta, 0.0)
	_scan_timer -= delta
	if _scan_timer <= 0.0:
		_scan_timer = SCAN_INTERVAL
		_assign_vehicles()
	for voice: EngineVoice in _voices:
		_update_engine(voice, delta)
	for index: int in SIREN_VOICES:
		_follow_loop(_sirens[index], _siren_targets[index], -4.0)
	_update_skid(delta)
	_update_steps(delta)
	_update_ambience(delta)


# --- Creación -----------------------------------------------------------------------

func _create_buses() -> void:
	for bus_name: StringName in [&"Ambiente", &"Motores", &"Efectos"]:
		if AudioServer.get_bus_index(bus_name) < 0:
			AudioServer.add_bus()
			AudioServer.set_bus_name(AudioServer.bus_count - 1, bus_name)
			AudioServer.set_bus_send(AudioServer.bus_count - 1, &"Master")
	if AudioServer.get_bus_effect_count(0) == 0:
		var limiter: AudioEffectHardLimiter = AudioEffectHardLimiter.new()
		limiter.ceiling_db = -0.8
		AudioServer.add_bus_effect(0, limiter)


func _create_player(node_name: String, stream: AudioStream) -> AudioStreamPlayer:
	var player: AudioStreamPlayer = AudioStreamPlayer.new()
	player.name = node_name
	player.stream = stream
	player.bus = &"Ambiente"
	add_child(player)
	return player


func _create_player_3d(node_name: String, stream: AudioStream, bus: StringName, unit_size: float, reach: float) -> AudioStreamPlayer3D:
	var player: AudioStreamPlayer3D = AudioStreamPlayer3D.new()
	player.name = node_name
	player.stream = stream
	player.bus = bus
	player.unit_size = unit_size
	player.max_distance = reach
	player.max_db = 3.0
	player.attenuation_filter_cutoff_hz = 9000.0
	add_child(player)
	return player


## Un reproductor fijo por fuente de agua.
func _start_fountains() -> void:
	for node: Node in get_tree().get_nodes_in_group(WaterVolume.GROUP):
		var water: WaterVolume = node as WaterVolume
		var player: AudioStreamPlayer3D = _create_player_3d("Fountain", _sounds["fuente"], &"Ambiente", 3.5, 32.0)
		player.volume_db = 2.0
		player.global_position = water.global_position + Vector3.UP * (water.surface_y + 0.5)
		player.play(_rng.randf() * 8.0)


func _connect_events() -> void:
	EventBus.player_ready.connect(_on_player_ready)
	EventBus.player_entered_vehicle.connect(_on_player_entered_vehicle)
	EventBus.player_exited_vehicle.connect(_on_player_exited_vehicle)
	EventBus.weapon_fired.connect(_on_weapon_fired)
	EventBus.weapon_reload_started.connect(_on_weapon_reload_started)
	EventBus.weapon_dry_fired.connect(_on_weapon_dry_fired)
	EventBus.pedestrian_hit.connect(_on_pedestrian_hit)
	EventBus.pedestrian_panicked.connect(_on_pedestrian_panicked)
	EventBus.player_damaged.connect(_on_player_damaged)
	EventBus.vehicle_crashed.connect(_on_vehicle_crashed)
	EventBus.vehicle_exploded.connect(_on_vehicle_exploded)
	EventBus.vehicle_honked.connect(_on_vehicle_honked)
	EventBus.money_collected.connect(_on_money_collected)
	EventBus.purchase_completed.connect(_on_purchase_completed)
	EventBus.mission_completed.connect(_on_money_collected)
	EventBus.player_water_changed.connect(_on_player_water_changed)
	EventBus.interior_entered.connect(_on_interior_entered)
	EventBus.interior_exited.connect(_on_interior_exited)
	EventBus.time_of_day_changed.connect(_on_time_of_day_changed)
	EventBus.sound_volume_requested.connect(_on_sound_volume_requested)


# --- Golpes sueltos -------------------------------------------------------------------

func _play_at(stream: AudioStream, where: Vector3, volume_db: float = 0.0, pitch: float = 1.0, spread: float = 0.06, size: float = 9.0) -> void:
	var player: AudioStreamPlayer3D = _shots[_next_shot]
	_next_shot = (_next_shot + 1) % ONE_SHOTS
	player.stream = stream
	player.volume_db = volume_db
	player.unit_size = size
	player.max_distance = size * 14.0
	player.pitch_scale = pitch * _rng.randf_range(1.0 - spread, 1.0 + spread)
	player.global_position = where
	player.play()


func _pick(list: Array[AudioStream]) -> AudioStream:
	return list[_rng.randi() % list.size()]


func _on_weapon_fired(_shooter: Node3D, weapon_id: StringName, origin: Vector3, _direction: Vector3) -> void:
	if SHOTS.has(weapon_id):
		_play_at(SHOTS[weapon_id], origin, -9.0 if weapon_id == &"smg" else -6.0, 1.0, 0.04, 18.0)


func _on_weapon_reload_started(where: Vector3) -> void:
	_play_at(_sounds["recarga"], where, 0.0, 1.0, 0.03, 4.0)


func _on_weapon_dry_fired(where: Vector3) -> void:
	_play_at(_sounds["gatillo_seco"], where, 0.0, 1.0, 0.03, 4.0)


func _on_pedestrian_hit(pedestrian: Node3D, damage: float, _is_fatal: bool) -> void:
	_play_at(_pick(PUNCHES), pedestrian.global_position + Vector3.UP, clampf(damage * 0.1 - 6.0, -6.0, 2.0))
	_scream(pedestrian)


## Los que huyen gritan de vez en cuando, no todos a la vez.
func _on_pedestrian_panicked(origin: Vector3) -> void:
	if _scream_timer > 0.0:
		return
	var nearest: Node3D = null
	var best: float = 30.0
	for node: Node in get_tree().get_nodes_in_group(GameManager.WITNESS_GROUP):
		var witness: CivilianPedestrian = node as CivilianPedestrian
		if witness == null or not witness.is_active():
			continue
		var distance: float = witness.global_position.distance_to(origin)
		if distance < best:
			best = distance
			nearest = witness
	if nearest != null:
		_scream(nearest)


func _scream(pedestrian: Node3D) -> void:
	if _scream_timer > 0.0:
		return
	_scream_timer = _rng.randf_range(0.5, 1.4)
	var civilian: CivilianPedestrian = pedestrian as CivilianPedestrian
	var is_female: bool = civilian != null and civilian.is_female()
	_play_at(_pick(SCREAMS_FEMALE if is_female else SCREAMS_MALE), pedestrian.global_position + Vector3.UP * 1.6, -2.0, 1.0, 0.09)


func _on_player_damaged(_amount: float) -> void:
	if _groan_timer > 0.0 or _player == null:
		return
	_groan_timer = 0.7
	_play_at(_pick(GROANS), _get_player_position() + Vector3.UP * 1.6, -5.0, 0.95)


func _on_vehicle_crashed(_vehicle: Node3D, where: Vector3, impact_speed: float) -> void:
	var strength: float = clampf((impact_speed - 6.0) / 14.0, 0.0, 1.0)
	_play_at(_sounds["choque_fuerte" if impact_speed > 11.0 else "choque_leve"], where, lerpf(-12.0, -3.0, strength), 1.0, 0.1, 12.0)


func _on_vehicle_exploded(_vehicle: Node3D, where: Vector3) -> void:
	_play_at(_sounds["explosion"], where, -2.0, 1.0, 0.08, 30.0)


## Cada coche pita siempre igual: grabación y tono salen de su identidad, no del azar.
func _on_vehicle_honked(vehicle: Node3D, where: Vector3) -> void:
	var voice: int = hash(String(vehicle.name))
	var pitch: float = 0.92 + 0.16 * float((voice / HORNS.size()) % 9) / 8.0
	_play_at(HORNS[voice % HORNS.size()], where, -4.0, pitch, 0.0, 10.0)


func _on_money_collected(_amount: int) -> void:
	_cash.play()


func _on_purchase_completed(_item_type: String, _price: int) -> void:
	_cash.play()


func _on_player_water_changed(in_water: bool, _surface_y: float) -> void:
	_in_water = in_water
	if in_water:
		_play_at(_sounds["chapuzon"], _get_player_position())


# --- Jugador ----------------------------------------------------------------------------

func _on_player_ready(player: Node3D) -> void:
	_player = player as CharacterBody3D


func _get_player_position() -> Vector3:
	if _listener_in_vehicle != null:
		return _listener_in_vehicle.global_position
	return _player.global_position if _player != null else Vector3.ZERO


func _on_player_entered_vehicle(vehicle: Node3D) -> void:
	_listener_in_vehicle = vehicle
	_scan_timer = 0.0
	_play_at(_sounds["puerta_coche"], vehicle.global_position)


func _on_player_exited_vehicle(vehicle: Node3D) -> void:
	_listener_in_vehicle = null
	_scan_timer = 0.0
	_play_at(_sounds["puerta_coche"], vehicle.global_position)


func _update_steps(delta: float) -> void:
	if _player == null or _listener_in_vehicle != null or not _player.is_on_floor():
		return
	var speed: float = Vector2(_player.velocity.x, _player.velocity.z).length()
	if speed < 0.6:
		_step_distance = STEP_WALK * 0.6
		return
	_step_distance += speed * delta
	if _step_distance < lerpf(STEP_WALK, STEP_RUN, clampf((speed - 4.5) / 3.5, 0.0, 1.0)):
		return
	_step_distance = 0.0
	if _in_water:
		_play_at(_sounds["chapuzon"], _player.global_position, -9.0, 1.3, 0.15, 5.0)
		return
	_last_step = (_last_step + 1 + _rng.randi() % (STEPS.size() - 1)) % STEPS.size()
	_play_at(STEPS[_last_step], _player.global_position, lerpf(-13.0, -6.0, clampf(speed / 8.0, 0.0, 1.0)), 1.0, 0.08, 5.0)


# --- Vehículos ------------------------------------------------------------------------------

## Reparte las voces entre los coches en marcha más cercanos; quien ya tiene voz la conserva.
func _assign_vehicles() -> void:
	var camera: Camera3D = get_viewport().get_camera_3d()
	if camera == null:
		return
	var ears: Vector3 = camera.global_position
	var engines: Array[Node3D] = []
	var sirens: Array[Node3D] = []
	for node: Node in get_tree().get_nodes_in_group(VehicleHealth.GROUP):
		var vehicle: Node3D = node as Node3D
		if vehicle == null or not vehicle.is_visible_in_tree():
			continue
		var distance: float = vehicle.global_position.distance_to(ears)
		if distance < ENGINE_RANGE and _is_engine_on(vehicle):
			engines.append(vehicle)
		if distance < SIREN_RANGE and _is_siren_on(vehicle):
			sirens.append(vehicle)
	var by_distance: Callable = func(a: Node3D, b: Node3D) -> bool:
		return a.global_position.distance_squared_to(ears) < b.global_position.distance_squared_to(ears)
	engines.sort_custom(by_distance)
	sirens.sort_custom(by_distance)
	engines.resize(mini(engines.size(), ENGINE_VOICES))
	for voice: EngineVoice in _voices:
		if voice.vehicle != null and engines.has(voice.vehicle):
			engines.erase(voice.vehicle)
		elif voice.vehicle != null:
			voice.vehicle = null
	for voice: EngineVoice in _voices:
		if voice.vehicle == null and voice.fade <= 0.01 and not engines.is_empty():
			_start_engine(voice, engines.pop_front() as Node3D)
	for index: int in SIREN_VOICES:
		_siren_targets[index] = sirens[index] if index < sirens.size() else null


func _is_engine_on(vehicle: Node3D) -> bool:
	var health: VehicleHealth = VehicleHealth.of(vehicle)
	if health != null and health.is_disabled():
		return false
	if vehicle is SedanBase:
		return (vehicle as SedanBase).is_driven()
	if vehicle is TrafficCar:
		return (vehicle as TrafficCar).has_driver
	if vehicle is PoliceCar:
		return not (vehicle as PoliceCar).is_abandoned() and not (vehicle as PoliceCar).is_stolen()
	return false


func _is_siren_on(vehicle: Node3D) -> bool:
	if vehicle is PoliceSedan:
		return (vehicle as PoliceSedan).siren_active
	return vehicle is PoliceCar and (vehicle as PoliceCar).is_pursuing()


func _get_speed(vehicle: Node3D) -> float:
	if vehicle is SedanBase:
		return absf((vehicle as SedanBase).get_forward_speed())
	if vehicle is TrafficCar:
		return (vehicle as TrafficCar).get_speed()
	return absf((vehicle as PoliceCar).get_speed()) if vehicle is PoliceCar else 0.0


func _start_engine(voice: EngineVoice, vehicle: Node3D) -> void:
	voice.vehicle = vehicle
	voice.last_speed = _get_speed(vehicle)
	voice.gear = 0
	voice.load_amount = 0.0
	var model: VehicleModel = vehicle.get(&"model") as VehicleModel
	voice.pitch = model.engine_pitch if model != null else 1.0
	voice.idle.stream = _sounds["motor_v8" if model != null and model.engine_v8 else "motor_ralenti"]
	voice.idle.volume_db = SILENT_DB
	voice.running.volume_db = SILENT_DB
	voice.idle.play(_rng.randf() * 4.0)
	voice.running.play(_rng.randf() * 4.0)


func _update_engine(voice: EngineVoice, delta: float) -> void:
	var is_on: bool = voice.vehicle != null
	voice.fade = move_toward(voice.fade, 1.0 if is_on else 0.0, delta * 4.0)
	if voice.fade <= 0.0:
		if voice.idle.playing:
			voice.idle.stop()
			voice.running.stop()
		return
	if is_on:
		var speed: float = _get_speed(voice.vehicle)
		var acceleration: float = (speed - voice.last_speed) / maxf(delta, 0.001)
		voice.last_speed = speed
		voice.load_amount = lerpf(voice.load_amount, clampf(acceleration / 5.0, 0.0, 1.0), minf(delta * 5.0, 1.0))
		if voice.gear < GEAR_TOPS.size() - 1 and speed > GEAR_TOPS[voice.gear]:
			voice.gear += 1
		elif voice.gear > 0 and speed < GEAR_TOPS[voice.gear - 1] * 0.8:
			voice.gear -= 1
		var target: float = clampf(speed / GEAR_TOPS[voice.gear], 0.0, 1.1)
		voice.rpm = lerpf(voice.rpm, target, minf(delta * 7.0, 1.0))
		voice.idle.global_position = voice.vehicle.global_position + Vector3.UP * 0.6
		voice.running.global_position = voice.idle.global_position
	var boost: float = 0.0 if voice.vehicle == _listener_in_vehicle and is_on else -5.0
	var run: float = smoothstep(0.12, 0.5, voice.rpm)
	voice.idle.pitch_scale = voice.pitch * (0.92 + voice.rpm * 0.9)
	voice.running.pitch_scale = voice.pitch * (0.5 + voice.rpm * 0.75 + voice.load_amount * 0.06)
	voice.idle.volume_db = linear_to_db(maxf(voice.fade * lerpf(0.9, 0.35, run), 0.001)) + boost
	voice.running.volume_db = linear_to_db(maxf(voice.fade * run * (0.35 + 0.35 * voice.rpm + 0.4 * voice.load_amount), 0.001)) + boost


func _follow_loop(player: AudioStreamPlayer3D, target: Node3D, volume_db: float) -> void:
	if target == null:
		if player.playing:
			player.stop()
		return
	player.global_position = target.global_position + Vector3.UP * 1.5
	if not player.playing:
		player.volume_db = volume_db
		player.play()


func _update_skid(delta: float) -> void:
	var sedan: SedanBase = _listener_in_vehicle as SedanBase
	var amount: float = sedan.get_skid() if sedan != null else 0.0
	var level: float = move_toward(db_to_linear(_skid.volume_db), amount * 0.7, delta * 5.0)
	if level <= 0.01:
		if _skid.playing:
			_skid.stop()
		_skid.volume_db = SILENT_DB
		return
	_skid.volume_db = linear_to_db(level)
	_skid.pitch_scale = 0.9 + 0.15 * amount
	if sedan != null:
		_skid.global_position = sedan.global_position
	if not _skid.playing:
		_skid.play()


# --- Ambiente y volumen ------------------------------------------------------------------------

func _update_ambience(delta: float) -> void:
	_interior = move_toward(_interior, 1.0 if _is_inside else 0.0, delta * 2.0)
	var daylight: float = smoothstep(5.5, 7.5, _hour) * (1.0 - smoothstep(19.5, 22.0, _hour))
	var busy: float = smoothstep(8.0, 11.0, _hour) * (1.0 - smoothstep(18.0, 20.5, _hour))
	var night: float = 1.0 - smoothstep(5.0, 6.5, _hour) * (1.0 - smoothstep(18.5, 20.0, _hour))
	var muffled: float = lerpf(1.0, 0.25, _interior) * (0.6 if _listener_in_vehicle != null else 1.0)
	_fade_ambience(_street, (0.25 + 0.75 * daylight) * muffled, delta)
	_fade_ambience(_crowd, 0.5 * busy * muffled, delta)
	_fade_ambience(_night, 0.8 * night * muffled, delta)


func _fade_ambience(player: AudioStreamPlayer, target: float, delta: float) -> void:
	player.volume_db = linear_to_db(maxf(move_toward(db_to_linear(player.volume_db), target, delta * 0.6), 0.001))


func _on_interior_entered(_interior_name: String) -> void:
	_is_inside = true


func _on_interior_exited(_interior_name: String) -> void:
	_is_inside = false


func _on_time_of_day_changed(hour: int, minute: int) -> void:
	_hour = hour + minute / 60.0
	if minute == 0 and BELL_HOURS.has(hour) and get_tree().get_first_node_in_group(WaterVolume.GROUP) != null:
		_play_at(_sounds["campana"], BELL_POSITION, 0.0, 1.0, 0.0, 28.0)


func _on_sound_volume_requested(percent: int) -> void:
	_apply_volume(percent)
	var config: ConfigFile = ConfigFile.new()
	config.set_value("sonido", "volumen", percent)
	config.save(CONFIG_PATH)


func _load_volume() -> void:
	var config: ConfigFile = ConfigFile.new()
	var percent: int = 100
	if config.load(CONFIG_PATH) == OK:
		percent = clampi(int(config.get_value("sonido", "volumen", 100)), 0, 100)
	_apply_volume.call_deferred(percent)


func _apply_volume(percent: int) -> void:
	_volume = percent
	AudioServer.set_bus_mute(0, percent <= 0)
	AudioServer.set_bus_volume_db(0, linear_to_db(maxf(percent / 100.0, 0.001)))
	EventBus.sound_volume_changed.emit(percent)
