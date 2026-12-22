class_name VehicleArt
extends RefCounted
## Conecta el arte de un vehículo (ArtRoot) con su comportamiento: inclinación, ruedas,
## pintura y luces. Busca las piezas por nombre (ArtUtils) y todas son opcionales:
##   BodyMesh*, Paint*       → reciben la pintura del coche
##   Headlight*, Taillight*  → lentes que brillan al encenderse
##   WheelFL/FR/RL/RR        → Node3D (o malla) con el origen en el centro de la rueda
##
## Solo mueve nodos visuales: la colisión no se inclina y las ruedas no siguen la
## inclinación de la carrocería.
##
## Sombra: una sola malla (`ShadowProxy`, solo sombra, hija de ArtRoot para inclinarse con la carrocería)
## junta la silueta de todas las piezas que proyectaban sombra, y estas dejan de proyectarla. Antes cada
## pieza y cada superficie era una llamada de dibujo por cascada (~15 por coche); ahora es una. La malla se
## comparte entre los vehículos con las mismas piezas en el mismo sitio.

const BODY_DISTANCE: float = 175.0
const SMALL_PART_DISTANCE: float = 85.0
const WHEEL_NAMES: Array[String] = ["WheelFL", "WheelFR", "WheelRL", "WheelRR"]
## Las mallas de carrocería se guardan con el origen a esta altura (m) del suelo.
const MODEL_ORIGIN_HEIGHT: float = 0.55
const ALERT_COLOR: Color = Color(1.0, 0.2, 0.05, 0.55)
const MAX_ROLL: float = deg_to_rad(4.0)
## Cabeceo máximo: morro arriba al acelerar y morro abajo al frenar.
const MAX_PITCH: float = deg_to_rad(2.5)
const ROLL_PER_ACCELERATION: float = 0.008
const PITCH_PER_ACCELERATION: float = 0.004
## Suavizado exponencial: se acerca al objetivo sin pasarse, no rebota.
const LEAN_SMOOTHING: float = 6.0
const SHADOW_PROXY_NAME: StringName = &"ShadowProxy"

var _art_root: Node3D
var _model: VehicleModel
var _art_rest: Transform3D = Transform3D.IDENTITY
var _taillight_omni: VehicleTaillight
var _paint_meshes: Array[MeshInstance3D] = []
var _taillights: Array[MeshInstance3D] = []
var _headlights: Array[MeshInstance3D] = []
var _wheels: Array[Node3D] = []
## Por rueda: reposo en el espacio del vehículo e inversa de su padre respecto a ArtRoot.
var _wheel_rests: Array[Transform3D] = []
var _wheel_parent_inverses: Array[Transform3D] = []
var _mounts: Array[Node3D] = []
var _mount_rests: Array[Transform3D] = []
var _lean: Vector3 = Vector3.ZERO
var _wheel_spin: float = 0.0
var _is_braking: bool = false
## De noche y en marcha: luces traseras de posición.
var _are_tail_lights_on: bool = false
## Destruido: todas las mallas con el material quemado y sus overrides guardados.
var _is_wrecked: bool = false
var _all_meshes: Array[MeshInstance3D] = []
var _saved_overrides: Array[Material] = []

static var _shadow_meshes: Dictionary[String, ArrayMesh] = {}


## `vehicle` es la raíz del vehículo; debe estar ya en el árbol. Con `model`, las mallas del sedán
## se cambian por las suyas antes de buscar las piezas.
func _init(vehicle: Node3D, art_root: Node3D, taillight_omni: VehicleTaillight, model: VehicleModel = null) -> void:
	_art_root = art_root
	_model = model
	if model != null:
		_apply_model(model)
	_art_rest = art_root.transform
	_taillight_omni = taillight_omni
	_paint_meshes = ArtUtils.find_meshes(art_root, "BodyMesh*")
	_paint_meshes.append_array(ArtUtils.find_meshes(art_root, "Paint*"))
	_taillights = ArtUtils.find_meshes(art_root, "Taillight*")
	_headlights = ArtUtils.find_meshes(art_root, "Headlight*")
	_all_meshes = ArtUtils.find_meshes(art_root, "*")
	_all_meshes = _all_meshes.filter(func(mesh: MeshInstance3D) -> bool: return mesh.name != SHADOW_PROXY_NAME)
	_set_ranges()
	_build_shadow_proxy()
	var to_vehicle: Transform3D = vehicle.global_transform.affine_inverse()
	var to_art: Transform3D = art_root.global_transform.affine_inverse()
	for wheel_name: String in WHEEL_NAMES:
		var wheel: Node3D = ArtUtils.find_node3d(art_root, wheel_name)
		_wheels.append(wheel)
		if wheel == null:
			_wheel_rests.append(Transform3D.IDENTITY)
			_wheel_parent_inverses.append(Transform3D.IDENTITY)
			continue
		_wheel_rests.append(to_vehicle * wheel.global_transform)
		_wheel_parent_inverses.append((to_art * wheel.get_parent_node_3d().global_transform).affine_inverse())


