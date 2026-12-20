extends Node
## Bus global de señales (Autoload "EventBus") — Alpha v0.1.
##
## Los sistemas no se referencian entre sí: emiten y escuchan estas señales.
##   Emitir:   EventBus.player_money_changed.emit(nuevo_total)
##   Escuchar: EventBus.player_money_changed.connect(_on_player_money_changed)
##
## No declarar class_name aquí: chocaría con el nombre del Autoload.
## Las señales llevan @warning_ignore("unused_signal") porque se emiten desde
## otros scripts, no desde este.

const MIN_WANTED_LEVEL: int = 0
const MAX_WANTED_LEVEL: int = 5

## Gravedad de crime_committed: disparos en público, robo de un coche con
## conductor o un civil muerto.
const CRIME_SEVERITY_MINOR: int = 1
## Matar a un policía.
const CRIME_SEVERITY_SERIOUS: int = 2


# --- Entrada y acciones del jugador ---------------------------------------------
# Las emiten InputManager (teclado, ratón y mando) y los controles táctiles opcionales.

## Joystick virtual táctil. Longitud 0..1 (0 = suelto, 1 = perilla en el borde);
## y negativa = arriba en pantalla (avanzar).
@warning_ignore("unused_signal")
signal joystick_moved(direction: Vector2)

## Giro de cámara en píxeles (ratón, stick derecho o dedo) desde el aviso anterior.
@warning_ignore("unused_signal")
signal camera_look_dragged(relative: Vector2)

## Botón de salto pulsado.
@warning_ignore("unused_signal")
signal action_jump_pressed()

## Botón de correr alternado (true = corriendo).
@warning_ignore("unused_signal")
signal action_sprint_toggled(is_sprinting: bool)

## Botón de interactuar pulsado.
@warning_ignore("unused_signal")
signal action_interact_pressed()

## Esc o Start: abrir o cerrar la pausa (lo atiende PauseMenu).
@warning_ignore("unused_signal")
signal action_pause_pressed()

## El juego se pausó (true) o se reanudó (false). Lo emite PauseMenu.
@warning_ignore("unused_signal")
signal game_paused(is_paused: bool)

## Se empezó a usar el mando (true) o el teclado y el ratón (false).
@warning_ignore("unused_signal")
signal input_device_changed(is_gamepad: bool)

## Los controles táctiles se mostraron (true) o se ocultaron (false).
@warning_ignore("unused_signal")
signal touch_controls_toggled(is_visible: bool)


# --- Vehículos ---------------------------------------------------------------

## El jugador entró (is_near = true) o salió de la zona de puerta de un vehículo.
@warning_ignore("unused_signal")
signal player_near_vehicle(vehicle: Node3D, is_near: bool)

## El jugador terminó de subir a un vehículo (lo emite el jugador; el vehículo
## escucha y se activa si `vehicle` es él mismo).
@warning_ignore("unused_signal")
signal player_entered_vehicle(vehicle: Node3D)

## El jugador terminó de bajar de un vehículo.
@warning_ignore("unused_signal")
signal player_exited_vehicle(vehicle: Node3D)

## Entrada de conducción táctil. throttle y brake: 0..1 (brake hace reversa
## si el coche está casi parado). steer: -1 (izquierda) .. 1 (derecha).
@warning_ignore("unused_signal")
signal vehicle_controls_updated(throttle: float, brake: float, steer: float)

## Freno de mano táctil pulsado (true) o soltado (false).
@warning_ignore("unused_signal")
signal vehicle_handbrake_changed(is_engaged: bool)


## Choque real del coche del jugador: impact_speed es la velocidad (m/s) contra la
## superficie golpeada. Punto de enganche para el sonido de choque.
@warning_ignore("unused_signal")
signal vehicle_crashed(vehicle: Node3D, position: Vector3, impact_speed: float)

## Un vehículo explotó (lo emite VehicleHealth) con centro en `position`. Punto de
## enganche para el sonido de explosión.
@warning_ignore("unused_signal")
signal vehicle_exploded(vehicle: Node3D, position: Vector3)

## Botón SIRENA pulsado (o tecla H) conduciendo una patrulla.
@warning_ignore("unused_signal")
signal action_siren_pressed()

## La patrulla que conduce el jugador encendió (true) o apagó (false) la sirena.
@warning_ignore("unused_signal")
signal vehicle_siren_changed(vehicle: Node3D, is_active: bool)

## Sirena encendida en `position` avanzando hacia `direction`: el tráfico que tiene
## delante se aparta. Se repite mientras siga encendida.
@warning_ignore("unused_signal")
signal siren_pulse(position: Vector3, direction: Vector3)

## El conductor de un coche de tráfico baja (lo sacan o huye): PopulationManager
## coloca un peatón de su pool en exit_position, huyendo de danger_position.
@warning_ignore("unused_signal")
signal traffic_driver_ejected(exit_position: Vector3, danger_position: Vector3)


