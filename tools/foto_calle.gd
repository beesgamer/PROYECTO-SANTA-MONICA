extends SceneTree
## Fotos del nivel: HORA=12.5 godot --path . -s res://tools/foto_calle.gd -- salida.jpg ojo_x,y,z mira_x,y,z [otra.jpg ...]
func _init() -> void:
	_run.call_deferred()
func _v(t: String) -> Vector3:
	var p: PackedFloat64Array = t.split_floats(",")
	return Vector3(p[0], p[1], p[2])
func _run() -> void:
	root.size = Vector2i(1600, 900)
	var level: Node = (load("res://levels/santa_monica_alpha.tscn") as PackedScene).instantiate()
	for n: String in ["Population", "PopulationManager", "HUD", "Hud", "Police", "MissionManager"]:
		if level.has_node(n): level.get_node(n).free()
	level.process_mode = Node.PROCESS_MODE_DISABLED
	root.add_child(level)
	for c: Node in level.find_children("*", "CanvasLayer", true, false): (c as CanvasLayer).visible = false
	if OS.has_environment("HORA"): level.get_node("DayNightCycle").call("set_time", OS.get_environment("HORA").to_float())
	if OS.has_environment("SIN_ARBOLES"):  # deja ver las fachadas
		for p: String in ["Arbol*", "Tronco*", "Laurel*"]:
			for t: Node in level.find_children(p, "GeometryInstance3D", true, false): (t as Node3D).visible = false
	if OS.has_environment("MOSTRAR"):  # rutas de nodos ocultos en el editor, separadas por ;
		for ruta: String in OS.get_environment("MOSTRAR").split(";"):
			if level.has_node(ruta): (level.get_node(ruta) as Node3D).visible = true
	if OS.has_environment("OCULTAR"):  # rutas de nodos separadas por ;
		for ruta: String in OS.get_environment("OCULTAR").split(";"):
			if level.has_node(ruta): (level.get_node(ruta) as Node3D).visible = false
	# CALIDAD=0..4 (GraphicsSettings.Quality): fija la calidad del render y al salir deja la guardada.
	var previous_quality: int = -1
	if OS.has_environment("CALIDAD"):
		for k: int in 5: await process_frame
		var graphics: Node = get_first_node_in_group(&"graphics_settings")
		if graphics != null:
			previous_quality = int(graphics.get("quality"))
			graphics.call("apply", OS.get_environment("CALIDAD").to_int())
	var cam: Camera3D = Camera3D.new()
	cam.process_mode = Node.PROCESS_MODE_ALWAYS
	root.add_child(cam)
	var a: PackedStringArray = OS.get_cmdline_user_args()
	var i: int = 0
	while i + 2 < a.size():
		cam.fov = 62.0
		cam.look_at_from_position(_v(a[i + 1]), _v(a[i + 2]))
		cam.make_current()
		for k: int in (90 if i == 0 else 45): await process_frame
		root.get_texture().get_image().save_jpg(a[i], 0.9)
		i += 3
	if previous_quality >= 0:
		get_first_node_in_group(&"graphics_settings").call("apply", previous_quality)
	quit()
