extends SceneTree
## Quita de zone_01 los árboles cuya copa se mete en un muro, un portal o una fachada
## (MultiMesh de Arbolado/ArtRoot y del mobiliario de la plaza). Mide con la colisión real:
## una esfera en la copa (sacada de la caja de la malla) contra la capa WORLD, sin contar
## los contactos junto al tronco ni los de la parte baja (suelo, bancas, jardineras).
## Borra la misma instancia en la versión lejana (<Tipo>Lejos_<n>).
##   godot --headless --path . -s res://tools/despejar_arboles.gd [-- --prueba --zona=zone_02_cuestas]
## Ejecutar después de build_santa_monica.gd, place_plaza.gd y de las calles.

## Zona que se revisa: `-- --zona=zone_02_cuestas`; por defecto, el Centro.
var ZONE: String = "res://world/santa_monica/zone_01_centro.tscn"
## Floats por instancia en el buffer del MultiMesh que se está revisando.
var _stride: int = 12
const KINDS: PackedStringArray = ["Laurel_", "ArbolA_", "ArbolB_", "Arbol_", "Palmera_"]

var _dry: bool = false


func _init() -> void:
	for arg: String in OS.get_cmdline_user_args():
		if arg.begins_with("--zona="):
			ZONE = "res://world/santa_monica/%s.tscn" % arg.trim_prefix("--zona=")
	_dry = OS.get_cmdline_user_args().has("--prueba")
	_run.call_deferred()


func _run() -> void:
	var zone: Node3D = (load(ZONE) as PackedScene).instantiate() as Node3D
	root.add_child(zone)
	await physics_frame
	await physics_frame
	var space: PhysicsDirectSpaceState3D = zone.get_world_3d().direct_space_state
	var removed: int = 0
	var total: int = 0
	for node: Node in zone.find_children("*", "MultiMeshInstance3D", true, false):
		var mmi: MultiMeshInstance3D = node
		var kind: String = ""
		for k: String in KINDS:
			if String(mmi.name).begins_with(k):
				kind = k
		if kind.is_empty() or mmi.multimesh == null:
			continue
		var far: MultiMeshInstance3D = mmi.get_parent().get_node_or_null(kind.trim_suffix("_") + "Lejos_" + String(mmi.name).trim_prefix(kind)) as MultiMeshInstance3D
		var mm: MultiMesh = mmi.multimesh
		var box: AABB = mm.mesh.get_aabb()
		_stride = mm.buffer.size() / maxi(mm.instance_count, 1)
		var keep: Array[int] = []
		for i: int in mm.instance_count:
			total += 1
			var xf: Transform3D = mmi.global_transform * _instance(mm.buffer, i)
			if _blocked(space, xf, box):
				removed += 1
				print("fuera: %s #%d en %v" % [mmi.get_path(), i, xf.origin])
			else:
				keep.append(i)
		if keep.size() == mm.instance_count or _dry:
			continue
		mmi.multimesh = _subset(mm, keep)
		if far != null and far.multimesh != null and far.multimesh.instance_count == mm.instance_count:
			far.multimesh = _subset(far.multimesh, keep)
	root.remove_child(zone)
	print("árboles: %d, quitados: %d%s" % [total, removed, " (prueba)" if _dry else ""])
	if not _dry and removed > 0:
		var packed: PackedScene = PackedScene.new()
		packed.pack(zone)
		ResourceSaver.save(packed, ZONE)
	zone.free()
	quit()


func _blocked(space: PhysicsDirectSpaceState3D, xf: Transform3D, box: AABB) -> bool:
	var scale: float = xf.basis.get_scale().x
	var radius: float = minf(box.size.x, box.size.z) * 0.46 * scale
	var center: Vector3 = xf.origin + Vector3.UP * (box.position.y + box.size.y * 0.62) * scale
	var sphere: SphereShape3D = SphereShape3D.new()
	sphere.radius = radius
	var query: PhysicsShapeQueryParameters3D = PhysicsShapeQueryParameters3D.new()
	query.shape = sphere
	query.transform = Transform3D(Basis.IDENTITY, center)
	query.collision_mask = 1  # PhysicsLayers.WORLD (un script -s no ve las clases con Autoloads)
	var points: Array[Vector3] = space.collide_shape(query, 32)
	# Pared dentro del radio de la copa, aunque su colisión no llegue tan alto (fachadas con
	# colisión baja, portales): rayos horizontales a 2.4 m; dos o más con pared = fuera.
	var walls: int = 0
	for a: int in 12:
		var dir: Vector3 = Vector3(cos(a * TAU / 12.0), 0.0, sin(a * TAU / 12.0))
		var from: Vector3 = xf.origin + Vector3.UP * 2.4 * scale + dir * 0.45
		var ray: PhysicsRayQueryParameters3D = PhysicsRayQueryParameters3D.create(from, from + dir * (radius * 0.85 - 0.45), 1)
		var hit: Dictionary = space.intersect_ray(ray)
		if not hit.is_empty() and absf((hit["normal"] as Vector3).y) < 0.3:
			walls += 1
	if walls >= 2:
		return true
	for k: int in range(1, points.size(), 2):
		var p: Vector3 = points[k]
		var flat: Vector2 = Vector2(p.x - xf.origin.x, p.z - xf.origin.z)
		if flat.length() < 0.5 or p.y < xf.origin.y + 2.2 * scale:
			continue
		return true
	return false


## Se lee y escribe el buffer: en --headless el servidor gráfico ficticio no guarda las
## transformaciones y get_instance_transform() devuelve siempre la identidad.
func _instance(buffer: PackedFloat32Array, i: int) -> Transform3D:
	var b: int = i * _stride
	return Transform3D(Vector3(buffer[b], buffer[b + 4], buffer[b + 8]), Vector3(buffer[b + 1], buffer[b + 5], buffer[b + 9]),
		Vector3(buffer[b + 2], buffer[b + 6], buffer[b + 10]), Vector3(buffer[b + 3], buffer[b + 7], buffer[b + 11]))


func _subset(mm: MultiMesh, keep: Array[int]) -> MultiMesh:
	var stride: int = mm.buffer.size() / maxi(mm.instance_count, 1)
	var out: MultiMesh = MultiMesh.new()
	out.transform_format = MultiMesh.TRANSFORM_3D
	out.use_colors = mm.use_colors
	out.use_custom_data = mm.use_custom_data
	out.mesh = mm.mesh
	out.instance_count = keep.size()
	var data: PackedFloat32Array = PackedFloat32Array()
	for j: int in keep:
		data.append_array(mm.buffer.slice(j * stride, (j + 1) * stride))
	out.buffer = data
	return out
