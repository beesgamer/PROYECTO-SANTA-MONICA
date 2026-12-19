extends SceneTree
## Aplica tools/follaje.gd a las mallas de árboles de la plaza (.res que usan los MultiMesh):
## las cercanas con racimos de hojas; las lejanas (_lejos) con menos racimos.
##   godot --headless --path . -s res://tools/mejorar_follaje.gd
## Los árboles (laurel, arbol_a y arbol_b) ya no pasan por aquí: los hace tools/build_arboles.gd; los arbustos (rosal), tools/build_arbustos.gd.
## Se puede repetir: parte siempre de la copia original guardada en meshes/originales/.

const Follaje = preload("res://tools/follaje.gd")
const MESHES: String = "res://world/santa_monica/meshes/"
const TREES: Dictionary = {"plaza_palmera": 0.0, "plaza_jardinera": 10.0}


func _init() -> void:
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(MESHES + "originales"))
	for tree: String in TREES:
		for suffix: String in ["", "_lejos"]:
			var file: String = tree + suffix + ".res"
			if not ResourceLoader.exists(MESHES + file):
				continue
			var original: String = MESHES + "originales/" + file
			if not ResourceLoader.exists(original):
				DirAccess.copy_absolute(ProjectSettings.globalize_path(MESHES + file), ProjectSettings.globalize_path(original))
			var mesh: ArrayMesh = ResourceLoader.load(original, "", ResourceLoader.CACHE_MODE_IGNORE) as ArrayMesh
			# La versión lejana lleva menos racimos: rompen la silueta de caja sin coste apreciable.
			var density: float = float(TREES[tree]) * (1.0 if suffix.is_empty() else 0.3)
			var better: ArrayMesh = Follaje.upgrade(mesh, density > 0.0, density, hash(tree))
			if better == null:
				print("sin follaje: ", file)
				continue
			better.resource_name = mesh.resource_name
			ResourceSaver.save(better, MESHES + file, ResourceSaver.FLAG_COMPRESS)
			print("follaje: %s (%d superficies)" % [file, better.get_surface_count()])
	quit()