func _build_shadow_proxy() -> void:
	var to_art: Transform3D = _art_root.global_transform.affine_inverse()
	var casters: Array[MeshInstance3D] = []
	var key: String = ""
	for mesh: MeshInstance3D in _all_meshes:
		if mesh.mesh == null or not _shown_in_art(mesh) or mesh.cast_shadow == GeometryInstance3D.SHADOW_CASTING_SETTING_OFF:
			continue
		casters.append(mesh)
		key += "%d %s;" % [mesh.mesh.get_instance_id(), to_art * mesh.global_transform]
	if casters.is_empty():
		return
	var shadow_mesh: ArrayMesh = _shadow_meshes.get(key) as ArrayMesh
	if shadow_mesh == null:
		shadow_mesh = _merge_silhouette(casters, to_art)
		_shadow_meshes[key] = shadow_mesh
	if shadow_mesh.get_surface_count() == 0:
		return
	var proxy: MeshInstance3D = MeshInstance3D.new()
	proxy.name = SHADOW_PROXY_NAME
	proxy.mesh = shadow_mesh
	proxy.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
	proxy.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
	proxy.visibility_range_end = BODY_DISTANCE
	_art_root.add_child(proxy)
	DetailRanges.soften(proxy)
	for mesh: MeshInstance3D in casters:
		mesh.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		mesh.set_meta(&"sombra_en_proxy", true)


## Visible dentro de ArtRoot (el vehículo entero puede estar oculto en su pool).
func _shown_in_art(node: Node3D) -> bool:
	var current: Node3D = node
	while current != null and current != _art_root:
		if not current.visible:
			return false
		current = current.get_parent_node_3d()
	return true


static func _merge_silhouette(casters: Array[MeshInstance3D], to_art: Transform3D) -> ArrayMesh:
	var vertices: PackedVector3Array = PackedVector3Array()
	var indices: PackedInt32Array = PackedInt32Array()
	for caster: MeshInstance3D in casters:
		var xform: Transform3D = to_art * caster.global_transform
		var mesh: Mesh = caster.mesh
		for surface: int in mesh.get_surface_count():
			if not _surface_casts(caster, surface):
				continue
			if mesh is ArrayMesh and (mesh as ArrayMesh).surface_get_primitive_type(surface) != Mesh.PRIMITIVE_TRIANGLES:
				continue
			var arrays: Array = mesh.surface_get_arrays(surface)
			var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX] as PackedVector3Array
			var base: int = vertices.size()
			for point: Vector3 in points:
				vertices.append(xform * point)
			var source: Variant = arrays[Mesh.ARRAY_INDEX]
			if source is PackedInt32Array:
				for index: int in source as PackedInt32Array:
					indices.append(base + index)
			else:
				for index: int in points.size():
					indices.append(base + index)
	var merged: ArrayMesh = ArrayMesh.new()
	if indices.is_empty():
		return merged
	var arrays_out: Array = []
	arrays_out.resize(Mesh.ARRAY_MAX)
	arrays_out[Mesh.ARRAY_VERTEX] = vertices
	arrays_out[Mesh.ARRAY_INDEX] = indices
	merged.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays_out)
	return merged


