# Créditos de arte de terceros

Todo es CC0 (no obliga a acreditar; se deja constancia del origen), salvo los movimientos capturados de CMU, que son de uso libre con sus propias condiciones (abajo).

| Recurso | Origen | Dónde se usa |
|---|---|---|
| Human Base Meshes 1.4.1, cuerpos realistas (Dan Ulrich, Blender Studio) | blender.org, demo files | `tools/personas/cuerpos_base.blend` → `assets/models/people/` |
| `asphalt_02`, `asphalt_04`, `leafy_grass` | Poly Haven | `assets/textures/ground/` |
| `metal_trash_can` | Poly Haven | `tools/detalle_calles/bote.py` → `assets/models/props/bote_basura.glb` |
| `denim_fabric`, `cotton_jersey` | Poly Haven | `assets/textures/people/` |
| `kloofendal_48d_partly_cloudy_puresky` (HDRI) | Poly Haven | `assets/textures/sky/nubes.png` |
| `LeafSet022`, `LeafSet024` | ambientCG | `tools/arboles/` → `assets/textures/vegetation/ramitas_*.png` |
| `tree_bark_03`, `japanese_camphor_bark` | Poly Haven | `assets/textures/vegetation/corteza_gris_*`, `corteza_cafe_*` |
| Muebles de los cuartos de los vidrios: `ArmChair_01`, `cardboard_box_01`, `CashRegister_01`, `ceramic_vase_01`, `ceramic_vase_03`, `classic_laptop`, `ClassicNightstand_01`, `dining_chair_02`, `dining_table`, `drawer_cabinet`, `electric_stove`, `fancy_picture_frame_01`, `GothicBed_01`, `GreenChair_01`, `hanging_picture_frame_01`, `metal_office_desk`, `modern_arm_chair_01`, `modern_coffee_table_01`, `modern_wooden_cabinet`, `ornate_mirror_01`, `painted_wooden_cabinet`, `plastic_crate_02`, `plastic_monobloc_chair_01`, `potted_plant_04`, `side_table_01`, `Sofa_01`, `sofa_02`, `television_02`, `throw_pillows_01`, `vintage_microwave`, `wall_clock`, `wicker_basket_02`, `wooden_crate_02` | Poly Haven | Solo como imagen: `assets/textures/world/interiores.png` (los modelos no están en el proyecto) |
| Capturas de movimiento 16_05, 35_01, 35_17, 77_02, 77_18, 79_73, 79_96, 113_21, 113_25, 141_31, 141_33, 143_01 | CMU Graphics Lab Motion Capture Database (mocap.cs.cmu.edu), conversión a BVH de B. Hahne | `tools/animaciones/cmu/` → `assets/animations/persona_anims.res` |

**CMU:** se pueden usar y modificar en productos comerciales; no se pueden revender los datos de captura por sí solos. Piden esta cita: "The data used in this project was obtained from mocap.cs.cmu.edu. The database was created with funding from NSF EIA-0196217."

Calles y edificios: OpenStreetMap y Overture Maps (ODbL), que sí hay que citar en el juego.

**Arte propio (sin terceros):** sedán, compacto, taxi, camioneta y pickup (`tools/build_sedan.py`, `tools/build_vehiculos.py`), sin marcas reales; detalles del asfalto (`tools/detalle_calles/atlas.py`) y bolardos.
