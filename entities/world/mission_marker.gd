class_name MissionMarker
extends Area3D
## Marcador de misión terrenal: un aro translúcido a ras de suelo y, en el centro, un
## objeto real (maletín, paquete o tarima). Al pisarlo el jugador a pie o en un coche que
## conduce, emite player_reached (solo mientras está activo).
##
## Lo usa MissionManager (res://core/mission_manager.gd), que activa y desactiva
## sus marcadores con set_active(). Un marcador inactivo se oculta y no procesa.
## Comprueba los cuerpos superpuestos cada CHECK_INTERVAL s en vez de depender
## solo de body_entered: así detecta al jugador que ya estaba dentro al activarse
## o que sube a un coche estando encima.
##
## El aro lo dibuja el shader (mission_marker.gdshader), sin _process(). La
## primera vez que se activa, ArtRoot se apoya en el suelo siguiendo su pendiente.
##
## Capas: collision_layer = 0; collision_mask = WORLD (jugador) | VEHICLES (coches).
##
## Nodos requeridos (definidos en res://entities/world/mission_marker.tscn):
##   MissionMarker (Area3D)
##   ├── CollisionShape3D (CylinderShape3D)
##   ├── ArtRoot (Node3D)
##   │   ├── Ring (MeshInstance3D, CylinderMesh plano con mission_marker.gdshader)
##   │   └── Briefcase, Package, Pallet (Node3D; solo se ve el de `prop`)
##   └── Label (Label3D pequeño y quieto, visible solo de cerca)

signal player_reached(marker: MissionMarker)

const PLAYER_GROUP: StringName = &"player"
const CHECK_INTERVAL: float = 0.1
const MARKER_COLOR_PARAMETER: StringName = &"marker_color"

## Objeto del centro.
enum Prop { BRIEFCASE, PACKAGE, PALLET }

## Texto del letrero (solo se lee de cerca).
@export var label_text: String = "ENCARGO"
## Color del aro; el alfa es su opacidad máxima.
@export var marker_color: Color = Color(0.93, 0.79, 0.45, 0.35)
@export var prop: Prop = Prop.BRIEFCASE
@export var start_active: bool = true

var _is_active: bool = false
var _check_timer: float = 0.0
var _is_settled: bool = false

@onready var _art_root: Node3D = $ArtRoot
@onready var _ring: MeshInstance3D = $ArtRoot/Ring
@onready var _props: Array[Node3D] = [$ArtRoot/Briefcase, $ArtRoot/Package, $ArtRoot/Pallet]
@onready var _label: Label3D = $Label


func _ready() -> void:
	collision_layer = 0
	collision_mask = PhysicsLayers.WORLD | PhysicsLayers.VEHICLES
	monitorable = false
	_ring.set_instance_shader_parameter(MARKER_COLOR_PARAMETER, marker_color)
	for index: int in _props.size():
		_props[index].visible = index == prop
	_label.text = label_text
	set_active(start_active)
	ArtUtils.set_dynamic_gi(self)


func _physics_process(delta: float) -> void:
	_check_timer -= delta
	if _check_timer > 0.0:
		return
	_check_timer = CHECK_INTERVAL
	if not _is_settled:
		_is_settled = GroundProbe.settle(_art_root, global_rotation.y)
	for body: Node3D in get_overlapping_bodies():
		if _is_player_body(body):
			player_reached.emit(self)
			return


func set_active(active: bool) -> void:
	_is_active = active
	visible = active
	_check_timer = 0.0
	set_physics_process(active)


func is_active() -> bool:
	return _is_active


func _is_player_body(body: Node3D) -> bool:
	if body.is_in_group(PLAYER_GROUP):
		return true
	var car: SedanBase = body as SedanBase
	return car != null and car.is_driven()