## Las superficies con mezcla alfa no proyectan sombra en Godot: tampoco entran en la silueta.
static func _surface_casts(caster: MeshInstance3D, surface: int) -> bool:
	var material: Material = caster.get_active_material(surface)
	if material is BaseMaterial3D:
		return (material as BaseMaterial3D).transparency != BaseMaterial3D.TRANSPARENCY_ALPHA
	if material is ShaderMaterial and (material as ShaderMaterial).shader != null:
		var code: String = (material as ShaderMaterial).shader.code
		if code.contains("depth_draw_never"):
			return false
		var writes_alpha: bool = code.contains("ALPHA =") or code.contains("ALPHA=")
		return not writes_alpha or code.contains("depth_prepass_alpha") or code.contains("ALPHA_SCISSOR")
	return true


## Nodo fuera de ArtRoot (p. ej. SirenMount) que debe inclinarse con la carrocería.
func add_mount(mount: Node3D) -> void:
	_mounts.append(mount)
	_mount_rests.append(mount.transform)


func _apply_model(model: VehicleModel) -> void:
	var body: MeshInstance3D = ArtUtils.find_meshes(_art_root, "BodyMesh")[0]
	var parts: Dictionary[String, ArrayMesh] = {
		"BodyMesh": model.body, "CabinMesh": model.glass, "PaintRoof": model.roof, "TrimMesh": model.trim,
		"HeadlightL": model.headlight, "HeadlightR": model.headlight, "TaillightL": model.taillight, "TaillightR": model.taillight,
	}
	for part: String in parts:
		for mesh: MeshInstance3D in ArtUtils.find_meshes(_art_root, part):
			mesh.mesh = parts[part]
			if part.begins_with("Headlight") or part.begins_with("Taillight"):
				var spot: Vector3 = model.headlight_position if part.begins_with("Headlight") else model.taillight_position
				spot.y -= MODEL_ORIGIN_HEIGHT
				if part.ends_with("L"):
					spot.x = -spot.x
					mesh.scale.x = -1.0
				mesh.position = spot
	for extra: ArrayMesh in model.extras:
		var node: MeshInstance3D = MeshInstance3D.new()
		node.name = "Extra%d" % model.extras.find(extra)
		node.mesh = extra
		body.add_child(node)


## La carrocería, las llantas y las defensas acaban a la vez: antes el coche perdía las piezas una
## a una y quedaba flotando. Solo los rines y otros detalles chicos se van antes.
func _set_ranges() -> void:
	for mesh: MeshInstance3D in _all_meshes:
		if mesh.visibility_range_end > 0.0:
			var is_small: bool = mesh.name.begins_with("Spoke") or mesh.name.begins_with("Rim")
			mesh.visibility_range_end = SMALL_PART_DISTANCE if is_small else BODY_DISTANCE
			DetailRanges.soften(mesh)


func set_paint(color: Color) -> void:
	var material: ShaderMaterial = MaterialLibrary.get_paint(color, _model)
	for mesh: MeshInstance3D in _paint_meshes:
		mesh.material_override = material


func get_headlight_lenses() -> Array[MeshInstance3D]:
	return _headlights


## Cuelga un efecto (humo, fuego) del arte para que se incline con la carrocería.
func attach(effect: Node3D, world_position: Vector3) -> void:
	_art_root.add_child(effect)
	effect.global_position = world_position


# --- Destrucción -----------------------------------------------------------------

## Tinte rojo de aviso antes de explotar.
func set_alert(is_on: bool) -> void:
	var material: Material = MaterialLibrary.get_flash(ALERT_COLOR) if is_on else null
	for mesh: MeshInstance3D in _all_meshes:
		mesh.material_overlay = material


## Ennegrece el vehículo entero, o le devuelve sus materiales.
func set_wrecked(is_wrecked: bool) -> void:
	if is_wrecked == _is_wrecked:
		return
	if is_wrecked:
		set_brake_lights(false)
		_saved_overrides.clear()
		for mesh: MeshInstance3D in _all_meshes:
			_saved_overrides.append(mesh.material_override)
			mesh.material_override = MaterialLibrary.get_charred()
	else:
		for index: int in _all_meshes.size():
			_all_meshes[index].material_override = _saved_overrides[index]
	_is_wrecked = is_wrecked


# --- Luces de freno --------------------------------------------------------------

## Lentes traseras brillantes y TaillightOmni (luz roja real sobre el pavimento).
func set_brake_lights(is_braking_now: bool) -> void:
	if is_braking_now == _is_braking or _is_wrecked:
		return
	_is_braking = is_braking_now
	_refresh_taillights()
	_taillight_omni.set_lit(is_braking_now)


