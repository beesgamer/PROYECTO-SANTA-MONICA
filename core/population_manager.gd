class_name PopulationManager
extends Node3D
## Población del nivel con Object Pooling (Sprints 4 y 5): peatones, tráfico,
## dinero y patrullas policiales.
##
## Todos los nodos se crean UNA vez al iniciar (diferido tras _ready()) y después
## solo se reciclan: cero instantiate()/queue_free() durante la partida, así la
## RAM y los draw calls se mantienen planos.
##
##   Peatones (pedestrian_pool_size): caminan entre los Marker3D hijos de
##     waypoint_root. Un peatón muerto se recicla tras dead_recycle_time segundos;
##     uno que se aleja más de despawn_distance de la cámara (y no está a la vista)
##     se oculta. Tras far_recycle_cooldown reaparece en un punto de ruta entre
##     spawn_min_distance y spawn_max_distance, preferiblemente fuera de cámara.
##   Tráfico (traffic_pool_size): un PathFollow3D por coche sobre traffic_path,
##     repartidos a lo largo del circuito. Cada TrafficCar tiene un SedanBase oculto
##     (pool de coches robados) que aparece en su lugar al robarlo. Cuando el sedán
##     robado queda abandonado lejos y fuera de cámara, vuelve al pool y el coche
##     de tráfico reaparece en el circuito. Un coche atascado mucho tiempo también.
##     Un coche que su conductor abandonó por pánico se recicla igual (lejos y
##     fuera de cámara).
##   Conductores: al recibir EventBus.traffic_driver_ejected toma un peatón del pool
##     (libre o, si no hay, el que menos se note) y lo pone huyendo junto al coche.
##   Dinero (money_drop_pool_size): PickupItem de tipo "money" que se activan
##     donde muere un peatón (EventBus.pedestrian_hit con is_fatal), en ronda.
##   Progresión: con 1 estrella persigue 1 patrulla; con 2 estrellas, 2 y más agresivas
##     (_sync_pursuit()). Si la que persigue queda fuera de servicio, la releva otra.
##   Policía (Sprint 5): las PoliceCar hijas de police_root están ya en la escena
##     (estacionadas o patrullando el circuito de tráfico). Al ganar una estrella
##     (EventBus.wanted_level_changed) pasan a PURSUIT; las que están lejos
##     o fuera de cámara se reposicionan a police_spawn_distance metros del
##     jugador, fuera de cámara y mirando hacia él. Si una se queda más allá de
##     police_leash_distance (y no se ve), vuelve a reposicionarse. Al perder la
##     estrella vuelven a patrullar.
##   Oficiales (Sprints 6 y 7): pool fijo de officers_per_car PoliceOfficer por
##     patrulla (4 con 2 patrullas), creados al iniciar. Reciclaje infinito:
##     cuando una patrulla empieza una oleada (_dispatch), se reposiciona
##     o se desactiva (estrella a 0), pide tripulación con _request_crew(): se
##     queda con sus oficiales vivos y completa hasta officers_per_car con, en
##     este orden, oficiales libres del pool, abatidos reciclables (más de
##     dead_recycle_seconds en el suelo, a más de dead_recycle_distance del
##     jugador y fuera de cámara) y oficiales dentro de patrullas que no persiguen.
##     Todo oficial reasignado pasa antes por restore() (salud completa, oculto y
##     sin colisión hasta que baje). Los abatidos reciclables también vuelven solos
##     al pool en la revisión periódica. Al perder la estrella, los vivos suben y se curan.
##   Patrullas abandonadas o robadas: si caen sus oficiales, la patrulla se queda en
##     la calle y el jugador puede llevársela (aparece un sedán del pool PoliceSedans).
##     Vuelve al servicio cuando el jugador está a más de stolen_car_recycle_distance,
##     no se ve y hay al menos un oficial disponible para tripularla.
##   Destruidos: un vehículo quemado se recicla como uno abandonado (lejos y sin verse).
##     Los sedanes colocados en el nivel vuelven nuevos a su plaza original.
##     Un oficial abatido (EventBus.police_officer_down) suelta, alternando,
##     munición (pool AmmoDrops) o dinero (pool MoneyDrops).
##
## No es un Autoload: es un nodo del nivel. Referencias por @export (en la escena).
## Escucha player_entered/exited_vehicle para medir distancias al coche del jugador.
##
## Nodos creados en tiempo de ejecución (no crear a mano):
##   PopulationManager
##   ├── CrowdSenses (CrowdSenses) ← vista y oído de peatones y conductores
##   ├── Pedestrians (Node3D) → CivilianPedestrian × pedestrian_pool_size
##   ├── Traffic (Node3D)     → TrafficCar × traffic_pool_size
##   ├── StolenCars (Node3D)  → SedanBase × traffic_pool_size (ocultos)
##   ├── MoneyDrops (Node3D)  → PickupItem × money_drop_pool_size (ocultos)
##   ├── AmmoDrops (Node3D)   → PickupItem "ammo" × ammo_drop_pool_size (ocultos)
##   ├── PoliceSedans (Node3D)  → SedanBase × police_sedans_per_car × patrullas (ocultos)
##   └── PoliceOfficers (Node3D) → PoliceOfficer × officers_per_car × patrullas (ocultos)
##   (Las PoliceCar NO se crean aquí: son hijas de police_root en la escena.)
##   traffic_path (Path3D)    → TrafficFollow0..N (PathFollow3D)

