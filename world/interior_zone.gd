class_name InteriorZone
extends Area3D
## Interior abierto sin pantalla de carga. Reutilizable: instancia
## res://world/interior_zone.tscn dentro del local y ajusta zone_size.
##
## Al entrar el jugador a pie (o conduciendo, con include_vehicles):
##   - emite EventBus.interior_entered(interior_name); DayNightCycle atenúa poco a poco
##     la luz exterior (es el único que escribe la DirectionalLight3D);
##   - enciende las luces hijas (cualquier Light3D bajo este nodo);
##   - oculta los nodos de hide_when_inside y acorta la distancia de dibujado de la
##     cámara a interior_view_distance.
## Al salir lo restaura todo al instante y emite EventBus.interior_exited.
##
## Ocultar un nodo no quita su colisión. Elige en hide_when_inside cosas que no se vean
## por la puerta. Con 2 luces hijas basta para un local.
##
## Nodos requeridos (definidos en res://world/interior_zone.tscn):
##   InteriorZone (Area3D)
##   ├── CollisionShape3D (BoxShape3D; su tamaño lo pone zone_size)
##   └── Lights (Node3D) → LightA, LightB (OmniLight3D, sin sombras)

const PLAYER_GROUP: StringName = &"player"
const CHECK_INTERVAL: float = 0.1

@export var interior_name: String = "Interior"
## Tamaño (m) de la zona; el origen del nodo queda en el centro del suelo.
@export var zone_size: Vector3 = Vector3(8.0, 3.0, 8.0)
@export var hide_when_inside: Array[Node3D] = []
## Distancia de dibujado (m) de la cámara dentro del local. 0 = no cambiarla.
@export var interior_view_distance: float = 80.0
## true = también cuenta entrar conduciendo (talleres, estacionamientos).
@export var include_vehicles: bool = false

var _is_player_inside: bool = false
var _lights: Array[Light3D] = []
## Solo los nodos que ocultó esta zona: los que ya estaban ocultos se quedan así.
var _hidden_nodes: Array[Node3D] = []
var _camera: Camera3D
var _camera_far: float = 0.0
var _check_timer: float = 0.0

@onready var _collision_shape: CollisionShape3D = $CollisionShape3D


func _ready() -> void:
	collision_layer = 0
	collision_mask = PhysicsLayers.WORLD
	monitorable = false
	var box: BoxShape3D = BoxShape3D.new()
	box.size = zone_size
	_collision_shape.shape = box
	_collision_shape.position = Vector3(0.0, zone_size.y * 0.5, 0.0)
	for node: Node in find_children("*", "Light3D", true, false):
		var light: Light3D = node as Light3D
		light.visible = false
		# Con energía 0 la luz se descarta: así un local pequeño usa solo una de las dos.
		if light.light_energy > 0.0:
			_lights.append(light)
	set_physics_process(include_vehicles)
	if include_vehicles:
		collision_mask |= PhysicsLayers.VEHICLES
		EventBus.player_entered_vehicle.connect(_on_player_vehicle_changed)
		EventBus.player_exited_vehicle.connect(_on_player_vehicle_changed)
	else:
		body_entered.connect(_on_body_entered)
		body_exited.connect(_on_body_exited)


## Solo con include_vehicles: subir o bajar del coche dentro no genera entradas ni
## salidas fiables, así que se comprueba quién está dentro.
func _physics_process(delta: float) -> void:
	_check_timer -= delta
	if _check_timer > 0.0:
		return
	_check_timer = CHECK_INTERVAL
	var is_present: bool = false
	for body: Node3D in get_overlapping_bodies():
		var sedan: SedanBase = body as SedanBase
		if body.is_in_group(PLAYER_GROUP) or (sedan != null and sedan.is_driven()):
			is_present = true
	if is_present and not _is_player_inside:
		_enter()
	elif not is_present and _is_player_inside:
		_leave()


func _exit_tree() -> void:
	if _is_player_inside:
		_leave()


func is_player_inside() -> bool:
	return _is_player_inside


func _enter() -> void:
	_is_player_inside = true
	for light: Light3D in _lights:
		light.visible = true
	for node: Node3D in hide_when_inside:
		if node != null and node.visible:
			node.visible = false
			_hidden_nodes.append(node)
	_camera = get_viewport().get_camera_3d()
	if _camera != null and interior_view_distance > 0.0:
		_camera_far = _camera.far
		_camera.far = minf(_camera_far, interior_view_distance)
	EventBus.interior_entered.emit(interior_name)


func _leave() -> void:
	_is_player_inside = false
	for light: Light3D in _lights:
		light.visible = false
	for node: Node3D in _hidden_nodes:
		if is_instance_valid(node):
			node.visible = true
	_hidden_nodes.clear()
	if is_instance_valid(_camera) and _camera_far > 0.0:
		_camera.far = _camera_far
	_camera = null
	_camera_far = 0.0
	EventBus.interior_exited.emit(interior_name)


## Cambió la cámara activa (jugador ↔ coche): devuelve su alcance a la anterior.
func _on_player_vehicle_changed(_vehicle: Node3D) -> void:
	if _is_player_inside:
		_leave()
	_check_timer = CHECK_INTERVAL


func _on_body_entered(body: Node3D) -> void:
	if not _is_player_inside and body.is_in_group(PLAYER_GROUP):
		_enter()


func _on_body_exited(body: Node3D) -> void:
	if _is_player_inside and body.is_in_group(PLAYER_GROUP):
		_leave()