# --- Armas -------------------------------------------------------------------

## Se disparó un arma. `shooter` es quien disparó (jugador, NPC o policía).
@warning_ignore("unused_signal")
signal weapon_fired(shooter: Node3D, weapon_id: StringName, origin: Vector3, direction: Vector3)

## Una bala (del jugador o de la policía) dio en `collider`. Solo para efectos visuales.
@warning_ignore("unused_signal")
signal bullet_hit(collider: Node3D, position: Vector3, normal: Vector3)

## El jugador equipó otra arma. weapon_slot es WeaponSystem.WeaponId (UNARMED =
## puño, con munición 0 / 0).
@warning_ignore("unused_signal")
signal weapon_changed(weapon_slot: int, weapon_name: String, clip_ammo: int, reserve_ammo: int)

## Cambió la munición del arma equipada (disparo, recarga o recogida).
@warning_ignore("unused_signal")
signal ammo_updated(clip_ammo: int, reserve_ammo: int)

## El jugador empezó a recargar en `position` (sonido).
@warning_ignore("unused_signal")
signal weapon_reload_started(position: Vector3)

## El jugador apretó el gatillo sin balas (sonido).
@warning_ignore("unused_signal")
signal weapon_dry_fired(position: Vector3)

## Gatillo pulsado (clic izquierdo, R2 o botón táctil).
@warning_ignore("unused_signal")
signal action_fire_pressed()

## Gatillo soltado.
@warning_ignore("unused_signal")
signal action_fire_released()

## El jugador empieza (true) o deja (false) de apuntar: botón APUNTAR o clic derecho.
@warning_ignore("unused_signal")
signal action_aim_changed(is_aiming: bool)

## Botón de recargar pulsado (táctil o tecla R).
@warning_ignore("unused_signal")
signal action_reload_pressed()

## Botón ARMA pulsado: abre la rueda de armas (como la tecla Q).
@warning_ignore("unused_signal")
signal action_weapon_wheel_pressed()

## La rueda de armas pide equipar un arma concreta (WeaponSystem.WeaponId).
@warning_ignore("unused_signal")
signal action_weapon_selected(weapon_slot: int)

## La rueda de armas se abrió (true) o se cerró (false).
@warning_ignore("unused_signal")
signal weapon_wheel_toggled(is_open: bool)

## Se cometió un delito (severity: CRIME_SEVERITY_*). GameManager lo convierte en
## calor policial (estrellas).
@warning_ignore("unused_signal")
signal crime_committed(severity: int, location: Vector3)


# --- IA y mundo vivo ---------------------------------------------------------

## Un peatón recibió daño (is_fatal = true si murió con este golpe).
@warning_ignore("unused_signal")
signal pedestrian_hit(pedestrian: Node3D, damage: float, is_fatal: bool)

## Algo asustó a los civiles en `origin` (agresión, robo de coche): huyen de ahí.
@warning_ignore("unused_signal")
signal pedestrian_panicked(origin: Vector3)

## El jugador empujó a un peatón al pasar corriendo (sin daño).
@warning_ignore("unused_signal")
signal pedestrian_shoved(pedestrian: Node3D)

## Un coche de tráfico tocó el claxon (el jugador le bloquea el paso). `vehicle` decide su timbre.
@warning_ignore("unused_signal")
signal vehicle_honked(vehicle: Node3D, position: Vector3)


# --- Policía -----------------------------------------------------------------

## Cambió el estado policial (lo emite GameManager): estrellas de búsqueda
## (MIN_WANTED_LEVEL..MAX_WANTED_LEVEL), avance hacia la siguiente estrella (0..1) y si el jugador está evadiendo (ninguna
## patrulla lo ve: la estrella parpadea en el HUD mientras corre la cuenta atrás).
@warning_ignore("unused_signal")
signal wanted_level_changed(stars: int, star_progress: float, is_evading: bool)

## Un oficial a pie tiene al jugador a su alcance, de frente y sin obstáculos. Se emite
## en cada paso de física mientras dure: GameManager lo arresta tras arrest_time s.
@warning_ignore("unused_signal")
signal officer_arrest_contact()

## Una patrulla ve al jugador en línea directa (lo emite PoliceCar en cada
## comprobación de visión, solo dentro de su alcance): mantiene la búsqueda.
@warning_ignore("unused_signal")
signal police_sighting(distance: float, target_speed: float)

## Arrestaron o hirieron de gravedad al jugador (lo emite GameManager): ya cobró
## la fianza y restauró la salud. El jugador reaparece en su punto seguro.
@warning_ignore("unused_signal")
signal player_busted(reason: String, fine: int)

## Una patrulla frenó y bajaron sus oficiales en `position` (punto de enganche
## para la sirena y efectos de sonido cuando haya audio).
@warning_ignore("unused_signal")
signal police_officers_deployed(police_car: Node3D, position: Vector3)