const TRAFFIC_COLORS: Array[Color] = [
	Color(0.78, 0.16, 0.14), Color(0.92, 0.92, 0.88), Color(0.18, 0.5, 0.3), Color(0.85, 0.65, 0.12),
]
## Modelos que se reparten entre los coches de tráfico, en orden (null = sedán). El coche que se
## obtiene al robarlo es del mismo modelo y color.
const TRAFFIC_MODELS: Array[VehicleModel] = [
	null,
	preload("res://assets/models/vehicles/pickup.tres"),
	preload("res://assets/models/vehicles/taxi.tres"),
	preload("res://assets/models/vehicles/suv.tres"),
	preload("res://assets/models/vehicles/compacto.tres"),
]
## Más allá de esta distancia (m) se considera que algo no se ve aunque esté en el frustum: la de
## los coches (VehicleArt.BODY_DISTANCE). Con menos, se reciclaban a la vista al fondo de la calle.
const MAX_VISIBLE_DISTANCE: float = 175.0
## Un cuerpo a la vista y más cerca que esto (m) no desaparece nunca.
const BODY_MIN_DISTANCE: float = 40.0
const SPAWN_CLEARANCE: float = 1.5
const TRAFFIC_SPAWN_ATTEMPTS: int = 12
## Al acercar un coche lejano, parte de traffic_recycle_distance en la que reaparece.
const TRAFFIC_RANGE_RATIO: float = 0.8
const POLICE_SPAWN_HEIGHT: float = 0.6  # Margen para que la caja no nazca hundida en una cuesta.
const POLICE_FALL_DEPTH: float = 30.0  # Metros por debajo del jugador: se salió del mapa.
## Metros de calle por delante a los que mira una patrulla recién colocada.
const POLICE_FACING_DISTANCE: float = 14.0
## Penalizaciones al elegir el peatón que hace de conductor (ver _find_driver_pedestrian).
const DRIVER_ALIVE_PENALTY: float = 1000.0
const DRIVER_VISIBLE_PENALTY: float = 2000.0

@export_group("Referencias")
@export var player: Node3D
@export var traffic_path: Path3D
## Sus hijos Node3D (p. ej. Marker3D) son los puntos de ruta de los peatones.
@export var waypoint_root: Node3D
## Sus hijos PoliceCar forman el pool de patrullas (instanciadas en la escena).
@export var police_root: Node3D
## Opcionales (ciudad con manzanas): red de calles para las patrullas y de banquetas
## para los peatones. Con sidewalk_graph no hace falta waypoint_root.
@export var road_graph: WaypointGraph
@export var sidewalk_graph: WaypointGraph

@export_group("Escenas")
@export var pedestrian_scene: PackedScene
@export var traffic_car_scene: PackedScene
@export var drivable_car_scene: PackedScene
@export var money_pickup_scene: PackedScene
## Oficial a pie (res://entities/npcs/police_officer.tscn).
@export var police_officer_scene: PackedScene
## SedanBase con colores de policía (res://entities/vehicles/police_sedan.tscn).
@export var police_sedan_scene: PackedScene

@export_group("Pools")
@export var pedestrian_pool_size: int = 8
@export var traffic_pool_size: int = 2
@export var money_drop_pool_size: int = 6
@export var officers_per_car: int = 2
@export var ammo_drop_pool_size: int = 4
## 2 por patrulla: puede haber una robada en la calle y otra lista para el siguiente robo.
@export var police_sedans_per_car: int = 2

@export_group("Reciclado")
## Segundos entre revisiones del pool (no se revisa cada frame).
@export var check_interval: float = 0.5
@export var despawn_distance: float = 60.0
@export var spawn_min_distance: float = 14.0
@export var spawn_max_distance: float = 50.0
@export var dead_recycle_time: float = 8.0
@export var far_recycle_cooldown: float = 3.0
## Distancia (m) a la que un coche robado abandonado vuelve al pool.
@export var stolen_car_recycle_distance: float = 30.0
@export var traffic_stuck_recycle_time: float = 10.0
## Separación mínima (m de circuito) entre coches de tráfico al reaparecer.
@export var traffic_min_spacing: float = 25.0
@export var traffic_min_spawn_distance: float = 25.0
## Circuitos largos: un coche más lejos que esto (m) y fuera de cámara reaparece cerca
## del jugador. 0 = desactivado.
@export var traffic_recycle_distance: float = 0.0

