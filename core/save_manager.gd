extends Node
## Guardado local automático (Autoload "SaveManager"), después de EventBus y
## GameManager en la lista.
##
## Guarda en SAVE_PATH el dinero, el arma equipada y la munición de todas las armas:
##   - al completar una misión, comprar, recoger dinero o descansar en la casa segura;
##   - al cerrar el juego o pasarlo a segundo plano (en iPhone, iOS puede cerrarlo
##     después sin avisar).
## Carga el dinero al arrancar, y las armas cuando el jugador avisa de que está listo
## (EventBus.player_ready).
##
## Varias peticiones en el mismo frame se escriben una sola vez. Se escribe en un
## archivo temporal que luego sustituye al bueno: un cierre a medias no lo corrompe.
## Un archivo ilegible se ignora y se empieza con los valores iniciales.
##
## Nadie llama a este Autoload por su nombre: sin registrarlo, el juego funciona igual
## pero no guarda. No declarar class_name: chocaría con el nombre del Autoload.

const SAVE_PATH: String = "user://santa_monica_save.cfg"
const TEMP_SUFFIX: String = ".tmp"
const SAVE_VERSION: int = 1
const SUBTITLE_TIME: float = 2.5
const SECTION_META: String = "meta"
const SECTION_PLAYER: String = "player"
const SECTION_WEAPONS: String = "weapons"

var _player: Player
## Último estado conocido de las armas (ver WeaponSystem.get_save_state()).
var _weapon_state: Dictionary[String, Variant] = {}
var _is_save_queued: bool = false


func _ready() -> void:
	EventBus.player_ready.connect(_on_player_ready)
	EventBus.mission_completed.connect(_on_mission_completed)
	EventBus.purchase_completed.connect(_on_purchase_completed)
	EventBus.money_collected.connect(_on_money_collected)
	EventBus.save_requested.connect(_on_save_requested)
	load_game()


func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_CLOSE_REQUEST or what == NOTIFICATION_APPLICATION_PAUSED:
		save_game()


## Pide guardar al final del frame (cuando ya se aplicaron todos los cambios).
func request_save() -> void:
	if not _is_save_queued:
		_is_save_queued = true
		save_game.call_deferred()


## Guarda ahora. Devuelve true si se escribió bien.
func save_game() -> bool:
	_is_save_queued = false
	if is_instance_valid(_player):
		_weapon_state = _player.get_weapon_state()
	var config: ConfigFile = ConfigFile.new()
	config.set_value(SECTION_META, "version", SAVE_VERSION)
	config.set_value(SECTION_PLAYER, "money", GameManager.money)
	for key: String in _weapon_state:
		config.set_value(SECTION_WEAPONS, key, _weapon_state[key])
	var temp_path: String = SAVE_PATH + TEMP_SUFFIX
	var error: Error = config.save(temp_path)
	if error == OK:
		error = DirAccess.rename_absolute(temp_path, SAVE_PATH)
	if error != OK:
		push_warning("SaveManager: no se pudo guardar (%s)" % error_string(error))
	return error == OK


## Carga el archivo si existe. Devuelve true si se aplicó.
func load_game() -> bool:
	if not FileAccess.file_exists(SAVE_PATH):
		return false
	var config: ConfigFile = ConfigFile.new()
	var error: Error = config.load(SAVE_PATH)
	if error != OK:
		push_warning("SaveManager: archivo ilegible, se ignora (%s)" % error_string(error))
		return false
	var money: Variant = config.get_value(SECTION_PLAYER, "money", GameManager.money)
	if money is int:
		GameManager.set_money(money)
	_weapon_state.clear()
	if config.has_section(SECTION_WEAPONS):
		for key: String in config.get_section_keys(SECTION_WEAPONS):
			_weapon_state[key] = config.get_value(SECTION_WEAPONS, key)
	if is_instance_valid(_player):
		_player.apply_weapon_state(_weapon_state)
	return true


func _on_player_ready(player: Node3D) -> void:
	_player = player as Player
	if _player != null and not _weapon_state.is_empty():
		_player.apply_weapon_state(_weapon_state)


func _on_mission_completed(_reward: int) -> void:
	request_save()


func _on_purchase_completed(_item_type: String, _price: int) -> void:
	request_save()


func _on_save_requested() -> void:
	var text: String = "Partida guardada." if save_game() else "No se pudo guardar la partida."
	EventBus.subtitle_requested.emit(text, SUBTITLE_TIME)


func _on_money_collected(_amount: int) -> void:
	request_save()