## Luces de posición: las sigue VehicleHeadlight.lit_changed.
func set_tail_lights(is_on: bool) -> void:
	_are_tail_lights_on = is_on
	if not _is_wrecked:
		_refresh_taillights()


func _refresh_taillights() -> void:
	var material: Material = null
	if _is_braking:
		material = MaterialLibrary.get_brake_light()
	elif _are_tail_lights_on:
		material = MaterialLibrary.get_tail_light()
	for lens: MeshInstance3D in _taillights:
		lens.material_override = material


func is_braking() -> bool:
	return _is_braking


## Intermitentes de emergencia: parpadean a la vez las luces de delante y de detrás.
func set_hazards(is_on: bool) -> void:
	if _is_wrecked:
		return
	set_brake_lights(is_on)
	var material: Material = MaterialLibrary.get_headlight_on() if is_on else null
	for lens: MeshInstance3D in _headlights:
		lens.material_override = material


# --- Inclinación -----------------------------------------------------------------

## forward_acceleration (m/s²): positiva = acelera, la carrocería se echa atrás.
## yaw_rate (rad/s): positivo = gira a la izquierda, la carrocería cae a la derecha.
func update_lean(delta: float, forward_acceleration: float, forward_speed: float, yaw_rate: float) -> void:
	var target_pitch: float = clampf(forward_acceleration * PITCH_PER_ACCELERATION, -MAX_PITCH, MAX_PITCH)
	var target_roll: float = clampf(-forward_speed * yaw_rate * ROLL_PER_ACCELERATION, -MAX_ROLL, MAX_ROLL)
	var weight: float = 1.0 - exp(-LEAN_SMOOTHING * delta)
	set_lean(lerpf(_lean.x, target_pitch, weight), lerpf(_lean.z, target_roll, weight))


## Inclinación directa en radianes (PoliceCar simula su propia suspensión). `height`
## sube o baja el arte (m) sin mover la colisión.
func set_lean(pitch: float, roll: float, height: float = 0.0) -> void:
	_lean = Vector3(pitch, 0.0, roll)
	var lean: Transform3D = Transform3D(Basis.from_euler(_lean), Vector3.UP * height)
	_art_root.transform = lean * _art_rest
	for index: int in _mounts.size():
		_mounts[index].transform = lean * _mount_rests[index]


func get_lean() -> Vector3:
	return _lean


# --- Ruedas ----------------------------------------------------------------------

## Copia suspensión, giro y dirección de las ruedas físicas (orden WHEEL_NAMES).
func sync_physical_wheels(physical_wheels: Array[VehicleWheel3D]) -> void:
	for index: int in _wheels.size():
		if _wheels[index] == null:
			continue
		var pose: Transform3D = physical_wheels[index].transform
		# VehicleWheel3D entrega el eje Z invertido (base en espejo): se corrige para que
		# los rines del modelo no salgan del revés.
		if pose.basis.determinant() < 0.0:
			pose.basis.z = -pose.basis.z
		_place_wheel(index, Transform3D(pose.basis * _wheel_rests[index].basis, pose.origin))


## Vehículos sin ruedas físicas: hace rodar las ruedas `distance` metros.
func roll_wheels(distance: float, wheel_radius: float, steer_angle: float) -> void:
	_wheel_spin = wrapf(_wheel_spin - distance / wheel_radius, -PI, PI)
	var spin: Basis = Basis(Vector3.RIGHT, _wheel_spin)
	var steered: Basis = Basis(Vector3.UP, steer_angle) * spin
	for index: int in _wheels.size():
		if _wheels[index] == null:
			continue
		var rest: Transform3D = _wheel_rests[index]
		_place_wheel(index, Transform3D((steered if index < 2 else spin) * rest.basis, rest.origin))


## Coloca la rueda en `pose` (espacio del vehículo) descontando la inclinación.
func _place_wheel(index: int, pose: Transform3D) -> void:
	_wheels[index].transform = _wheel_parent_inverses[index] * _art_root.transform.affine_inverse() * pose


func reset() -> void:
	set_brake_lights(false)
	set_lean(0.0, 0.0)
