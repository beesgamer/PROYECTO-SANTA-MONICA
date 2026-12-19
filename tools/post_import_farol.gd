@tool
extends EditorScenePostImport
## Script de importación de portal_modulo_esquina[_espejo].glb: vidrio transparente y foco en su farol.

const Faroles = preload("res://tools/faroles.gd")
## Tinte con que tools/build_portales_kit.py pinta el vidrio (farol()).
const GLASS_TINT: Color = Color(1.0, 0.86, 0.58)


func _post_import(scene: Node) -> Object:
	for node: Node in scene.find_children("*", "MeshInstance3D", true, false):
		var mesh_instance: MeshInstance3D = node
		var mesh: ArrayMesh = mesh_instance.mesh as ArrayMesh
		if mesh == null:
			continue
		var better: ArrayMesh = Faroles.upgrade(mesh, _is_glass, 0.0 if mesh_instance.name.ends_with("Lejos") else 0.035)
		if better != null:
			better.resource_name = mesh.resource_name
			mesh_instance.mesh = better
	return scene


func _is_glass(uv: Vector2, color: Color, _normal: Vector3) -> bool:
	return uv.x > 0.17 and uv.x < 0.28 and color.r > 0.2 and absf(color.g / color.r - GLASS_TINT.g) < 0.03 and absf(color.b / color.r - GLASS_TINT.b) < 0.03
