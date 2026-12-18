extends SceneTree
## Panorámica (equirrectangular) de la calle real que reflejan los vidrios: RGB = fachadas, árboles y
## suelo a media mañana en luz lineal, A = 1 donde hay algo y 0 donde se ve el cielo.
##   godot --path . -s res://tools/hornear_reflejo.gd      (necesita ventana: no usar --headless)
## Repetir si cambia mucho el aspecto del boulevard. Después, --import.

const OUT: String = "res://assets/textures/world/reflejo_calle.png"
const AT: Vector3 = Vector3(-168.0, 0.0, -165.0)
const FACE: int = 1024
const SIZE: Vector2i = Vector2i(1024, 512)
const KEY: Color = Color(1.0, 0.0, 1.0)


func _init() -> void:
	_run.call_deferred()


func _run() -> void:
	root.size = Vector2i(FACE, FACE)
	var level: Node = (load("res://levels/santa_monica_alpha.tscn") as PackedScene).instantiate()
	root.add_child(level)
	for k: int in 5:
		await physics_frame
	# El piso se busca antes de parar el nivel: parado, sus cuerpos salen de la física.
	var space: PhysicsDirectSpaceState3D = (level as Node3D).get_world_3d().direct_space_state
	var hit: Dictionary = space.intersect_ray(PhysicsRayQueryParameters3D.create(AT + Vector3.UP * 14.0, AT, 1))
	var eye: Vector3 = Vector3(hit.get("position", AT + Vector3.UP * 9.0)) + Vector3.UP * 1.7
	for layer: Node in level.find_children("*", "CanvasLayer", true, false):
		(layer as CanvasLayer).visible = false
	for actor: String in ["Player", "SedanBase", "PopulationManager", "Police"]:
		if level.has_node(actor):
			(level.get_node(actor) as Node3D).visible = false
	level.get_node("DayNightCycle").call(&"set_time", 10.5)
	level.process_mode = Node.PROCESS_MODE_DISABLED
	var holder: WorldEnvironment = level.get_node("WorldEnvironment") as WorldEnvironment
	holder.camera_attributes = null
	var environment: Environment = holder.environment
	environment.background_mode = Environment.BG_COLOR
	environment.background_color = KEY
	# Luz ambiental de color fijo: si sale del fondo, el magenta tiñe las sombras.
	environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	environment.ambient_light_color = Color(0.62, 0.72, 0.88)
	environment.ambient_light_energy = 0.6
	environment.reflected_light_source = Environment.REFLECTION_SOURCE_DISABLED
	environment.tonemap_mode = Environment.TONE_MAPPER_LINEAR
	environment.tonemap_exposure = 1.0
	environment.glow_enabled = false
	environment.fog_enabled = false
	environment.adjustment_enabled = false
	environment.ssr_enabled = false
	var camera: Camera3D = Camera3D.new()
	root.add_child(camera)
	camera.fov = 90.0
	camera.make_current()
	var bases: Array[Basis] = [Basis.looking_at(Vector3.FORWARD), Basis.looking_at(Vector3.RIGHT), Basis.looking_at(Vector3.BACK),
		Basis.looking_at(Vector3.LEFT), Basis.looking_at(Vector3.UP, Vector3.BACK), Basis.looking_at(Vector3.DOWN, Vector3.FORWARD)]
	var faces: Array[Image] = []
	for basis: Basis in bases:
		camera.global_transform = Transform3D(basis, eye)
		for k: int in 12:
			await process_frame
			RenderingServer.force_draw(false)  # también con la ventana tapada
		faces.append(root.get_texture().get_image())
	var result: Image = Image.create_empty(SIZE.x, SIZE.y, false, Image.FORMAT_RGBA8)
	for y: int in SIZE.y:
		for x: int in SIZE.x:
			var azimuth: float = (float(x) + 0.5) / SIZE.x * TAU - PI
			var polar: float = (float(y) + 0.5) / SIZE.y * PI
			var dir: Vector3 = Vector3(sin(azimuth) * sin(polar), cos(polar), -cos(azimuth) * sin(polar))
			for i: int in 6:
				var local: Vector3 = dir * bases[i]
				if local.z < 0.0 and absf(local.x) <= -local.z * 1.0001 and absf(local.y) <= -local.z * 1.0001:
					var u: int = clampi(int((local.x / -local.z * 0.5 + 0.5) * FACE), 0, FACE - 1)
					var v: int = clampi(int((0.5 - local.y / -local.z * 0.5) * FACE), 0, FACE - 1)
					var c: Color = faces[i].get_pixel(u, v)
					var is_sky: bool = c.r > 0.85 and c.b > 0.85 and c.g < 0.3
					result.set_pixel(x, y, Color(0.5, 0.5, 0.5, 0.0) if is_sky else Color(c.r, c.g, c.b, 1.0))
					break
	result.save_png(ProjectSettings.globalize_path(OUT))
	print("panorámica guardada")
	quit()