@export_group("Policía")
## Distancia (m) al jugador a la que se reposicionan las patrullas al ganar una estrella.
@export var police_spawn_distance: float = 45.0
## Más allá de esta distancia una patrulla en persecución se reposiciona (si no se ve).
@export var police_leash_distance: float = 80.0
## Separación (m) entre puntos de patrulla tomados del circuito de tráfico.
@export var police_patrol_spacing: float = 14.0
## Un oficial abatido se recicla tras estos segundos en el suelo...
@export var dead_recycle_seconds: float = 6.0
## ...si además está a más de esta distancia (m) del jugador y fuera de cámara.
@export var dead_recycle_distance: float = 25.0

@export_group("Dinero")
@export var money_drop_min: int = 10
@export var money_drop_max: int = 40
## Botín de un oficial abatido.
@export var officer_money_min: int = 30
@export var officer_money_max: int = 70
@export var officer_ammo_amount: int = 15

var _pedestrians: Array[CivilianPedestrian] = []
## Por peatón: segundos muerto, o segundos que faltan para reaparecer si está inactivo.
var _pedestrian_timers: PackedFloat32Array = PackedFloat32Array()
var _traffic: Array[TrafficCar] = []
var _money_drops: Array[PickupItem] = []
var _next_money_drop: int = 0
var _waypoints: PackedVector3Array = PackedVector3Array()
var _police: Array[PoliceCar] = []
var _officers: Array[PoliceOfficer] = []
var _police_sedans: Array[SedanBase] = []
## Sedanes colocados a mano en el nivel y su plaza: ahí vuelven si los destruyen.
var _level_sedans: Array[SedanBase] = []
var _level_sedan_homes: Array[Transform3D] = []
var _ammo_drops: Array[PickupItem] = []
var _next_ammo_drop: int = 0
var _officer_drop_is_ammo: bool = true
## Posiciones candidatas para reposicionar patrullas (circuito + puntos de ruta).
var _police_spawn_points: PackedVector3Array = PackedVector3Array()
var _wanted_stars: int = 0
var _player_vehicle: Node3D = null
var _check_timer: float = 0.0
## Turno de la revisión repartida: siguiente peatón y siguiente coche.
var _next_pedestrian: int = 0
var _next_traffic: int = 0
var _is_built: bool = false
var _senses: CrowdSenses
var _rng: RandomNumberGenerator = RandomNumberGenerator.new()


func _ready() -> void:
	_rng.randomize()
	_senses = CrowdSenses.new()
	_senses.name = "CrowdSenses"
	add_child(_senses)
	# Diferido: añade PathFollow3D al Path3D hermano, que puede no estar listo aún.
	_build_pools.call_deferred()
	EventBus.pedestrian_hit.connect(_on_pedestrian_hit)
	EventBus.wanted_level_changed.connect(_on_wanted_level_changed)
	EventBus.player_entered_vehicle.connect(_on_player_entered_vehicle)
	EventBus.player_exited_vehicle.connect(_on_player_exited_vehicle)
	EventBus.police_officer_down.connect(_on_police_officer_down)
	EventBus.traffic_driver_ejected.connect(_on_traffic_driver_ejected)


func _physics_process(delta: float) -> void:
	if not _is_built:
		return
	# Cada peatón y cada coche se revisa una vez por check_interval, unos pocos en cada paso: todos
	# a la vez daban un tirón de 20 ms con 100 peatones y 50 coches.
	var focus: Vector3 = _get_focus_position()
	var share: float = minf(delta / check_interval, 1.0)
	_update_pedestrians(check_interval, focus, ceili(_pedestrians.size() * share))
	_update_traffic(focus, ceili(_traffic.size() * share))
	_check_timer += delta
	if _check_timer < check_interval:
		return
	_check_timer = 0.0
	_update_level_sedans(focus)
	_update_police()


func get_pedestrians() -> Array[CivilianPedestrian]:
	return _pedestrians


func get_traffic_cars() -> Array[TrafficCar]:
	return _traffic


func get_money_drops() -> Array[PickupItem]:
	return _money_drops


func get_police_cars() -> Array[PoliceCar]:
	return _police


func get_police_officers() -> Array[PoliceOfficer]:
	return _officers


func get_ammo_drops() -> Array[PickupItem]:
	return _ammo_drops


# --- Creación (una sola vez) -------------------------------------------------------

