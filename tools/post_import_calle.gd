@tool
extends EditorScenePostImport
## Script de importación de los .glb de las calles (lo pone tools/importar_calle.py en todos).
## - Interior (cascarón vacío de cada local): material calles_muros_interior.tres, el atlas de
##   muros con una emisión tenue que hace de luz ambiente de la habitación. Sin ella el local se
##   ve negro por puertas y ventanas, como un hueco sin fondo. No es una luz: no ilumina nada más
##   (va fuera de SDFGI).
## - Fachada con hojas (enredaderas, setos, patios): pasa por tools/follaje.gd.
## - Fachada con faroles de pared: vidrio transparente y foco (tools/faroles.gd).
## - Guarnicion (franja amarilla): guarnicion_amarilla.tres, pintura desconchada que deja ver la losa.
## - Árboles (Arbolado) y fuentes: además pasan por tools/post_import_follaje.gd.

const INTERIOR_MATERIAL: String = "res://assets/materials/streets/calles_muros_interior.tres"
const CURB_MATERIAL: String = "res://assets/materials/streets/guarnicion_amarilla.tres"
const Follaje = preload("res://tools/follaje.gd")
const Faroles = preload("res://tools/faroles.gd")
## Celda "vidrio" del atlas calles_muros (2048 px).
const GLASS_CELL: Rect2 = Rect2(1276.0, 764.0, 264.0, 264.0)
const Foliage = preload("res://tools/post_import_follaje.gd")


func _post_import(scene: Node) -> Object:
	var interior: MeshInstance3D = scene.get_node_or_null("Interior") as MeshInstance3D
	if interior != null:
		interior.material_override = load(INTERIOR_MATERIAL)
		# Fuera de SDFGI: si no, la emisión rebota dentro del cuarto cerrado y se multiplica.
		interior.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
	var curb: MeshInstance3D = scene.get_node_or_null("Guarnicion") as MeshInstance3D
	if curb != null:
		curb.material_override = load(CURB_MATERIAL)
		curb.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	# Enredaderas, setos y árboles de patio modelados dentro de la fachada.
	var facade: MeshInstance3D = scene.get_node_or_null("Fachada") as MeshInstance3D
	if facade != null and facade.mesh is ArrayMesh:
		var leafy: ArrayMesh = Follaje.upgrade(facade.mesh as ArrayMesh, true, 9.0, hash(scene.name))
		if leafy != null:
			leafy.resource_name = facade.mesh.resource_name
			facade.mesh = leafy
		var lit: ArrayMesh = Faroles.upgrade(facade.mesh as ArrayMesh, _is_lamp_glass, 0.04)
		if lit != null:
			lit.resource_name = facade.mesh.resource_name
			facade.mesh = lit
	if scene.get_node_or_null("Arbolado") != null or scene.get_node_or_null("Fuente") != null:
		var foliage: EditorScenePostImport = Foliage.new()
		foliage.call(&"_post_import", scene)
	return scene


## Los vidrios de farol van inclinados y sin teñir; los de ventana, a plomo, y la mercancía, teñida.
func _is_lamp_glass(uv: Vector2, color: Color, normal: Vector3) -> bool:
	return minf(color.r, color.g) > 0.9 and GLASS_CELL.has_point(uv * 2048.0) and absf(normal.y) > 0.1 and absf(normal.y) < 0.95
