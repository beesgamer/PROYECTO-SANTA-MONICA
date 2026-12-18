class_name GunModels
extends RefCounted
## Mallas de las armas en mano, construidas una vez y compartidas (sin assets externos).
## El origen es la empuñadura (donde cierra la mano derecha); el cañón apunta a -Z.
## Cada malla lleva en su metadato "muzzle" la boca del cañón y en "support" el punto de la
## mano de apoyo (guardamanos del subfusil, o la propia empuñadura en la pistola).
## Las usan WeaponSystem (jugador) y PoliceOfficer; HumanoidBody lee "support" para la mano
## izquierda.

enum Model { PISTOL, SMG }

const METAL: Material = preload("res://assets/materials/gun_metal.tres")
const GRIP: Material = preload("res://assets/materials/dark_trim.tres")
const MUZZLE_META: StringName = &"muzzle"
const SUPPORT_META: StringName = &"support"

static var _cache: Dictionary = {}


static func get_mesh(model: Model) -> ArrayMesh:
	if _cache.has(model):
		return _cache[model]
	var metal: SurfaceTool = SurfaceTool.new()
	metal.begin(Mesh.PRIMITIVE_TRIANGLES)
	var grip: SurfaceTool = SurfaceTool.new()
	grip.begin(Mesh.PRIMITIVE_TRIANGLES)
	var muzzle: Vector3
	var support: Vector3
	match model:
		Model.PISTOL:
			_box(metal, Vector3(0.0, 0.055, -0.06), Vector3(0.032, 0.035, 0.19), 0.0)     # corredera
			_box(metal, Vector3(0.0, 0.03, -0.075), Vector3(0.028, 0.02, 0.15), 0.0)      # armazón
			_box(grip, Vector3(0.0, -0.02, 0.012), Vector3(0.03, 0.1, 0.045), -0.25)      # empuñadura
			_box(metal, Vector3(0.0, 0.012, -0.03), Vector3(0.006, 0.025, 0.04), 0.0)     # guardamonte
			muzzle = Vector3(0.0, 0.055, -0.16)
			support = Vector3(-0.02, -0.025, 0.0)
		Model.SMG:
			_box(metal, Vector3(0.0, 0.055, -0.12), Vector3(0.045, 0.065, 0.3), 0.0)      # cajón
			_box(metal, Vector3(0.0, 0.06, -0.33), Vector3(0.022, 0.022, 0.12), 0.0)      # cañón
			_box(grip, Vector3(0.0, -0.02, 0.01), Vector3(0.03, 0.1, 0.045), -0.25)       # empuñadura
			_box(metal, Vector3(0.0, -0.045, -0.12), Vector3(0.026, 0.15, 0.04), 0.12)    # cargador
			_box(grip, Vector3(0.0, 0.0, -0.2), Vector3(0.035, 0.05, 0.08), 0.0)          # guardamanos
			_box(metal, Vector3(0.0, 0.05, 0.1), Vector3(0.02, 0.03, 0.16), 0.0)          # culata plegable
			_box(metal, Vector3(0.0, 0.03, 0.18), Vector3(0.03, 0.07, 0.02), 0.0)         # cantonera
			muzzle = Vector3(0.0, 0.06, -0.39)
			support = Vector3(0.0, -0.02, -0.2)
	var mesh: ArrayMesh = ArrayMesh.new()
	for part: Array in [[metal, METAL], [grip, GRIP]]:
		var st: SurfaceTool = part[0]
		st.generate_normals()
		st.commit(mesh)
		mesh.surface_set_material(mesh.get_surface_count() - 1, part[1] as Material)
	mesh.set_meta(MUZZLE_META, muzzle)
	mesh.set_meta(SUPPORT_META, support)
	_cache[model] = mesh
	return mesh


## Caja con aristas vivas, inclinada `pitch` rad sobre X. Cara visible: normal -cross(b-a, c-a).
static func _box(st: SurfaceTool, center: Vector3, size: Vector3, pitch: float) -> void:
	var basis: Basis = Basis(Vector3.RIGHT, pitch)
	var h: Vector3 = size * 0.5
	st.set_smooth_group(0xFFFFFFFF)
	for axis: int in 3:
		for sign_: float in [-1.0, 1.0]:
			var n: Vector3 = Vector3.ZERO
			n[axis] = sign_
			var u: Vector3 = Vector3.ZERO
			u[(axis + 1) % 3] = h[(axis + 1) % 3]
			var v: Vector3 = Vector3.ZERO
			v[(axis + 2) % 3] = h[(axis + 2) % 3]
			var c: Vector3 = n * h[axis]
			var quad: Array[Vector3] = [c - u - v, c + u - v, c + u + v, c - u + v]
			if (quad[1] - quad[0]).cross(quad[2] - quad[0]).dot(n) > 0.0:
				quad.reverse()
			for i: int in [0, 1, 2, 0, 2, 3]:
				st.add_vertex(center + basis * quad[i])