func _build_pools() -> void:
	for node: Node in get_tree().get_nodes_in_group(SedanBase.GROUP):
		var level_sedan: SedanBase = node as SedanBase
		if level_sedan != null:
			_level_sedans.append(level_sedan)
			_level_sedan_homes.append(level_sedan.global_transform)
	if waypoint_root != null:
		for child: Node in waypoint_root.get_children():
			var marker: Node3D = child as Node3D
			if marker != null:
				_waypoints.append(marker.global_position)

	if sidewalk_graph != null:
		_waypoints.append_array(sidewalk_graph.points)

	var focus: Vector3 = _get_focus_position()
	var pedestrian_container: Node3D = _create_container("Pedestrians")
	for index: int in pedestrian_pool_size:
		var pedestrian: CivilianPedestrian = pedestrian_scene.instantiate() as CivilianPedestrian
		pedestrian.name = "Pedestrian%02d" % index
		pedestrian.waypoints = _waypoints
		pedestrian.graph = sidewalk_graph
		pedestrian_container.add_child(pedestrian)
		_pedestrians.append(pedestrian)
		_pedestrian_timers.append(0.0)
		var spawn_index: int = _find_pedestrian_spawn(focus, false)
		if spawn_index == -1:
			pedestrian.deactivate()
		else:
			pedestrian.respawn(_waypoints[spawn_index])

	var money_container: Node3D = _create_container("MoneyDrops")
	for index: int in money_drop_pool_size:
		var pickup: PickupItem = money_pickup_scene.instantiate() as PickupItem
		pickup.name = "MoneyDrop%02d" % index
		pickup.pickup_type = PickupItem.TYPE_MONEY
		pickup.respawn_time = 0.0
		money_container.add_child(pickup)
		pickup.deactivate()
		_money_drops.append(pickup)

	if traffic_path != null and traffic_path.curve != null:
		var traffic_container: Node3D = _create_container("Traffic")
		var stolen_container: Node3D = _create_container("StolenCars")
		var length: float = traffic_path.curve.get_baked_length()
		for index: int in traffic_pool_size:
			var follow: PathFollow3D = PathFollow3D.new()
			follow.name = "TrafficFollow%d" % index
			follow.loop = true
			follow.rotation_mode = PathFollow3D.ROTATION_XY  # Cabecea en las cuestas.
			traffic_path.add_child(follow)

			var model: VehicleModel = TRAFFIC_MODELS[index % TRAFFIC_MODELS.size()]
			var lap: int = index / TRAFFIC_MODELS.size()
			var color: Color = model.get_color(lap) if model != null else TRAFFIC_COLORS[lap % TRAFFIC_COLORS.size()]
			var sedan: SedanBase = drivable_car_scene.instantiate() as SedanBase
			sedan.model = model
			sedan.name = "StolenSedan%d" % index
			stolen_container.add_child(sedan)
			sedan.park_hidden()

			var car: TrafficCar = traffic_car_scene.instantiate() as TrafficCar
			car.name = "TrafficCar%d" % index
			car.model = model
			traffic_container.add_child(car)
			car.setup(traffic_path, follow, sedan, color)
			car.respawn_at(length * float(index) / float(traffic_pool_size))
			_traffic.append(car)
	_build_police()
	_senses.setup(player, _pedestrians, _traffic, _officers, road_graph, sidewalk_graph)
	_is_built = true


func _build_police() -> void:
	var patrol_points: PackedVector3Array = PackedVector3Array()
	if traffic_path != null and traffic_path.curve != null:
		var length: float = traffic_path.curve.get_baked_length()
		var count: int = maxi(floori(length / police_patrol_spacing), 4)
		for index: int in count:
			patrol_points.append(traffic_path.global_transform * traffic_path.curve.sample_baked(length * index / count))
	if road_graph != null:
		_police_spawn_points = road_graph.points.duplicate()
	else:
		_police_spawn_points = patrol_points.duplicate()
		_police_spawn_points.append_array(_waypoints)
	if police_root == null:
		return
	var officer_container: Node3D = _create_container("PoliceOfficers")
	for child: Node in police_root.get_children():
		var police_car: PoliceCar = child as PoliceCar
		if police_car == null:
			continue
		police_car.setup(player, patrol_points, road_graph)
		_police.append(police_car)
		if police_officer_scene == null:
			continue
		var crew: Array[PoliceOfficer] = []
		for seat: int in officers_per_car:
			var officer: PoliceOfficer = police_officer_scene.instantiate() as PoliceOfficer
			officer.name = "%s_Officer%d" % [police_car.name, seat]
			officer_container.add_child(officer)
			officer.global_position = police_car.global_position
			officer.setup(player, sidewalk_graph)
			crew.append(officer)
			_officers.append(officer)
		police_car.assign_officers(crew)

	if police_sedan_scene != null:
		var sedan_container: Node3D = _create_container("PoliceSedans")
		for index: int in _police.size() * police_sedans_per_car:
			var sedan: SedanBase = police_sedan_scene.instantiate() as SedanBase
			sedan.name = "PoliceSedan%d" % index
			sedan_container.add_child(sedan)
			sedan.park_hidden()
			_police_sedans.append(sedan)
		for police_car: PoliceCar in _police:
			_assign_police_sedan(police_car)

	var ammo_container: Node3D = _create_container("AmmoDrops")
	for index: int in ammo_drop_pool_size:
		var pickup: PickupItem = money_pickup_scene.instantiate() as PickupItem
		pickup.name = "AmmoDrop%02d" % index
		pickup.pickup_type = PickupItem.TYPE_AMMO
		pickup.respawn_time = 0.0
		ammo_container.add_child(pickup)
		pickup.deactivate()
		_ammo_drops.append(pickup)