## Un oficial de policía fue abatido en `position` (su patrulla deja de contar con
## él y PopulationManager suelta un pickup).
@warning_ignore("unused_signal")
signal police_officer_down(officer: Node3D, position: Vector3)


# --- Interfaz ------------------------------------------------------------------

## Muestra un subtítulo en la parte inferior del HUD durante `duration` segundos
## (sustituye al anterior).
@warning_ignore("unused_signal")
signal subtitle_requested(text: String, duration: float)


## Algo distinto de un vehículo ofrece usarse con el botón de interactuar (p. ej. una
## compra). `label` es el texto del botón; vacío = `source` deja de ofrecerlo.
@warning_ignore("unused_signal")
signal interaction_prompt_changed(source: Node, label: String)


## Alguien pide guardar la partida ahora (casa segura). La atiende SaveManager.
@warning_ignore("unused_signal")
signal save_requested()


# --- Misiones ------------------------------------------------------------------

## Cambió el marcador al que hay que ir (null = ninguno). Sin misión activa es el de
## inicio. Lo usa el minimapa.
@warning_ignore("unused_signal")
signal mission_target_changed(target: Node3D)

## Empezó una misión (lo emite MissionManager).
@warning_ignore("unused_signal")
signal mission_started(title: String, objective_text: String)

## Cambió el objetivo de la misión activa (p. ej. tras la recogida).
@warning_ignore("unused_signal")
signal mission_objective_changed(objective_text: String)

## Segundos que quedan del objetivo actual (se emite una vez por segundo; -1 = sin límite).
@warning_ignore("unused_signal")
signal mission_timer_updated(seconds_left: int)

## Misión completada: `reward` ya se sumó al dinero.
@warning_ignore("unused_signal")
signal mission_completed(reward: int)

## Misión fallida (tiempo agotado, arresto…).
@warning_ignore("unused_signal")
signal mission_failed(reason: String)


# --- Economía ----------------------------------------------------------------

## Cambió el dinero del jugador (lo emite GameManager).
@warning_ignore("unused_signal")
signal player_money_changed(new_amount: int)

## El jugador recogió dinero de la calle (ya sumado por GameManager).
@warning_ignore("unused_signal")
signal money_collected(amount: int)

## El jugador compró algo (ya cobrado y entregado). item_type: ShopPoint.ITEM_*.
@warning_ignore("unused_signal")
signal purchase_completed(item_type: String, price: int)


# --- Estado del jugador --------------------------------------------------------

## El jugador terminó de cargarse en el nivel (diferido tras su _ready()).
@warning_ignore("unused_signal")
signal player_ready(player: Node3D)

## El jugador entra o sale del agua de una fuente (WaterVolume). surface_y = altura del agua.
@warning_ignore("unused_signal")
signal player_water_changed(in_water: bool, surface_y: float)

## Cambió la salud del jugador (lo emite GameManager).
@warning_ignore("unused_signal")
signal player_health_changed(current: float, max_hp: float)


## El jugador perdió salud (lo emite GameManager; la cámara activa se sacude).
@warning_ignore("unused_signal")
signal player_damaged(amount: float)


# --- Interiores --------------------------------------------------------------

## El jugador entró a un interior abierto (p. ej. "Mercado").
@warning_ignore("unused_signal")
signal interior_entered(interior_name: String)

## El jugador salió de un interior abierto.
@warning_ignore("unused_signal")
signal interior_exited(interior_name: String)


# --- Ciclo día/noche ---------------------------------------------------------

## Cambió la hora del juego (hour: 0..23, minute: 0..59).
@warning_ignore("unused_signal")
signal time_of_day_changed(hour: int, minute: int)

## Depuración: adelanta (o atrasa, si es negativo) el reloj las horas indicadas.
@warning_ignore("unused_signal")
signal debug_time_shift_requested(hours: float)

## Depuración: para el reloj o lo reanuda.
@warning_ignore("unused_signal")
signal debug_time_freeze_requested()


# --- Gráficos ----------------------------------------------------------------

## Se pide otra calidad gráfica (GraphicsSettings.Quality); lo emite el menú de pausa.
@warning_ignore("unused_signal")
signal graphics_quality_requested(quality: int)

## Se aplicó una calidad gráfica (GraphicsSettings.Quality) con su nombre para la interfaz.
@warning_ignore("unused_signal")
signal graphics_quality_changed(quality: int, label: String)


# --- Sonido --------------------------------------------------------------------

## Se pide otro volumen general (0 a 100); lo emite el menú de pausa.
@warning_ignore("unused_signal")
signal sound_volume_requested(percent: int)

## SoundDirector aplicó un volumen general (0 a 100).
@warning_ignore("unused_signal")
signal sound_volume_changed(percent: int)
