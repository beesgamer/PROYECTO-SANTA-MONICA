class_name PickupItem
extends Area3D
## Objeto recogible reutilizable: dinero, salud o munición. Es un objeto real tirado en
## el suelo: no flota, no gira y solo se ilumina un poco cuando el jugador está cerca.
##
## Al tocarlo el jugador (grupo "player"):
##   "money"  → GameManager.add_money(amount)
##   "health" → GameManager.heal(amount)  (no se consume con la salud al máximo)
##   "ammo"   → Player.add_ammo(amount) → WeaponSystem (arma equipada, o pistola)
## Luego se oculta y, si respawn_time > 0, reaparece en el mismo sitio: se reutiliza
## el nodo en lugar de liberarlo (nada de queue_free()).
##
## Suelo: al empezar y en cada spawn_at() un rayo (GroundProbe) lleva el origen del nodo
## al pavimento, alineado con la pendiente; la malla queda media altura por encima.
##
## Pool: PopulationManager crea varios con respawn_time = 0, los oculta con deactivate()
## y los activa con spawn_at() donde cae un peatón o un oficial.
##
## Nodos requeridos (definidos en res://entities/pickups/pickup_item.tscn):
##   PickupItem (Area3D) ├── CollisionShape3D (SphereShape3D)
##                       └── Mesh (MeshInstance3D; su malla se elige en _ready() según
##                           pickup_type)

const PLAYER_GROUP: StringName = &"player"
const TYPE_MONEY: String = "money"
const TYPE_HEALTH: String = "health"
const TYPE_AMMO: String = "ammo"
const PICKUP_SHADER: Shader = preload("res://entities/pickups/pickup_item.gdshader")
const HIGHLIGHT_PARAMETER: StringName = &"highlight"
## Segundos entre comprobaciones de distancia al jugador.
const CHECK_INTERVAL: float = 0.2
const HIGHLIGHT_FADE_SPEED: float = 3.0
## Pasos de física que espera al suelo del nivel antes de quedarse donde está.
const MAX_SETTLE_ATTEMPTS: int = 30

@export_enum("money", "health", "ammo") var pickup_type: String = "money"
@export var amount: int = 50
## Segundos hasta reaparecer tras recogerlo (0 = no reaparece).
@export var respawn_time: float = 20.0
## Distancia (m) a la que el objeto empieza a resaltar.
@export var highlight_distance: float = 4.0

var _is_available: bool = true
var _settle_attempts: int = 0
var _player: Node3D
var _check_timer: float = 0.0
var _highlight: float = 0.0
var _highlight_target: float = 0.0

@onready var _mesh_instance: MeshInstance3D = $Mesh


func _ready() -> void:
	_check_timer = randf() * CHECK_INTERVAL  # Reparte las comprobaciones entre frames.
	_mesh_instance.mesh = get_type_mesh(pickup_type)
	_mesh_instance.position.y = _mesh_instance.mesh.get_aabb().size.y * 0.5
	body_entered.connect(_on_body_entered)
	ArtUtils.set_dynamic_gi(self)


## Solo hasta encontrar el suelo: en el primer paso puede no estar cargado todavía.
func _physics_process(_delta: float) -> void:
	_settle_attempts += 1
	if GroundProbe.settle(self, randf() * TAU) or _settle_attempts >= MAX_SETTLE_ATTEMPTS:
		set_physics_process(false)


func _process(delta: float) -> void:
	_check_timer -= delta
	if _check_timer <= 0.0:
		_check_timer = CHECK_INTERVAL
		_highlight_target = 1.0 if _is_player_near() else 0.0
	if not is_equal_approx(_highlight, _highlight_target):
		_set_highlight(move_toward(_highlight, _highlight_target, HIGHLIGHT_FADE_SPEED * delta))


func is_available() -> bool:
	return _is_available


## Coloca el pickup en el suelo bajo `world_position` con otra cantidad y lo activa.
func spawn_at(world_position: Vector3, new_amount: int) -> void:
	amount = new_amount
	global_position = world_position
	_settle_attempts = 0
	set_physics_process(not GroundProbe.settle(self, randf() * TAU))
	_set_available(true)


## Lo oculta sin reaparecer (queda libre en el pool).
func deactivate() -> void:
	_set_available(false)


func _on_body_entered(body: Node3D) -> void:
	if not _is_available or not body.is_in_group(PLAYER_GROUP):
		return
	if _apply_to(body):
		_set_available(false)
		if respawn_time > 0.0:
			get_tree().create_timer(respawn_time).timeout.connect(_set_available.bind(true))


func _apply_to(body: Node3D) -> bool:
	match pickup_type:
		TYPE_MONEY:
			GameManager.add_money(amount)
			EventBus.money_collected.emit(amount)
			return true
		TYPE_HEALTH:
			return GameManager.heal(float(amount)) > 0.0
		TYPE_AMMO:
			var player: Player = body as Player
			return player != null and player.add_ammo(amount)
	push_warning("PickupItem: tipo desconocido '%s'" % pickup_type)
	return false