func _create_container(container_name: String) -> Node3D:
	var container: Node3D = Node3D.new()
	container.name = container_name
	add_child(container)
	return container


# --- Reciclado ---------------------------------------------------------------------

func _update_pedestrians(elapsed: float, focus: Vector3, count: int) -> void:
	for step: int in count:
		var index: int = _next_pedestrian
		_next_pedestrian = (_next_pedestrian + 1) % _pedestrians.size()
		var pedestrian: CivilianPedestrian = _pedestrians[index]
		if not pedestrian.is_active():
			_pedestrian_timers[index] -= elapsed
			if _pedestrian_timers[index] <= 0.0:
				var spawn_index: int = _find_pedestrian_spawn(focus, true)
				if spawn_index != -1:
					pedestrian.respawn(_waypoints[spawn_index])
		elif pedestrian.is_dead():
			_pedestrian_timers[index] += elapsed
			var waited: float = _pedestrian_timers[index]
			# Fuera de cámara se recicla al cumplir el tiempo; a la vista espera el doble y, además, a que esté lejos.
			var is_far: bool = pedestrian.global_position.distance_to(focus) > BODY_MIN_DISTANCE
			if waited >= dead_recycle_time and (not _is_in_view(pedestrian.global_position) or (is_far and waited >= dead_recycle_time * 2.0)):
				_park_pedestrian(index)
		elif (pedestrian.is_off_graph() or pedestrian.global_position.distance_to(focus) > despawn_distance) and not _is_in_view(pedestrian.global_position):
			_park_pedestrian(index)


func _park_pedestrian(index: int) -> void:
	_pedestrians[index].deactivate()
	_pedestrian_timers[index] = far_recycle_cooldown


## Peatón que hará de conductor expulsado: primero uno inactivo; si no hay, un
## cadáver o un peatón fuera de cámara y, en último caso, el más lejano. -1 = pool vacío.
func _find_driver_pedestrian(location: Vector3) -> int:
	var best_index: int = -1
	var best_score: float = INF
	for index: int in _pedestrians.size():
		var pedestrian: CivilianPedestrian = _pedestrians[index]
		if not pedestrian.is_active():
			return index
		var score: float = 0.0 if pedestrian.is_dead() else DRIVER_ALIVE_PENALTY
		if _is_in_view(pedestrian.global_position + Vector3.UP):
			score += DRIVER_VISIBLE_PENALTY
		score -= minf(pedestrian.global_position.distance_to(location), MAX_VISIBLE_DISTANCE)
		if score < best_score:
			best_score = score
			best_index = index
	return best_index


func _on_traffic_driver_ejected(exit_position: Vector3, danger_position: Vector3) -> void:
	var index: int = _find_driver_pedestrian(exit_position)
	if index == -1:
		return
	_pedestrian_timers[index] = 0.0
	_pedestrians[index].eject_at(exit_position, danger_position)


## Índice de un punto de ruta válido para aparecer, o -1 si no hay ninguno.
func _find_pedestrian_spawn(focus: Vector3, require_hidden: bool) -> int:
	if _waypoints.is_empty():
		return -1
	var start: int = _rng.randi() % _waypoints.size()
	var fallback: int = -1
	for step: int in _waypoints.size():
		var index: int = (start + step) % _waypoints.size()
		var point: Vector3 = _waypoints[index]
		var distance: float = point.distance_to(focus)
		if distance < spawn_min_distance or distance > spawn_max_distance:
			continue
		var is_hidden: bool = not _is_in_view(point + Vector3.UP)
		if (require_hidden and not is_hidden) or _is_occupied(point):
			continue
		if is_hidden:
			return index
		if fallback == -1:
			fallback = index
	return -1 if require_hidden else fallback


## Dos peatones en el mismo punto se empujarían (y uno podría caer del puente).
func _is_occupied(point: Vector3) -> bool:
	for pedestrian: CivilianPedestrian in _pedestrians:
		if pedestrian.is_active() and pedestrian.global_position.distance_squared_to(point) < SPAWN_CLEARANCE * SPAWN_CLEARANCE:
			return true
	return false


