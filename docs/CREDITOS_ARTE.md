# Créditos de arte de terceros

Todo es CC0 (no obliga a acreditar; se deja constancia del origen), salvo los movimientos capturados de CMU, que son de uso libre con sus propias condiciones (abajo).

| Recurso | Origen | Dónde se usa |
|---|---|---|
| Human Base Meshes 1.4.1, cuerpos realistas (Dan Ulrich, Blender Studio) | blender.org, demo files | `tools/personas/cuerpos_base.blend` → `assets/models/people/` |
| `asphalt_02`, `asphalt_04`, `leafy_grass` | Poly Haven | `assets/textures/ground/` |
| `concrete_layers_02` | Poly Haven | `assets/textures/world/concreto_*` (puente Padre Hidalgo) |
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

## Partículas (Unity Labs Paris, CC0)

Secuencias simuladas en Houdini, publicadas con licencia CC0 en <https://unity.com/blog/engine-platform/free-vfx-image-sequences-flipbooks>: `Explosion02HD` (bola de fuego), `Explosion01-light-nofire` (bocanadas de humo y polvo), `WispySmoke01` (humo) y `Flame02` (llamas). El fogonazo, el agujero de bala y la quemadura son propios (`tools/generar_particulas.py`).

## Sonidos (Freesound, todos CC0)

Recortados y nivelados con `tools/preparar_sonidos.py` (los motores, con `tools/preparar_motores.py`) a partir de las versiones de escucha en alta calidad. Página de cada uno: `freesound.org/s/<número>`.

| Sonido | Autor | Número |
|---|---|---|
| busy_mexican_street01.wav | jerry.berumen | 511679 |
| busy_mexican_street02.wav | jerry.berumen | 511678 |
| Church bell.wav | Audeption | 425172 |
| Car Crash (with Glass) | magnuswaker | 592388 |
| Collision | qubodup | 332058 |
| Car Honking | MicktheMicGuy | 434878 |
| JM_TRANSPORT_EXT_Horn 01a - Car_Short_Mini Countryman.wav | Julien_Matthey | 436589 |
| Purchase Ka-Ching | Qvantor | 878619 |
| Explosion_01.wav | tommccann | 235968 |
| Ambiance_Fountain_Small_Loop_Stereo.wav | Nox_Sound | 676173 |
| Layered Powerful Punch | Paul368 | 237982 |
| Punch | danlucaz | 517744 |
| Injury scream | joseppujol | 221543 |
| Voice_AdultMale_PainGrunts_09.wav | MrFossy | 547209 |
| Male Grunting In Pain | elynch0901 | 464486 |
| gasp.wav | Reitanna | 242618 |
| gasp HOH!.wav | Reitanna | 242606 |
| AE0090 Volvo 740 GLE handbrake turn 01.flac | audible-edge | 76804 |
| car_engine_mini_cooper_1976.wav | Dokuta_Gerovv | 686742 |
| G13-19-Car Steady 30 MPH.wav | craigsmith | 438001 |
| Moteur coccinelle - old car motor driving | Chmuche | 832224 |
| Ford Mustang Engine (1985).wav | lmbubec | 119449 |
| Crickets At Night - Clean sound | Defelozedd94 | 522298 |
| Footsteps on concrete | florianreichelt | 459964 |
| 9mm pistol shot | michorvath | 427592 |
| car door close.wav | ninebilly | 173009 |
| PistolReloadSound.wav | MaximBomba | 432139 |
| 9mm Handgun Being Dry Fired | ser%C3%B8ut%C5%8Dnin--depriv%C9%99d | 674568 |
| police siren.wav | vlammenos | 52906 |
| AR15 pistol shot | michorvath | 427598 |
| Splash | swordofkings128 | 398032 |
| Basic Melee Swing / Miss / Whoosh | SypherZent | 420668 |