func _set_available(is_available: bool) -> void:
	_is_available = is_available
	visible = is_available
	_highlight_target = 0.0
	_set_highlight(0.0)
	set_process(is_available)
	set_deferred(&"monitoring", is_available)


func _is_player_near() -> bool:
	if not is_instance_valid(_player):
		_player = get_tree().get_first_node_in_group(PLAYER_GROUP) as Node3D
	return (
		_player != null and _player.is_visible_in_tree()
		and global_position.distance_to(_player.global_position) < highlight_distance
	)


func _set_highlight(value: float) -> void:
	_highlight = value
	_mesh_instance.set_instance_shader_parameter(HIGHLIGHT_PARAMETER, value)


# ---------------------------------------------------------------------------
# Mallas: una por tipo, compartida, de una sola superficie (un draw call por objeto).
# ---------------------------------------------------------------------------
static var _type_meshes: Dictionary[String, ArrayMesh] = {}
static var _material: ShaderMaterial


## Malla del tipo; también la usa ShopPoint para mostrar el artículo.
static func get_type_mesh(type: String) -> ArrayMesh:
	if not _type_meshes.has(type):
		var tool: SurfaceTool = SurfaceTool.new()
		tool.begin(Mesh.PRIMITIVE_TRIANGLES)
		match type:
			TYPE_HEALTH:  # Botiquín cerrado, con la cruz en la tapa.
				_add_box(tool, Vector3.ZERO, Vector3(0.38, 0.14, 0.27), Color(0.83, 0.82, 0.78))
				_add_box(tool, Vector3(0.0, 0.02, 0.0), Vector3(0.39, 0.012, 0.28), Color(0.45, 0.45, 0.44))
				_add_box(tool, Vector3(0.0, 0.071, 0.0), Vector3(0.15, 0.004, 0.05), Color(0.68, 0.12, 0.12))
				_add_box(tool, Vector3(0.0, 0.071, 0.0), Vector3(0.05, 0.005, 0.15), Color(0.68, 0.12, 0.12))
				_add_box(tool, Vector3(0.0, 0.02, 0.15), Vector3(0.12, 0.03, 0.03), Color(0.2, 0.2, 0.2))
			TYPE_AMMO:  # Lata de munición metálica.
				_add_box(tool, Vector3.ZERO, Vector3(0.32, 0.18, 0.17), Color(0.26, 0.29, 0.18))
				_add_box(tool, Vector3(0.0, 0.085, 0.0), Vector3(0.34, 0.03, 0.19), Color(0.21, 0.24, 0.15))
				_add_box(tool, Vector3(0.0, 0.105, 0.0), Vector3(0.14, 0.012, 0.03), Color(0.1, 0.1, 0.1))
				_add_box(tool, Vector3(0.0, -0.01, 0.0), Vector3(0.2, 0.04, 0.174), Color(0.72, 0.6, 0.25))
			_:  # Fajo de billetes con su faja, y otro cruzado encima.
				_add_box(tool, Vector3.ZERO, Vector3(0.3, 0.05, 0.14), Color(0.38, 0.5, 0.36))
				_add_box(tool, Vector3.ZERO, Vector3(0.06, 0.054, 0.144), Color(0.82, 0.78, 0.66))
				_add_box(tool, Vector3(0.03, 0.045, 0.02), Vector3(0.14, 0.04, 0.27), Color(0.43, 0.55, 0.4))
				_add_box(tool, Vector3(0.03, 0.045, 0.02), Vector3(0.144, 0.044, 0.05), Color(0.82, 0.78, 0.66))
		if _material == null:
			_material = ShaderMaterial.new()
			_material.shader = PICKUP_SHADER
		tool.set_material(_material)
		_type_meshes[type] = _recenter(tool.commit())
	return _type_meshes[type]


static func _add_box(tool: SurfaceTool, center: Vector3, size: Vector3, color: Color) -> void:
	var linear: Color = color.srgb_to_linear()
	for face: int in 6:
		var axis: int = face % 3
		var normal: Vector3 = Vector3.ZERO
		normal[axis] = 1.0 if face < 3 else -1.0
		var side: Vector3 = Vector3.ZERO
		side[(axis + 1) % 3] = 1.0
		var up: Vector3 = normal.cross(side)
		# Godot pinta las caras en sentido horario vistas desde fuera.
		for corner: Vector2 in [
			Vector2(-1, -1), Vector2(-1, 1), Vector2(1, 1), Vector2(-1, -1), Vector2(1, 1), Vector2(1, -1),
		]:
			tool.set_color(linear)
			tool.set_normal(normal)
			tool.add_vertex(center + (normal + side * corner.x + up * corner.y) * size * 0.5)


## Centra la malla en altura, para que media altura baste para apoyarla.
static func _recenter(mesh: ArrayMesh) -> ArrayMesh:
	var offset: Vector3 = Vector3(0.0, -mesh.get_aabb().get_center().y, 0.0)
	var tool: SurfaceTool = SurfaceTool.new()
	tool.append_from(mesh, 0, Transform3D(Basis.IDENTITY, offset))
	tool.set_material(mesh.surface_get_material(0))
	return tool.commit()