func _update_traffic(focus: Vector3, count: int) -> void:
	for step: int in count:
		var car: TrafficCar = _traffic[_next_traffic]
		_next_traffic = (_next_traffic + 1) % _traffic.size()
		if car.is_stolen():
			var sedan: SedanBase = car.get_drivable_vehicle()
			if sedan.is_driven():
				continue
			if sedan.global_position.distance_to(focus) > stolen_car_recycle_distance and not _is_in_view(sedan.global_position):
				sedan.park_hidden()
				car.respawn_at(_find_traffic_progress(car, focus))
		elif car.is_abandoned():
			if car.global_position.distance_to(focus) > stolen_car_recycle_distance and not _is_in_view(car.global_position):
				car.respawn_at(_find_traffic_progress(car, focus))
		elif car.get_blocked_time() > traffic_stuck_recycle_time and not _is_in_view(car.global_position):
			car.respawn_at(_find_traffic_progress(car, focus))
		elif traffic_recycle_distance > 0.0 and car.global_position.distance_to(focus) > traffic_recycle_distance:
			if not _is_in_view(car.global_position + Vector3.UP):
				var progress: float = _find_traffic_progress(car, focus)
				var point: Vector3 = traffic_path.global_transform * traffic_path.curve.sample_baked(progress)
				if point.distance_to(focus) < traffic_recycle_distance:
					car.respawn_at(progress)


func _update_level_sedans(focus: Vector3) -> void:
	for index: int in _level_sedans.size():
		var sedan: SedanBase = _level_sedans[index]
		if not sedan.get_vehicle_health().is_wrecked():
			continue
		var home: Transform3D = _level_sedan_homes[index]
		if _is_out_of_sight(sedan.global_position, focus) and _is_out_of_sight(home.origin, focus):
			sedan.spawn_at(home, Vector3.ZERO)


## Lejos de la cámara y fuera de su encuadre: se puede reciclar sin que se note.
func _is_out_of_sight(point: Vector3, focus: Vector3) -> bool:
	return point.distance_to(focus) > stolen_car_recycle_distance and not _is_in_view(point + Vector3.UP)


func _find_traffic_progress(car: TrafficCar, focus: Vector3) -> float:
	var curve: Curve3D = traffic_path.curve
	var length: float = curve.get_baked_length()
	var best_progress: float = 0.0
	var best_distance: float = -1.0
	for attempt: int in TRAFFIC_SPAWN_ATTEMPTS:
		var progress: float = _rng.randf() * length
		var point: Vector3 = traffic_path.global_transform * curve.sample_baked(progress)
		if not _is_far_from_other_cars(car, progress, length):
			continue
		var distance: float = point.distance_to(focus)
		var is_in_range: bool = traffic_recycle_distance <= 0.0 or distance < traffic_recycle_distance * TRAFFIC_RANGE_RATIO
		if distance >= traffic_min_spawn_distance and is_in_range and not _is_in_view(point + Vector3.UP):
			return progress
		if distance > best_distance:
			best_distance = distance
			best_progress = progress
	return best_progress


func _is_far_from_other_cars(car: TrafficCar, progress: float, length: float) -> bool:
	for other: TrafficCar in _traffic:
		if other == car or other.is_stolen():
			continue
		var gap: float = absf(fposmod(other.get_progress() - progress + length * 0.5, length) - length * 0.5)
		if gap < traffic_min_spacing:
			return false
	return true


# --- Policía -----------------------------------------------------------------------

func _update_police() -> void:
	var target: Vector3 = _get_player_position()
	# Abatidos que ya nadie ve: de vuelta al pool, listos para otra oleada.
	for officer: PoliceOfficer in _officers:
		if _is_officer_recyclable(officer, target):
			_release_officer(officer)
	for sedan: SedanBase in _police_sedans:
		if sedan.is_parked_hidden() or sedan.is_driven():
			continue
		if sedan.global_position.distance_to(target) > stolen_car_recycle_distance and not _is_in_view(sedan.global_position + Vector3.UP):
			sedan.park_hidden()
	for police_car: PoliceCar in _police:
		_assign_police_sedan(police_car)
		if police_car.global_position.y < target.y - POLICE_FALL_DEPTH and not police_car.is_stolen():
			_reposition_police(police_car, target)
		if _is_out_of_service(police_car):
			_try_return_to_service(police_car, target)
			continue
		if police_car.get_state() != PoliceCar.State.PURSUIT:
			continue  # Desplegada o frenando: sus oficiales siguen en la calle.
		if _is_in_view(police_car.global_position + Vector3.UP):
			continue
		if police_car.global_position.distance_to(target) > police_leash_distance:
			_reposition_police(police_car, target)
	if _wanted_stars > 0:
		_sync_pursuit()


func _is_out_of_service(police_car: PoliceCar) -> bool:
	return police_car.is_abandoned() or police_car.is_stolen()


## Le asigna un sedán libre del pool si no tiene ninguno (el suyo se lo llevaron).
func _assign_police_sedan(police_car: PoliceCar) -> void:
	if police_car.get_drivable_vehicle() != null:
		return
	for sedan: SedanBase in _police_sedans:
		if sedan.is_parked_hidden() and not _is_sedan_assigned(sedan):
			police_car.set_drivable_vehicle(sedan)
			return


func _is_sedan_assigned(sedan: SedanBase) -> bool:
	for police_car: PoliceCar in _police:
		if police_car.get_drivable_vehicle() == sedan:
			return true
	return false


## Patrulla abandonada o robada: vuelve con tripulación nueva si el jugador está lejos,
## no se ve y queda algún oficial disponible (nunca persigue vacía).
func _try_return_to_service(police_car: PoliceCar, target: Vector3) -> void:
	if police_car.global_position.distance_to(target) <= stolen_car_recycle_distance:
		return
	if police_car.is_abandoned() and _is_in_view(police_car.global_position + Vector3.UP):
		return
	# Destruida con oficiales aún combatiendo a pie: espera a que no se vean.
	for officer: PoliceOfficer in police_car.get_officers():
		if officer.is_deployed():
			if not _is_out_of_sight(officer.global_position, target):
				return
			officer.return_to_vehicle()
	_request_crew(police_car)
	if not _has_crew(police_car):
		return
	_reposition_police(police_car, target)
	police_car.start_patrol()  # _sync_pursuit() la llamará si hace falta.


## Sin oficiales en el nivel (police_officer_scene vacía) no se exige tripulación.
func _has_crew(police_car: PoliceCar) -> bool:
	return _officers.is_empty() or police_car.count_alive_officers() > 0


## Completa la tripulación de una patrulla hasta officers_per_car (ver cabecera).
func _request_crew(police_car: PoliceCar) -> void:
	if _officers.is_empty():
		return
	var target: Vector3 = _get_player_position()
	var crew: Array[PoliceOfficer] = []
	for officer: PoliceOfficer in police_car.get_officers():
		if officer.is_alive() and crew.size() < officers_per_car:
			crew.append(officer)
	# 1) Libres en el pool, 2) abatidos reciclables, 3) dentro de patrullas paradas.
	for pass_index: int in 3:
		for officer: PoliceOfficer in _officers:
			if crew.size() >= officers_per_car:
				break
			if crew.has(officer) or not _is_officer_available(officer, police_car, pass_index, target):
				continue
			var owner_car: PoliceCar = officer.get_vehicle() as PoliceCar
			if owner_car != null and owner_car != police_car:
				owner_car.remove_officer(officer)
			officer.restore()
			crew.append(officer)
	police_car.assign_officers(crew)


func _is_officer_available(officer: PoliceOfficer, requester: PoliceCar, pass_index: int, target: Vector3) -> bool:
	var owner_car: PoliceCar = officer.get_vehicle() as PoliceCar
	match pass_index:
		0:
			return owner_car == null and officer.is_in_vehicle()
		1:
			return _is_officer_recyclable(officer, target)
		_:
			# Solo le sobra a una patrulla parada si se queda con otro oficial.
			return (
				officer.is_in_vehicle() and owner_car != null and owner_car != requester
				and not owner_car.is_pursuing() and owner_car.count_alive_officers() > 1
			)


func _is_officer_recyclable(officer: PoliceOfficer, target: Vector3) -> bool:
	return (
		officer.is_dead()
		and officer.get_seconds_dead() > dead_recycle_seconds
		and officer.global_position.distance_to(target) > dead_recycle_distance
		and not _is_in_view(officer.global_position + Vector3.UP * 0.5)
	)


## Devuelve un oficial al pool: sin patrulla, vivo, curado y oculto.
func _release_officer(officer: PoliceOfficer) -> void:
	var owner_car: PoliceCar = officer.get_vehicle() as PoliceCar
	if owner_car != null:
		owner_car.remove_officer(officer)
	officer.restore()


## Ajusta las patrullas que persiguen a las estrellas: 1 estrella = 1, 2 = 2 y agresivas.
func _sync_pursuit() -> void:
	var is_aggressive: bool = _wanted_stars >= GameManager.WantedTier.PATROL_2
	var missing: int = mini(_wanted_stars, _police.size())
	for police_car: PoliceCar in _police:
		police_car.set_aggressive(is_aggressive)
		if police_car.is_pursuing():
			missing -= 1
	while missing > 0:
		var next_car: PoliceCar = _find_available_patrol()
		if next_car == null or not _dispatch(next_car):
			return
		missing -= 1


## La patrulla en servicio más cercana al jugador que no está persiguiendo (o null).
func _find_available_patrol() -> PoliceCar:
	var target: Vector3 = _get_player_position()
	var best: PoliceCar = null
	var best_distance: float = INF
	for police_car: PoliceCar in _police:
		if police_car.is_pursuing() or _is_out_of_service(police_car):
			continue
		var distance: float = police_car.global_position.distance_to(target)
		if distance < best_distance:
			best_distance = distance
			best = police_car
	return best


## Manda una patrulla a perseguir. false si no hay oficiales para tripularla.
func _dispatch(police_car: PoliceCar) -> bool:
	var target: Vector3 = _get_player_position()
	var distance: float = police_car.global_position.distance_to(target)
	var is_close_and_visible: bool = distance <= police_spawn_distance + 15.0 and _is_in_view(police_car.global_position + Vector3.UP)
	_request_crew(police_car)
	if not _has_crew(police_car):
		return false
	if not is_close_and_visible and distance > police_spawn_distance * 0.6:
		_reposition_police(police_car, target)
	police_car.start_pursuit()
	return true


## Coloca la patrulla en el punto candidato más cercano a police_spawn_distance del
## jugador, fuera de cámara y lejos de las otras patrullas, mirando hacia él.
func _reposition_police(police_car: PoliceCar, target: Vector3) -> void:
	var best_point: Vector3 = police_car.global_position
	var best_score: float = INF
	for point: Vector3 in _police_spawn_points:
		var score: float = absf(point.distance_to(target) - police_spawn_distance)
		if _is_in_view(point + Vector3.UP):
			score += 1000.0
		for other: PoliceCar in _police:
			if other != police_car and other.global_position.distance_to(point) < 8.0:
				score += 500.0
		if score < best_score:
			best_score = score
			best_point = point
	var facing: Vector3 = target
	if road_graph != null:
		facing = road_graph.get_steering_point(best_point, target, POLICE_FACING_DISTANCE)
	var to_target: Vector3 = facing - best_point
	var yaw: float = atan2(-to_target.x, -to_target.z)
	police_car.place_at(Transform3D(Basis(Vector3.UP, yaw), Vector3(best_point.x, best_point.y + POLICE_SPAWN_HEIGHT, best_point.z)))
	_request_crew(police_car)


func _on_wanted_level_changed(stars: int, _star_progress: float, _is_evading: bool) -> void:
	if not _is_built or stars == _wanted_stars:
		return  # También llega por cada avance de star_progress.
	_wanted_stars = stars
	if stars > 0:
		_sync_pursuit()
	else:
		# Fin de la búsqueda (evasión o arresto): los vivos suben y se curan; los
		# abatidos se quedan en el suelo hasta que sean reciclables (sin pop-in).
		for police_car: PoliceCar in _police:
			for officer: PoliceOfficer in police_car.get_officers():
				if officer.is_alive():
					officer.restore()
			if _is_out_of_service(police_car):
				continue
			if police_car.is_pursuing():
				police_car.start_patrol()
			_request_crew(police_car)


func _on_police_officer_down(_officer: Node3D, location: Vector3) -> void:
	if _officer_drop_is_ammo and not _ammo_drops.is_empty():
		var ammo: PickupItem = _ammo_drops[_next_ammo_drop]
		_next_ammo_drop = (_next_ammo_drop + 1) % _ammo_drops.size()
		ammo.spawn_at(location, officer_ammo_amount)
	elif not _money_drops.is_empty():
		var cash: PickupItem = _money_drops[_next_money_drop]
		_next_money_drop = (_next_money_drop + 1) % _money_drops.size()
		cash.spawn_at(location, _rng.randi_range(officer_money_min, officer_money_max))
	_officer_drop_is_ammo = not _officer_drop_is_ammo


func _on_player_entered_vehicle(vehicle: Node3D) -> void:
	_player_vehicle = vehicle


func _on_player_exited_vehicle(_vehicle: Node3D) -> void:
	_player_vehicle = null


# --- Utilidades --------------------------------------------------------------------

## Posición real del jugador: la de su coche si conduce (el nodo Player se queda
## oculto donde subió).
func _get_player_position() -> Vector3:
	if _player_vehicle != null:
		return _player_vehicle.global_position
	return player.global_position if player != null else global_position


## Punto de referencia para distancias: la cámara activa (sigue al jugador a pie o
## en coche); si no hay, el jugador.
func _get_focus_position() -> Vector3:
	var camera: Camera3D = get_viewport().get_camera_3d()
	if camera != null:
		return camera.global_position
	return player.global_position if player != null else global_position


func _is_in_view(point: Vector3) -> bool:
	var camera: Camera3D = get_viewport().get_camera_3d()
	if camera == null:
		return false
	return camera.global_position.distance_to(point) < MAX_VISIBLE_DISTANCE and camera.is_position_in_frustum(point)


func _on_pedestrian_hit(pedestrian: Node3D, _damage: float, is_fatal: bool) -> void:
	if not is_fatal or _money_drops.is_empty():
		return
	var drop: PickupItem = _money_drops[_next_money_drop]
	_next_money_drop = (_next_money_drop + 1) % _money_drops.size()
	drop.spawn_at(pedestrian.global_position, _rng.randi_range(money_drop_min, money_drop_max))
