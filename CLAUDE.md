# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Proyecto

**Santa Mónica**: sandbox 3D en tercera persona estilo GTA, ambientado en una versión ficticia de La Piedad, Michoacán. El mapa abarca ~21 hectáreas: el Centro, calles inclinadas que bajan hacia el Río Lerma, el Puente Cabadas y 3 interiores abiertos (sin pantallas de carga). Plataformas destino: **PC y consola** (pivote oficial de dic. 2026; antes era un juego móvil). Se desarrolla en macOS.

## Motor

- Godot 4.7 con renderizador **Forward+**. Se pueden usar SDFGI, SSAO, SSR, SSIL y niebla volumétrica.
- **En macOS, Vulkan** (`rendering_device/driver.macos="vulkan"`): con el controlador Metal de Godot 4.7.2, SDFGI no calcula el rebote del sol y las sombras quedan negras. No quitarlo sin comprobarlo.
- Física 3D: **Jolt Physics**.
- Viewport base 1280×720, stretch `canvas_items` / aspect `expand`: la UI se adapta con anchors y containers, nunca con posiciones fijas.
- Entrada principal: **teclado + ratón y mando**. Los controles táctiles son opcionales y arrancan ocultos.
- `project.godot` se edita desde el editor de Godot, no a mano.

## Reglas de código

- **GDScript con tipado estático estricto en el 100%** de variables, parámetros, señales y valores de retorno (`var x: int`, `func f(a: float) -> void`, `signal hit(damage: int)`). Usar `:=` solo cuando el tipo se infiere sin ambigüedad.
- **Arquitectura desacoplada mediante el Autoload `EventBus`** (`res://core/event_bus.gd`): los sistemas se comunican emitiendo y conectando señales del EventBus, no por referencias directas entre sí.
- **Prohibido usar rutas frágiles** como `get_node("../../...")`. Usar `@export` para referencias, `%NombreUnico` (unique names) dentro de la propia escena, o el EventBus.

## Estándar de PC y consola

- **60 FPS estables** a 1080p. Ya no rigen los límites de iPhone 13, 1.8 GB de RAM ni el renderizador Mobile; las menciones a ellos en secciones antiguas son históricas.
- **Texturas PBR de 2K** por defecto (4K en superficies grandes o vistas de cerca): albedo, normal y ORM, con mipmaps y compresión VRAM. El filtro anisotrópico es 16x, pero solo actúa en materiales con `texture_filter = 5`: ponerlo en todo material nuevo con textura.
- **Iluminación:** cielo + SSAO + glow discreto, AgX (SDFGI solo en ULTRA). Los valores están en el `Environment` de `santa_monica_alpha.tscn` y, los que cambian con la hora, en `DayNightCycle` (`sun_energy`, `day_gi_energy`, `night_gi_energy`). Con SDFGI, cerca de la cámara sustituye a la luz ambiental.
- **No añadir `OmniLight3D` ni `SpotLight3D` en calles ni fachadas:** las coloca el usuario a mano.
- Lo que se mueve o aparece llama a `ArtUtils.set_dynamic_gi(self)` al final de `_ready()`; la geometría fija se queda en modo estático.
- Sombras: atlas de 4096, 4 cascadas, 140 m.
- **Object Pooling:** no instanciar ni destruir nodos dentro de bucles.
- `visibility_range` (LOD por distancia) en geometría y props del mundo.

## Entrada (PC y mando)

- Autoload `InputManager` (`core/input_manager.gd`): traduce el InputMap a señales de EventBus, captura el ratón al jugar y lo suelta con la rueda, en pausa o sin foco. La tabla de teclas y botones está en su cabecera y en `ui/pause_menu.gd`. No leer teclas físicas en otros scripts: añadir una acción al InputMap.
- Los gatillos son ejes: no usar `event.is_action_pressed()` con ellos (salta varias veces); consultarlos por frame.
- `PauseMenu` y `InteractionPrompt` los crea `hud.gd`. La ayuda de apuntado solo actúa con mando o táctil.
- Para usar los táctiles: `visible = true` en `TouchControls`. **F3** muestra u oculta el `DebugMonitor`.

## Flujo de trabajo

- **Nunca editar archivos `.tscn` (ni `.tres`) cuando se pide solo código.** Entregar los scripts `.gd` y describir qué nodos armar en el editor de Godot (tipo de nodo, jerarquía, nombre, script asignado y valores de `@export`).
- **Regla estricta de nodos hijos (scripts de UI o entidades):** cuando escribas scripts de UI o entidades, o bien construye los nodos hijos de UI dinámicamente dentro de `_ready()`, o bien indica al final de tu respuesta el árbol exacto de nodos con sus nombres y tipos que el usuario debe crear en el editor de Godot. Nunca asumas nodos con `@onready` (ni `%Nombre` / `$Ruta`) sin documentarlos al final de la respuesta.

## Estructura de carpetas

- `core/`: sistemas globales y Autoloads (EventBus, pools, managers).
- `entities/`: jugador, NPCs, vehículos y otros objetos del juego.
- `world/`: geografía y escenario del mapa (calles, río, puente).
- `levels/`: escenas de nivel e interiores.
- `ui/`: interfaz y controles táctiles.
- `assets/`: modelos, texturas, audio y fuentes importados.
- Las carpetas vacías llevan un `.gitkeep` para que Git las rastree.

## Convenciones del repositorio

- Archivos en UTF-8 con finales de línea LF (`.editorconfig`, `.gitattributes`).
- `.godot/` (caché del editor) y `/android/` (plantilla de exportación) están ignorados en Git; no editarlos ni versionarlos.
- Versionar los `.import` y `.uid` junto a sus assets; Godot 4 los usa para mantener estables las referencias.

## Ejecutar

`godot` no está en el PATH; el binario es `/Applications/Godot.app/Contents/MacOS/Godot` (4.7.x). La escena principal (`run/main_scene`) es `res://levels/santa_monica_alpha.tscn`, buscada por su UID: si se regenera ese `.tscn`, conservar el `uid` de su cabecera.

```sh
GODOT=/Applications/Godot.app/Contents/MacOS/Godot
$GODOT --headless --path . --import                                       # reimporta y detecta errores de parseo en .tscn
$GODOT --headless --path . res://levels/sprint1_arena.tscn --quit-after 120  # ejecuta y compila los scripts
```

- Para verificar tipado estricto sin tocar `project.godot`, crear temporalmente un `override.cfg` con `[debug] gdscript/warnings/untyped_declaration=2` (y `unsafe_*=2`), ejecutar, y borrarlo.
- En modo `--headless` la ventana raíz **no entrega eventos a la GUI** (`_gui_input`). Para probar controles táctiles con `push_input`, montar la escena dentro de un `SubViewport` de 1280×720 y enviar los eventos a ese viewport.
- Godot 4.7 trae clases nativas nuevas (p. ej. `VirtualJoystick`): una clase interna o `class_name` con ese nombre da error de parseo. Comprobar con `ClassDB.class_exists()`.

## Exportar a iOS (archivado: ya no es plataforma destino)

- Preset `iOS` en `export_presets.cfg`: exporta solo el proyecto de Xcode (`export_project_only`) a `../EXPORT/SantaMonica/`; se compila e instala desde Xcode. Cuenta de Apple gratuita: firma "Apple Development" también en Release (no hay certificado de App Store) y el perfil caduca a los 7 días.
- Con cuenta de pago, para App Store: `export_method_release=0` y `code_sign_identity_release` vacío.
- El simulador no sirve en Apple Silicon: la plantilla de Godot 4.7.2 solo trae la librería x86_64. Probar en un iPhone.
- Compilar desde terminal: `DEVELOPER_DIR=/Applications/Xcode.app/Contents/Developer xcodebuild -project … -scheme SantaMonica -destination 'generic/platform=iOS' build`.
- Android no está configurado (faltan el SDK, JDK 17 y las plantillas).

## Arquitectura de entrada y vehículos

- `InputManager` (o `ui/touch_controls.gd`, opcional) → señales de `EventBus` → `entities/player/player.gd` (a pie) o `entities/vehicles/sedan_base.gd` (conduciendo). Los controles táctiles son `Control` propios (clases internas) que siguen cada dedo por `index`; no se usa `Button` porque solo recibe el ratón emulado del primer dedo. Solo emulan toques con el clic izquierdo mientras están visibles.
- Los controles tienen dos modos (a pie / conduciendo) que cambian con `player_entered_vehicle` / `player_exited_vehicle`. Al cambiar de modo se sueltan todos los dedos para que el valor 0 llegue al consumidor anterior.
- Flujo de vehículo: `DoorZone` del coche emite `player_near_vehicle` para cuerpos del grupo `"player"` → `action_interact_pressed` → el jugador se oculta, apaga colisión/física y emite `player_entered_vehicle(coche)` → el coche con `vehicle == self` se activa y hace `make_current()` en su cámara. Al bajar, el jugador reaparece en `get_exit_position()` y recupera su cámara.
- Convención de orientación: el frente de jugador y coches es **-Z**; el lado del conductor es **-X**. En `VehicleBody3D`, `engine_force` positivo empuja hacia +Z y `steering` positivo gira a la izquierda: por eso `SedanBase` usa fuerza negativa para avanzar e invierte la dirección.
- `SedanBase` tiene asistencia de estabilidad (torque de yaw hacia el giro esperado por el volante) desactivada con el freno de mano; sin ella el coche hace trompos al soltar el freno de mano.

## Estado global y combate (Sprint 3)

- Autoloads, en este orden: `EventBus`, `GameManager` (`res://core/game_manager.gd`), `InputManager` y `SaveManager` (`res://core/save_manager.gd`). GameManager es la única fuente de verdad de salud y dinero (`take_damage`, `heal`, `add_money`) y anuncia cada cambio en EventBus. El HUD lee de GameManager los valores iniciales.
- `entities/weapons/weapon_system.gd` (`WeaponSystem`, hijo de `Player`) recibe sus referencias por `@export` asignados en `player.tscn` (`shooter`, `camera`, `muzzle`, `gun_mesh`). El disparo es hitscan con un único `RayCast3D` desde el centro de la cámara (la retícula del HUD está en el centro de la pantalla). Trazadoras, impactos y fogonazo salen de un pool fijo creado en `_ready()`. Las armas se definen en la clase interna `WeaponData`.
- **Atropellos:** `SedanBase._on_body_entered()` ignora los `PhysicalBone3D` (un cuerpo son 14 huesos y cada uno contaba como un choque); el daño al coche lo pone `VehicleHealth.apply_run_over()`, leve y nunca destructivo.
- **Interfaz de daño:** balas, golpes y atropellos llaman a `take_damage_from(amount: float, from_position: Vector3)` si el cuerpo lo tiene (los peatones huyen del origen) o, si no, a `take_damage(amount: float)`. Los `RigidBody3D` reciben además un impulso. Para destruir y reaparecer objetos se reutiliza el nodo (ocultar, congelar y desactivar la colisión); no se usa `queue_free()`.
- Los estados iniciales que dependen del orden de `_ready()` (p. ej. `weapon_changed` hacia el HUD) se emiten con `call_deferred`.

## Mundo vivo (Sprint 4)

- **Capas de colisión** (`core/physics_layers.gd`, clase `PhysicsLayers`): 1 `WORLD` (geometría, jugador y props), 2 `VEHICLES` (SedanBase y TrafficCar), 3 `PEDESTRIANS`. Peatones y coches no chocan entre sí: los atropellos los detecta el `PedestrianSensor` de SedanBase y el tráfico frena con su rayo frontal. Las balas y los golpes usan `PhysicsLayers.HITTABLE`. Al crear cuerpos nuevos, asignar estas capas.
- **Rueda de armas:** `ui/weapon_wheel.gd` (`WeaponWheel`, la crea `hud.gd`). El renglón del arma del HUD (`WeaponSlot`, `MOUSE_FILTER_STOP`) le reenvía su `gui_input` (toques y clic izquierdo; si llegan las dos versiones emuladas del mismo gesto se usa la primera). El botón selector de armas de los controles táctiles también la abre (`action_weapon_wheel_pressed`). Modo toque simple (toggle): un toque en el renglón o en el selector la abre (`time_scale` 0.25) y otro toque en un sector equipa el arma; el centro, fuera del anillo o el renglón cancelan. Mientras está abierta es `MOUSE_FILTER_STOP` y cubre la pantalla. Solo cuenta la primera pulsación de cada frame (descarta el duplicado ratón↔toque emulado) y el cierre es diferido. Pone `Engine.time_scale` en 0.25 mientras está abierta y emite `weapon_wheel_toggled` y `action_weapon_selected`. `weapon_changed` incluye el `weapon_slot` (`WeaponSystem.WeaponId`): no comparar nombres de arma.
- **Población:** `core/population_manager.gd` es un nodo del nivel, no un Autoload. Crea todos sus pools una sola vez (diferido) y después solo recicla: peatones (`entities/npcs/`), coches de tráfico (`entities/vehicles/traffic_car.tscn`, AnimatableBody3D sobre un `PathFollow3D`), un SedanBase oculto por cada coche de tráfico (el coche robado) y los pickups de dinero que sueltan los peatones. Las distancias de reciclado se miden desde la cámara activa, y lo que está a la vista no se recicla.
- El color de los peatones es un `instance uniform` del shader compartido `pedestrian_body.gdshader` (`set_instance_shader_parameter`): no duplicar materiales por instancia.

## Policía y misiones (Sprint 5)

- **Estado policial en GameManager (revisado en el Sprint 10):** los delitos (`crime_committed`, `weapon_fired`, `pedestrian_hit`) pasan por `_register_offense()`: solo cuentan con testigos (grupo `"witnesses"`, método `can_witness()`) a menos de 30 m. Sin estrellas, el reporte tarda 3 s y se cancela si el jugador se aleja de los testigos; con estrellas suma al momento. 100 de calor = 1 estrella (`WantedTier`, tope actual `MAX_TIER` = 2; `MILITARY_3` reservado). `add_heat()` se salta los testigos. `wanted_level_changed(stars, star_progress, is_evading)` también se emite con cada avance de `star_progress`. La búsqueda se mantiene con `EventBus.police_sighting`; sin avistamientos corre la evasión (12 s).
- **Arresto:** solo un oficial a pie, a menos de 1.3 m, de frente y sin obstáculos (`officer_arrest_contact`) durante 1.2 s, con el jugador a pie o con su coche por debajo de 1 m/s; o salud 0. Cobra la fianza, cura y emite `player_busted`; el jugador reaparece en su `safe_point`. Los oficiales no disparan a quien está quieto y no ha disparado en 2.5 s.
- **Patrullas:** `entities/vehicles/police_car.gd` (CharacterBody3D cinemático, sin VehicleBody3D). Están instanciadas en la escena bajo `Police` (pool fijo); `PopulationManager.police_root` las gestiona: `_sync_pursuit()` manda una por estrella (con 2, `set_aggressive()`) y las lejanas o fuera de cámara se reposicionan a 45 m del jugador; al perderla vuelven a patrullar el circuito de tráfico. Su posición de la escena es su plaza (`park_at_home()`).
- **Misiones:** `core/mission_manager.gd` (nodo del nivel) con tres `entities/world/mission_marker.tscn` hijos (inicio, recogida, entrega). Los marcadores comprueban los cuerpos superpuestos (jugador a pie o `SedanBase` conducido) y avisan con su señal local `player_reached`; el manager emite las señales `mission_*` del EventBus. El color del aro es un `instance uniform` de `mission_marker.gdshader` (lo comparten tienda, guardado y taller); `prop` elige el objeto del centro.

## Oficiales a pie (Sprint 6)

- `entities/npcs/police_officer.gd` (`PoliceOfficer`): pool fijo creado por `PopulationManager` (`officers_per_car` × patrullas, contenedor `PoliceOfficers`) y asignado a cada `PoliceCar` con `assign_officers()`. En `IN_VEHICLE` está oculto, sin colisión y sin `_physics_process`. Capa `PEDESTRIANS`: lo alcanzan balas, golpes y atropellos (`take_damage_from`).
- La patrulla en PURSUIT a menos de `deploy_distance` (13 m) pasa a `BLOCKING` (frenazo cruzándose) y `DEPLOYED` (oficiales a ±1.8 m en X local, `EventBus.police_officers_deployed`). Si el jugador huye en coche a más de 24 m de los oficiales, los vivos suben y reanuda la persecución; si caen todos, queda abandonada (Sprint 9). Al salir de BLOCKING/DEPLOYED, `_set_state()` recoge siempre a los oficiales.
- Los oficiales disparan con consultas de rayo y dispersión (sin nodos; un único trazador por oficial) y llaman a `GameManager.take_damage()` (mitad de daño si el jugador va en coche). También emiten `police_sighting`, así que la evasión no corre mientras te ven. Si el jugador está casi quieto, a pie o en coche, van hasta él para arrestarlo.
- Al morir emiten `police_officer_down` (PopulationManager suelta munición o dinero) y `crime_committed` grave.
- **Reciclaje del pool (Sprint 7):** un oficial está asignado a una patrulla o libre. `PopulationManager._request_crew()` se ejecuta al empezar una oleada, al reposicionar una patrulla o al perder la estrella. Completa la tripulación hasta `officers_per_car` con oficiales libres, después con abatidos reciclables (más de 6 s en el suelo, a más de 25 m del jugador y fuera de cámara) y por último con oficiales de patrullas que no persiguen, siempre pasando por `restore()`. La revisión periódica devuelve al pool a los abatidos reciclables. Al perder la estrella solo se curan los vivos; los cuerpos no desaparecen a la vista.
- En los scripts de prueba `extends SceneTree` no nombrar clases (`PoliceOfficer`, `PoliceCar`…) que usen `EventBus`: se compilan antes de cargar los Autoloads y fallan. Usar `has_method()` y valores numéricos de los enums.

## Materiales y arranque en iOS (Sprint 7)

- Los materiales que se repiten entre escenas están en `res://assets/materials/*.tres` (ruedas, llantas, cristales, faros, pilotos, embellecedores oscuros, metal de armas, luces y trazadores sin sombreado): referenciarlos en vez de crear otro `StandardMaterial3D` igual. Los que se crean por código y solo cambian de color salen de `core/material_library.gd` (`MaterialLibrary.get_paint()`, etc.), y `PickupItem` comparte su malla por tipo.
- Mantener pocas variantes de shader: los materiales `unshaded` no llevan `emission_enabled`.

## Robo con conductor y game feel (Sprint 8)

- **Conductores:** `TrafficCar.has_driver`. `hijack()` deja el sedán conducible parado en el sitio y, si había conductor, emite `traffic_driver_ejected` (PopulationManager recicla un peatón con `eject_at()`, sin crear nodos) y `crime_committed` leve (25 de calor: robar un coche ya no da estrella por sí solo). Un disparo del jugador a menos de `panic_radius` hace que el conductor acelere o frene y huya (`BAILING` → `ABANDONED`, coche vacío que se puede tomar sin delito). `respawn_at()` devuelve el conductor.
- **Sacudida de cámara:** `Player.shake()` y `SedanBase.shake()` (`core/camera_shake.gd`) mueven solo `h_offset`/`v_offset`, para no alterar la puntería ni el SpringArm. El daño llega por `EventBus.player_damaged`; los choques, por contacto real (Sprint 10).
- **Impactos en NPCs:** empujón y destello de 0.08 s en `take_damage_from()`. Al morir o ser atropellados caen con ragdoll (ver **Ragdoll**); el empujón sale de la velocidad del coche o del daño de la bala. El destello es `HitFlash` (`core/hit_flash.gd`, `material_overlay` compartido).
- **Carrocería:** `VehicleArt` (Sprint 10). El polvo (`DustParticles`) lo crea SedanBase en `_ready()`.
- **Día/noche:** `core/day_night_cycle.gd` (nodo del nivel). Una sola luz hace de sol y de luna; el cielo se actualiza una vez por minuto de juego porque cada cambio recalcula la radiancia. Emite `time_of_day_changed`.

## Patrullas abandonadas, faros y apuntado (Sprint 9)

- **Patrulla sin tripulación:** si caen todos sus oficiales, `PoliceCar` pasa a `ABANDONED` (parada, sin sirena ni faro) y su `DoorZone` deja robarla: `hijack()` la pasa a `STOLEN` y aparece un `SedanBase` de `entities/vehicles/police_sedan.tscn` (pool `PoliceSedans`). `PopulationManager._try_return_to_service()` la devuelve lejos del jugador y solo con tripulación: nunca persigue vacía.
- **Faros:** `entities/vehicles/vehicle_headlight.gd` (`VehicleHeadlight`, nodo `HeadlightSpot` de cada escena). El vehículo llama a `set_powered()`; `DayNightCycle` los enciende de 18:30 a 06:30 y limita a `max_headlights` (12) los que iluminan a la vez. El haz se define en el script, no en la escena: el coche conducido (`set_main()`) lleva sombras y la textura `haz_faros.png` (Godot solo proyecta texturas en luces con sombras); los demás, un cono sin sombras. `lit_changed` prende las luces traseras de posición (`VehicleArt.set_tail_lights()`).
- **Conducción:** frenado asistido con impulsos (`brake_assist`) y reversa solo tras `reverse_delay`. La suspensión de `sedan_base.tscn` (rigidez 60, amortiguación 4/5, 20000 N) está ajustada para subir las rampas sin hacer tope: con menos amortiguación el coche rebota y pierde tracción.
- **Rampas de la arena:** suben hacia -Z, con la base a y = -0.08, a 12°, 16° y 18°. La de 18° es un salto, sin bloque arriba.
- **Apuntado:** `action_aim_changed` (botón APUNTAR, que alterna, o clic derecho mantenido). La ayuda de apuntado está en `player.gd` y fija nodos del grupo `"hostiles"` que implementen `is_targetable()`. Mover la cámara a mano siempre suelta el objetivo.

## Arte sustituible, choques y sirena (Sprint 10)

- **Model-Ready:** todo lo visible cuelga de `ArtRoot` (guía: `docs/ART_PIPELINE.md`). Los scripts no guardan rutas a mallas: `VehicleArt` y `ArtUtils` buscan las piezas por nombre (`WheelFL`, `Taillight*`, `Headlight*`, `BodyMesh*`) y todas son opcionales. Nunca referenciar nodos de dentro de `ArtRoot` con `$Ruta`. `police_sedan.tscn` hereda de `sedan_base.tscn` y usa `PoliceArtRoot`.
- **Choques:** `SedanBase._on_body_entered()` (`contact_monitor` solo mientras se conduce) mide la velocidad de impacto contra la superficie golpeada; desde 6 m/s hay sacudida, chispas y `EventBus.vehicle_crashed`. El sonido lo pone `SoundDirector`.
- **No asignar `linear_velocity` de un `VehicleBody3D` en cada paso:** anula la suspensión y el coche se hunde. Usar `apply_central_impulse()`.
- **Tráfico golpeado:** `TrafficCar.receive_impact()` → `IMPACTED` (sin `sync_to_physics`, derrapa con `move_and_collide()`, luces parpadeando, ruta en pausa 1.5 s) y vuelve al carril con `_path_offset`. Desde 11 m/s el conductor huye.
- **`TaillightOmni`** (`VehicleTaillight`): como mucho 12 encendidas a la vez, las más cercanas a la cámara.
- **Sirena:** `PoliceSedan` (la patrulla que conduce el jugador; `PoliceCar` queda oculta al robarla). Botón SIRENA o tecla **H** (E sigue siendo bajar) → `action_siren_pressed` → `vehicle_siren_changed` y `siren_pulse`, con el que el tráfico de delante se orilla.
- **Subtítulos:** `EventBus.subtitle_requested(text, duration)`.

## Minimapa, destrucción, interiores y guardado (Sprint 11)

- **Minimapa:** `ui/minimap.gd` (lo crea `hud.gd`), solo `_draw()`: no usar SubViewport ni otra cámara. Lee los vehículos del grupo `VehicleHealth.GROUP` y el objetivo de `EventBus.mission_target_changed`.
- **`VehicleHealth`** (nodo de `sedan_base`, `traffic_car` y `police_car`): `OK` → `CRITICAL` (2.5 s) → `WRECKED`. Balas: `take_damage_from()` = del jugador, `take_damage()` = de la policía (a la mitad, `bullet_damage_scale`). Los puños no dañan vehículos. `VehicleHealth.of(cuerpo)` devuelve la salud o null. Al reciclar un vehículo hay que pasar por `restore()` (ya lo hacen `spawn_at`, `park_hidden`, `respawn_at` y `place_at`).
- Quien reciba al jugador o lo ofrezca debe comprobar `is_disabled()`. Una patrulla destruida queda `ABANDONED` pero no robable; sus oficiales siguen a pie y no vuelve al servicio hasta que no se vean. Si la destruyó el jugador, suma una estrella sin testigos.
- Las explosiones se dibujan en `core/explosion_pool.gd` (nodo del nivel, pool de 3). Las paredes (`StaticBody3D`) protegen del daño. `GameManager.ignores_offenses` evita culpar al jugador de las que causa la policía.
- **Interiores:** instanciar `world/interior_zone.tscn` y ajustar `zone_size`, `interior_name` y `hide_when_inside`. La luz exterior solo la escribe `DayNightCycle` (`interior_light_scale`): no tocar `sun.light_energy` desde otro sitio. Solo detecta al jugador a pie. Ejemplo: `world/test_shop.tscn`.
- **Compras:** `world/shop_point.tscn`. Muestra el botón con `EventBus.interaction_prompt_changed(source, label)`, reutilizable para cualquier interacción que no sea un vehículo.
- **Guardado:** `user://santa_monica_save.cfg`. Nadie debe nombrar a `SaveManager`: escucha `player_ready`, `mission_completed`, `purchase_completed` y `money_collected`. También guarda al cerrar o pasar a segundo plano. Para probarlo sin pisar la partida real, usar un `override.cfg` con `config/use_custom_user_dir` y otro `config/custom_user_dir_name`.

## Mapa de Santa Mónica (planta real de La Piedad)

- **Fidelidad:** el mapa recrea la topología real (calles irregulares, manzanas, río, puentes y relieve). No regularizarlo ni simplificarlo a una retícula.
- **Ejes:** X = este, **-Z = norte**, 1 unidad = 1 m, Y = 0 es el agua del Lerma. Origen en 20.3410 N, 102.0204 O. El Centro queda al sur (+Z) y el río al norte (-Z); las capturas de Google Earth del proyecto tienen el sur arriba.
- **Nivel maestro:** `levels/santa_monica_alpha.tscn` instancia `world/santa_monica/zone_01_centro`, `zone_02_cuestas` y `zone_03_ribera_puente` en el origen (coordenadas globales). Medidas y reglas de arte: `docs/BLENDER_MAP_PIPELINE.md`.
- **Generación en dos pasos** (`tools/la_piedad/LEEME.md`): `preparar_mapa.py` (OSM + huellas de edificios + relieve → `datos/mapa.json/.bin`) y `tools/build_santa_monica.gd -- --force` (escenas). Sobrescribe todo: no ejecutarlo si ya hay arte `.glb` o cambios a mano en esas escenas; preguntar antes.
- **Relieve:** sigue el terreno real, no una fórmula. Para apoyar algo en la calle, lanzar un rayo o usar `altura_punto()` en el preprocesador. Banquetas a +0.14 m con bisel de 0.45 m.
- **Estructura Model-Ready:** `Suelo/ArtRoot` (mallas en trozos de 120 m) y `Suelo/Colision*`; cada manzana, monumento, puente e interior es `<Nombre>/ArtRoot` + `<Nombre>/Collision`. `LimitesDelMapa` (en el nivel) cierra el área jugable.
- **Escaleras:** los escalones son solo visuales; la colisión es una rampa lisa (`tipo="rampa"` → `Collision/Rampas`). El jugador no sube escalones.
- **Escala:** personas de 1.72 m. Cámara a pie sobre el hombro: FOV 52 (+5 al correr), brazo de 3.1 m, pivote a 1.62 m, desplazada 0.32 m (`shoulder_offset`); apuntando, 1.9 m. En coche, FOV 56 y 5.6 m. Con FOV más abierto o brazo más largo la ciudad se ve pequeña.
- **Portales de la plaza:** kit de `assets/models/architecture/` (`tools/build_portales_kit.py` en Blender → `tools/place_portales.gd` en Godot). Después de `build_santa_monica.gd` hay que ejecutar `place_portales.gd`. Detalles en `docs/BLENDER_MAP_PIPELINE.md`.
- **Plaza y Santuario:** `tools/build_plaza_santuario_kit.py` (Blender, lee `datos/plaza.json`) → `tools/place_plaza.gd`, siempre después de `place_portales.gd`. Sin luces exteriores: las pone el usuario a mano sobre los `Marker3D` de `ArtRoot/PuntosDeLuz`. No ejecutar `place_plaza.gd` si hay cambios a mano en esos bloques: preguntar antes.
- **Calles vestidas (una a una):** `tools/la_piedad/calles.py` (planta, negocios y recorte; lo usa `preparar_mapa.py`) → `tools/build_calle_<nombre>.py` (Blender, importa `tools/calles_kit.py`) → `assets/models/streets/<nombre>/` → `tools/place_calle.gd -- <nombre>`, siempre después de `place_plaza.gd`. Hecha: `plaza_1` (Melchor Ocampo, del portal sur a la fuente). Las texturas `calles_*` (atlas de muros, adoquín, losa y explanada, 2048, anisotrópicas) son comunes: no crear otras por calle. Sin luces. Cada negocio es un `.glb` con `Fachada`, `Puertas`, `Interior` (cascarón vacío) y sus colisiones. No ejecutar `place_calle.gd` si hay cambios a mano dentro de `Calle_<nombre>`: preguntar antes.
- **Suelo de la plaza:** `explanada` (`calles.hacer_explanada()` → `tools/build_calle_explanada.py` → `place_calle.gd -- explanada`, después de `plaza_1`). Va en trozos de 42 m porque Mobile admite 8 luces por malla: no unirlos.
- **Teatro del Pueblo y costado del Santuario:** `teatro` (`calles.hacer_teatro()` → `tools/build_calle_teatro.py` → `place_calle.gd -- teatro`, el último). Sustituye el contenido de `Block_Centro_Teatro` y `Block_Centro_Escuela`; asta, monumento y árboles van en `Suelo/ArtRoot/Calle_teatro`. La terraza de la escuela y su escalinata son parte del atrio: salen de `TERRAZA` en `preparar_mapa.py` y van en `santuario_la_piedad.glb`. Textura común nueva: `calles_mamposteria`. Los colores por vértice de Blender multiplican en espacio lineal y se recortan en 1.
- **Calles de fachadas (por lotes):** estado, receta y punto donde retomar en `docs/ZONE01_PROGRESS.md`. Se definen en `CALLES_FACHADAS` (`calles.py`), se modelan con `tools/fachadas_kit.py` y `tools/fachadas_tipos.py` (fachadas por ficha) y se comprueban con `tools/validar_calle.gd`. No tocan la malla ni la colisión del suelo. Hechas: `hidalgo`, `mariano_silva`, `pedro_chavolla`, `presidencia`, `aquiles_serdan`, `morelos`, `25_de_julio`, `benito_juarez`, `melchor_ocampo_sur`, `riva_palacio`, `hidalgo_2`, `nicolas_bravo`, `guillermo_prieto`, `20_de_noviembre`, `16_de_septiembre`, `justo_mendoza`, `boulevard` y `madero`, en ese orden y después de `teatro`. **Zonas 2 y 3** (`docs/ZONE02_03_PROGRESS.md`, piezas en `tools/fachadas_cuestas.py` y `tools/fachadas_ribera.py`), a continuación: `nicolas_bravo_ote`, `riva_palacio_ote`, `pedro_chavolla_ote`, `eje_cavadas`, `riva_palacio_3`, `cuauhtemoc`, `zaragoza`, `melgar_escobedo`, `boulevard_ote`, `boulevard_sur`, `boulevard_norte`, `boulevard_cabadas`, `boulevard_mercado`, `margen_rio` y `hidalgo_norte`; después, `tools/resolver_zfighting.gd -- --zona=<zona>` y `tools/arbolado_zonas.gd -- zone_02_cuestas zone_03_ribera_puente`. Los nombres de edificio no llevan cifras. Tras poner postes o puestos, `tools/validar_vehiculos.gd`. El asfalto y las banquetas de la zona 1 llevan `calles_suelo_*` como `material_override` (proyección en el mundo, sin UV); si se regeneran las zonas 2 o 3, repetirlo con `tools/suelo_zona.gd -- zone_02_cuestas` (o `zone_03_ribera_puente`).
- **Caras dobles en Blender:** usar `Malla.doble()`; dos caras con los mismos vértices se pierden al soldar la malla (así desaparecían las hojas de las palmas).
- **`WaypointGraph`** (`core/waypoint_graph.gd`): `RoadGraph` (grupo `road_graph`: patrullas sin visión del jugador y calles del minimapa) y `SidewalkGraph` (peatones). Son opcionales en `PopulationManager`: la arena funciona sin ellos.
- **`TrafficCircuit`:** vuelta de 1.9 km con los sentidos de OSM, sin cruzarse: boulevard → Padre Hidalgo (ida y vuelta, un carril por sentido) → retorno en Cuatro Milpas → boulevard → Pedro Chavolla → Hidalgo → Zaragoza. **El Puente Cabadas es peatonal** (bolardos; fuera de `RoadGraph`; el minimapa lo dibuja con `footpaths`).
- **Casa segura y taller:** van dentro de edificios reales de calle (`CasaTejaVerde` en `riva_palacio_ote`, `LlanteraBlanca` en `boulevard_norte`): el edificio pone muros, piso y entrada (`Pu(..., libre=True)`); `tools/build_interiores_juego.py` (Blender) hace los muebles en `assets/models/interiors/` y `tools/place_interiores.gd` escribe las dos escenas de `world/santa_monica/interiors/` y las coloca. Ejecutarlo después de `place_calle.gd` de esas calles. `tools/sembrar_pasto.gd` no siembra dentro ni al pie de los edificios.
- **Puentes:** `tools/build_puentes.gd` (headless, repetible; después de `build_santa_monica.gd` y `suelo_zona.gd`) modela los dos, los coloca y escribe en el nivel circuito, red y pasos peatonales desde `datos/mapa.json`. No guardar `santa_monica_alpha.tscn` con `PackedScene.pack()` desde un script `-s`: pierde los `uid`. Rutas: `tools/validar_vehiculos.gd` y `tools/validar_peatones.gd`.
- **Patrullas en ciudad:** persiguen por la red mientras no ven al jugador, solo despliegan con línea de visión y reanudan si nadie lo ve en 6 s. En ruta, las fachadas solo empujan el volante a menos de `ROUTE_WALL_RANGE`. Atascadas a la vista del jugador, despliegan antes (`JAM_*`). Al colocar un vehículo por código, dejar margen de altura (`POLICE_SPAWN_HEIGHT`): en una cuesta la caja nace hundida y atraviesa el suelo. `traffic_recycle_distance` acerca el tráfico lejano.
- **Puntos de uso:** `world/save_point.tscn` (cura y emite `save_requested`), `world/repair_point.tscn` (coche detenido encima, $100). `InteriorZone.include_vehicles` para locales a los que se entra en coche.
- Materiales del mapa: los de `assets/materials/world/` llevan color por vértice. Los predios genéricos (`Blockout` de `block_centro_*.res` y `centro_fondo.res`) usan `fachada_generica.tres` (shader con el atlas `calles_muros` proyectado en el mundo; lo aplica `tools/aplicar_fachada_generica.gd`). `fachada_neutra.tres` sigue siendo StandardMaterial3D: la usan árboles genéricos, pintura vial y barreras.
- `place_calle.gd -- manzana Block_X [...]` regenera solo el blockout de esas manzanas desde `mapa.bin`. `COSTADO_SANTUARIO` (`preparar_mapa.py`) deja sin predios el costado del Santuario.
- **Licencias:** calles y edificios son ODbL; los créditos del juego deben citar a OpenStreetMap y Overture Maps.

## Dirección de Arte y UI (Prohibiciones)

Estilo sobrio y cinematográfico (GTA V / VI). **Prohibido:**

- **Cajas `StyleBoxFlat` grises redondeadas en el HUD** (ni `PanelContainer` con fondo): el texto va suelto sobre la imagen, con sombra nítida (1, 2) y contorno de 2 px.
- **Cilindros verticales tipo láser u holograma en el mundo:** los puntos interactivos son un aro rasante (`mission_marker.gdshader`, alfa 0.35, 0.03 m) con un objeto real en el centro.
- **Objetos flotando o girando en el aire:** todo pickup se apoya en el suelo con `GroundProbe.settle()` y se queda quieto. Solo se resalta a menos de 4 m (`highlight`).
- Botones con texto tosco, colores neón y letreros 3D grandes o animados (los `Label3D` son pequeños, quietos y solo se leen de cerca).

**Cómo hacerlo:**

- `ui/hud_style.gd` (`HudStyle`): colores, fuente condensada del sistema, `create_label()` y `apply_safe_area()`. Todo elemento pegado a un borde cuelga de un nodo `SafeArea` (muesca del iPhone). Para verlo en la Mac: `HudStyle.simulated_safe_margins`.
- `ui/vector_icons.gd` (`VectorIcons`): iconos en coordenadas -1..1. Los nuevos se añaden ahí, no como texturas ni texto.
- `ui/shape_batch.gd` (`ShapeBatch`): toda forma 2D de la interfaz se acumula en un lote y sale en **un draw call por control**. No usar `draw_circle`, `draw_arc` ni `draw_polyline` suavizados: cada uno es un draw call (la interfaz llegó a 558; con lotes son 37).
- Botones táctiles: alfa 0.22 en reposo, 0.55 al tocar, borde de 1.5 px y radio táctil mínimo de 41 px aunque el dibujo sea menor.
- El dinero, las estrellas y el arma van arriba a la derecha; el `DebugMonitor`, arriba a la izquierda. La salud va sobre el minimapa.

## Calidad visual y rendimiento (dic. 2026)

- **`GraphicsSettings`** (`core/graphics_settings.gd`, lo crea `DayNightCycle` si el nivel no lo tiene): calidades AUTO/ULTRA/ALTA/MEDIA/BAJA, guardadas en `user://graficos.cfg`. **SDFGI solo en ULTRA:** cada desplazamiento de cascada sube la GPU ~8 ms de golpe al moverse, con cualquier celda, oclusión o número de cascadas, y dejaba los interiores negros; las demás rellenan con la luz del cielo (`DayNightCycle.no_gi_ambient`). **Sin FSR2** (~6.6 ms). ALTA/MEDIA/BAJA se definen en megapíxeles de render (`RENDER_MEGAPIXELS`), AUTO recorre `AUTO_STEPS` (escala, sombra suave, SSR) con histéresis hacia ~14.5 ms; nunca por debajo de 0.72. SSR en ULTRA, ALTA y el primer peldaño de AUTO; SSIL solo en ULTRA. Sombras siempre con atlas 4096 y 4 cascadas (con 2048 y 2 salen dientes de sierra). Medir siempre con la cámara en movimiento. Se cambia desde la pausa (`graphics_quality_requested` / `graphics_quality_changed`); el `DebugMonitor` muestra GPU, calidad, escala y hora. En una Mac Retina el juego es GPU-bound: no subir sombras suaves ni MSAA sin medirlo. Las pruebas que cambian la calidad deben restaurar la guardada (`apply()` escribe el `.cfg`).
- **Luz por hora:** `DayNightCycle`: día de 48 minutos reales (`game_minutes_per_second` 0.5), empieza a las 08:00, sol de 06:30 a 18:30 con altura máxima de 48° (más alto = luz plana). También escribe la bruma (`haze_*`; el color lo pone el cielo con `fog_aerial_perspective` 1), la saturación y el mínimo de la exposición automática. Esta vive en `CameraAttributes_calle` del `WorldEnvironment` (320 = neutro; valores mayores = imagen más oscura). Los límites los escribe `DayNightCycle`: de día 330–430, para que una calle con mucha sombra no se aclare hasta quemar los blancos; **el tono cálido y contrastado es el deseado a cualquier hora** (`SUN_COLOR`, `contrast_day` 1.06). El etalonaje es `Gradient_grade`. Atajos de prueba (solo compilaciones de depuración, en `InputManager`): `,` y `.` mueven el reloj media hora y la tecla a su derecha lo para.
- **Noche:** `cielo.gdshader` dibuja luna, estrellas y el resplandor de la ciudad (`noche` lo escribe `DayNightCycle`; `luz_ciudad` es su color y tiñe también la bruma). Las tiendas (`tiendas_abiertas`) cierran entre 20:30 y 23:00; las casas siguen `encendidos`. Las luces de calle y fachada siguen siendo del usuario.
- **Farolas:** vidrio transparente (`vidrio_farol.tres`) y foco (`foco_farol.tres`), separados del atlas por `tools/faroles.gd`. Brillan de noche (`DayNightCycle._update_lamps()`) pero no iluminan. Plaza: `tools/mejorar_farolas.gd`, siempre después de `place_plaza.gd`; esquinas de los portales y faroles de pared: scripts de importación. De lejos, los de pared los pinta `calles_muros.gdshader`.
- **Follaje:** `assets/materials/vegetation/follaje_comun.gdshaderinc` (viento, variación por árbol, luz envolvente `wrap`, transmisión a contraluz y relleno de cielo: las copas nunca quedan negras). `follaje.gdshader` = racimos y pasto (recorte alfa con refuerzo por mip y nitidez por `fwidth`, sin sombra propia: `cast_card_shadows`). `follaje_masa.gdshader` = masas opacas de las copas, sin `discard` (no rompe el early-Z). `tools/follaje.gd` separa las hojas del atlas y añade racimos (`copa_hojas.tres`, texturas de `tools/generar_vegetacion.py`); el agua de fuentes pasa a `agua_fuente.tres`. Se aplica con `tools/mejorar_follaje.gd` (mallas `plaza_*.res`, parte de `meshes/originales/`) y con los scripts de importación `tools/post_import_follaje.gd` (jardín, quiosco y fuentes de la plaza) y `tools/post_import_calle.gd` (todos los `.glb` de calles: lo pone `importar_calle.py`). Tras cambiar uno hay que borrar el `.md5` del `.glb` en `.godot/imported/` **y hacer `touch` al `.glb`** para forzar la reimportación.
- **Arbustos de la plaza:** `tools/build_arbustos.gd` (headless) genera `plaza_rosal[_lejos].res`: tallos desde el suelo, ramitas y flores (`flor.gdshader`: el color, o que no haya flor, depende de la posición de cada mata).
- **Árboles:** `tools/build_arboles.gd` (headless, < 1 s) genera por colonización del espacio las tres especies, `plaza_{laurel,arbol_a,arbol_b}[_lejos].res`: ramas reales con `corteza_gris|cafe.tres` y ramitas con `ramitas.tres` (atlas de `tools/generar_ramitas.py`). Solo cambia mallas: posiciones, MultiMesh y colisiones siguen igual. Los setos y árboles recortados de los `.glb` usan las mismas ramitas desde `tools/follaje.gd`. En `follaje.gdshader`, con `cast_card_shadows` solo dan sombra las tarjetas con `COLOR.a` ≥ 0.5.
- **Vidrios (Interior Mapping):** `assets/materials/world/vidrio_interior.gdshaderinc`, común a `calles_muros.gdshader` (vidrio = celda "vidrio" del atlas; cada hoja la cubre entera y de ahí sale su tamaño en metros; menos de 0.4 m no lleva cuarto) y `fachada_generica.gdshader` (retícula de 3.4 m por piso). Cuartos en `assets/textures/world/interiores.png` (RGB + profundidad en alfa; `tools/build_interiores.py` en Blender y luego `--unir`). Reflejo de la calle: `reflejo_calle.png` (`tools/hornear_reflejo.gd`, con ventana). `DayNightCycle._update_windows()` escribe `luz_dia` y `encendidos`. El cuarto se elige al azar por la posición, no por el rótulo.
- **Cielo y suelo escaneados (Poly Haven, CC0):** `cielo.gdshader` (nubes de `assets/textures/sky/nubes.png`; los colores los escribe `DayNightCycle`; sin TIME), `asfalto_escaneado.tres` y `pasto_suelo.tres` (`suelo_escaneado.gdshader`). Las matas de los `Tierra_*` las siembra `tools/sembrar_pasto.gd` (repetible; va después de `suelo_zona.gd`).
- **Agua:** el Lerma usa `agua.gdshader` (opaca para que la refleje el SSR). Las fuentes usan `agua_fuente.gdshader`: translúcida (refracción de la pantalla, tinte por profundidad, anillos alrededor del centro, Fresnel). Las pilas tienen fondo de azulejo visible y su colisión es ese fondo: el jugador se mete al agua. `post_import_follaje.gd` crea un `WaterVolume` (`entities/world/water_volume.gd`) en la pila más baja de cada `.glb` con agua: emite `EventBus.player_water_changed` (el jugador va a `water_speed_scale`) y salpica con un único `GPUParticles3D`. `agua_lerma.tres` está hecha a mano: `build_santa_monica.gd` ya no la sobrescribe.
- **Bandera:** `entities/world/flag_cloth.gd` (`FlagCloth`): tela simulada por CPU (Verlet 26×15 con restricciones estructurales, de corte y de flexión; columna del mástil fija; gravedad, presión del viento sobre cada cara y ráfagas que cambian de fuerza y dirección). Solo simula en pantalla y a menos de `sim_distance`; el shader solo pinta. Va en `Suelo/ArtRoot/Calle_teatro/Bandera`; la coloca `tools/colocar_bandera.gd` después de `place_calle.gd -- teatro`.
- **Personas:** `HumanoidBody` (nodo `Humanoid` dentro de `ArtRoot`) carga `assets/models/people/persona_male|female.glb`, hechas con `tools/build_personas.py` desde `tools/personas/cuerpos_base.blend` (Blender Studio, Dan Ulrich, CC0). Prendas separadas con un mismo esqueleto, renombrado al importar a `SkeletonProfileHumanoid` (`assets/animations/persona_bone_map.tres`, pose en T, mirando a +Z; `HumanoidBody` gira el modelo para que el frente siga siendo -Z). Nombres: `BodyShirt` y `HeadSkin` (les pone color `CivilianPedestrian`), `LegsPants`, `HairMesh`, `ShoesMesh`, `CapMesh`. Materiales en `assets/materials/people/`. **Arma:** `HumanoidRig` (arma baja o apuntando, según `aim_provider.is_facing_aim()`; sin proveedor, como los oficiales, siempre apuntando) lleva los brazos con IK analítica de dos huesos, separa las manos del torso, cuelga el `WeaponSocket` de la mano derecha y pone la izquierda en el punto `support` del modelo. Los pesos de arma y apuntado se suavizan. Las armas en mano son `GunModels` (`entities/weapons/gun_models.gd`, origen en la empuñadura, cañón hacia -Z, metadatos `muzzle` y `support`); no escalar `GunMesh`.
- **Animación (mocap):** `tools/animaciones/cmu/*.bvh` → `python3 tools/animaciones/retarget.py` (`clips.json`) → `tools/build_animaciones.gd` (headless) → `assets/animations/persona_anims.res` y `persona_arbol_{a,b}.tres`. No editar esos tres a mano. El `AnimationTree` (BlendSpace2D de pasos por velocidad local, capa de torso para apuntar, OneShot de impacto y aterrizaje, transición suelo/aire/levantarse) lo avanza `HumanoidBody` a mano: a mitad de ritmo desde 24 m y parado desde 45 m. Un `AnimationNodeTransition` sin estado pedido deja el cuerpo en T: pedir `"suelo"` al crearlo. Encima actúa `HumanoidRig` (`SkeletonModifier3D`): mezcla desde la pose anterior, encogimiento, mirada, armas y retroceso.
- **Ragdoll:** `HumanoidRagdoll` (`PhysicalBoneSimulator3D`, 14 cuerpos creados una vez y apagados mientras no se usan; chocan con `WORLD` y `VEHICLES`). Se usa solo a través de `HumanoidBody`: `react_to_hit()`, `start_ragdoll(empujón, altura)`, `is_lying()`, `get_up(pivote)` y `revive()`. **Todo lo que recicle un NPC debe llamar a `revive()`.** Al quedarse quieto, el cuerpo se congela y el nodo del NPC se mueve adonde cayó. Las bisagras de `PhysicalBone3D` cuentan el ángulo al revés que el hueso (límites de `-limit` a 0). Peatones y oficiales tienen el estado `KNOCKED` (atropello no mortal: caen, se levantan y huyen o siguen el combate).
- **Coches:** `tools/build_sedan.py` (Blender) → `assets/models/vehicles/sedan.glb` → `--import` → `tools/importar_sedan.gd` → `sedan_*.res` (`BodyMesh` = carrocería, `CabinMesh` = cristales traslúcidos, `PaintRoof` = techo y pilares, `TrimMesh` = defensas, parrilla, placas, espejos e interior en varias superficies, `LowerMesh` de las patrullas = puertas, `sedan_headlight/taillight` = lentes; `HeadlightL` va en espejo). `tools/build_vehicle_meshes.gd` solo genera neumático y rin (cara exterior hacia +X: las ruedas izquierdas lo giran 180°). Pintura: `pintura_auto.gdshader` (`MaterialLibrary.get_paint()`), que dibuja las juntas de puertas, cofre y cajuela por posición: si cambian las medidas en `build_sedan.py`, cambiarlas también ahí.
- **Variantes de coche:** `tools/build_vehiculos.py` (Blender; `vehiculos_kit.py` es común con `build_sedan.py`) → `compacto|suv|pickup.glb` → `--import` → `tools/importar_vehiculos.gd` → `*.res` y `compacto|taxi|suv|pickup.tres` (`VehicleModel`). `PopulationManager.TRAFFIC_MODELS` los reparte; el coche robado sale con el mismo modelo y color. **Manejo por modelo:** `VehicleModel` guarda factores sobre los valores del sedán (masa, aceleración, velocidad, frenos, volante, agarre) que `SedanBase._apply_handling()` aplica una vez; se definen en `HANDLING` de `importar_vehiculos.gd` (reescribe los `.tres`). Ruedas y suspensión no se tocan: la inercia y las fuerzas crecen con la masa.
- **Detalle de calles:** `tools/detalle_calles/atlas.py` → `--import` → `tools/detalle_calles.gd` → `world/santa_monica/detalle_calles.tscn` (no editarla a mano; regenerar si cambia el asfalto o la red). Mallas rasantes con un atlas (`detalle_calle.tres`), botes y bolardos con colisión fuera de `SidewalkGraph` y del circuito. Después, `tools/validar_vehiculos.gd`. `PinturaVial` usa `pintura_vial.tres` y las `Guarnicion` `guarnicion_amarilla.tres` (la pone `post_import_calle.gd`); si se regeneran las zonas, volver a ponerle `material_override` a `PinturaVial` y a las `Calzada` de los puentes (`asfalto_escaneado.tres`).
- **Nada que obligue al editor a redibujar sin parar:** no usar `TIME` en shaders del mundo (uniform `tiempo`, lo escribe `DayNightCycle`) ni guardar `auto_exposure_enabled` activo en el nivel (lo enciende `DayNightCycle._ready()`). Con cualquiera de los dos, el editor abierto gastaba ~75 % de la GPU y el juego iba a tirones.
- **Rótulos:** `tools/rotulos_kit.py` (`letras`, `cartel`, `placa`), importado por los dos kits. `letras()` solo apunta el texto; `rotular()`, al exportar, lo proyecta sobre la cara que tiene debajo, lo aparta de vanos y otros textos y corrige el contraste. Avisa con `ROTULO <edificio> '<texto>' sin sitio limpio` (arreglar posición o tamaño en la receta). `cartel()` siempre lleva marco (lámina, caja o lona) y `placa()` es la lámina esmaltada de calle. Datos para el shader: `COLOR.a` 1 muro / 0.75 anuncio / 0.5 impreso / 0.25 pintado; `UV2` del muro = ((altura + 2) / 18, distancia al remate / 18).
- **Desgaste de muros:** solo en `assets/materials/world/muro_comun.gdshaderinc` (suciedad al pie y bajo la cornisa, paleta), común a `calles_muros.gdshader` y `fachada_generica.gdshader`. El ruido se lee con `ruido_muro()` (nunca `dot(mundo, tangente)`: en esquinas curvas salen picos). No volver a modelar manchas ni descarapelados (`manchas` de las recetas ya no pinta nada). Las texturas `calles_*` solo se hornean con `HORNEAR=1`.
- **Cierre obligatorio tras exportar/colocar calles o regenerar manzanas**, en este orden: `resolver_zfighting.gd` → `acabar_genericos.gd` (UV2 y marcos de vanos del blockout) → `fusionar_lejanas.gd` (mallas `Lejanas_N` por grupo de edificios, HLOD con `world/lejana_fusionada.gd`) → `python3 tools/sanear_zonas.py` (quita mallas vacías, saca los MultiMesh a `world/santa_monica/multimesh/`, coloca las `Lejanas_N`). Una malla o colisión vacía da `array_len == 0` en el editor; un MultiMesh incrustado, `Instance count must be 0`.
- **Z-fighting del blockout:** `tools/resolver_zfighting.gd` borra o retranquea los triángulos de `Blockout`/`Detalles` coplanares con el arte de calles, portales y monumentos (o que asoman hasta 40 cm delante de una fachada) y guarda los `block_centro_*.res`. Ejecutarlo después de `place_calle.gd -- manzana` (`-- --prueba` solo lista). Los locales: `Interior` usa `calles_muros_interior.tres` (emisión tenue, fuera de SDFGI) para no verse como un hueco negro.
- **Árboles contra muros:** `tools/despejar_arboles.gd` quita de zone_01 los árboles cuya copa toca una pared (`-- --prueba` solo lista). En `--headless` `MultiMesh.get_instance_transform()` devuelve la identidad: leer `buffer`.
- **Costados de edificios:** `Edificio` (`fachadas_kit.py`) solo levanta los costados desde 3 m, porque suele taparlos el vecino. Si uno queda a la vista, poner `n.desde = n.bajo` en su receta (`casa()` ya lo hace); si no, se ve el interior vacío.
- **Cables de postes** (`fachadas_kit.luz()`): solo unen postes seguidos de la misma banqueta (≤ 45 m); los que cruzaban la calle tapaban letreros.
- `tools/foto_calle.gd`: `MOSTRAR="Zone02Cuestas;Zone03RiberaPuente"` enseña zonas ocultas en el editor; `OCULTAR` esconde nodos; `CALIDAD=0..4` aplica una calidad y restaura la anterior.

## Sonido

- **`SoundDirector`** (`core/sound_director.gd`, lo crea `hud.gd`): único sitio con reproductores. Nadie lo llama: escucha EventBus y el grupo `VehicleHealth.GROUP`. Pools fijos (16 golpes sueltos, 5 motores de tres capas, 2 sirenas). Para un sonido nuevo: archivo en `assets/audio/`, nombre en `LOOPS` o `SINGLES` (se cargan al empezar; no usar `load()` en el juego) y conexión a una señal.
- **Claxon:** `vehicle_honked(vehicle, position)`; la grabación y el tono salen del nombre del coche, así que cada uno pita siempre igual. No hay letrero.
- **Motores:** `tools/preparar_motores.py` endereza el tono de cada bucle a una frecuencia de encendido fija (`ENGINE_*_HZ`; si cambia el bucle, cambiar la constante). Las revoluciones son de coche de calle (960 a 2,800 rpm): subirlas hace que suene a coche de carreras.
- **Espacio:** `_update_space()` mide con un rayo por paso lo encajonado del sitio y ajusta la reverberación de `Efectos` y `Motores`, el eco de `Disparos` y, en interiores, el filtro que apaga la calle. Ningún bucle entra ni sale de golpe: todos pasan por un fundido.
- Buses creados por código: `Ambiente`, `Motores` (vehículos y sirenas), `Efectos`, `Disparos` (→ `Efectos`) → `Master` con limitador. Volumen en la pausa (`sound_volume_requested` / `sound_volume_changed`), guardado en `user://sonido.cfg`.
- **Los sonidos no se sintetizan: se buscan grabados y con licencia CC0.** Se recortan con `tools/preparar_sonidos.py` y se anotan en `docs/CREDITOS_ARTE.md`.

## Percepción y reacciones de la gente

- **`CrowdSenses`** (`core/crowd_senses.gd`, lo crea `PopulationManager`): único que escucha los sucesos (disparos, explosiones, choques, golpes, claxon, sirena, apuntar) en nombre de peatones y conductores. Comprueba vista (campo de visión y rayo contra paredes) y oído (la mitad tras un muro), y avisa con `CivilianPedestrian.perceive()` o `TrafficCar.hear_danger()`. Un suceso nuevo = un valor en `Stimulus` + sus alcances en `SIGHT`, `HEARING` y `DRIVER_FEAR` + su caso en `perceive()`. **No conectar peatones ni coches al EventBus uno por uno.** Reparte el trabajo: 8 rayos por paso y una vuelta completa cada 0.2 s.
- **`CivilianPedestrian`**: además de caminar, `WATCH` (mira o charla), `COWER`, `HANDS_UP` y `DODGE`. La respuesta depende de la distancia y de `_nerve` (temple al azar). Cambiar de estado siempre con `_set_state()` (limpia gesto y reacción pendiente). Huye por la red de banquetas. Antes de cruzar (`is_crossing()`: el tramo de banqueta corta `RoadGraph`) espera a que no venga nadie.
- **Conductores:** `set_person_ahead()` frena con tiempo ante quien está en la calzada o espera para cruzar, pita si no se quita y rodea los cuerpos.
- **Oficiales:** no saben dónde está el jugador si nadie lo ve; tras `TRACK_MEMORY` van a `_last_seen` por las banquetas y buscan. Lo actualiza cualquier `police_sighting` o un disparo a menos de 45 m.
- **Gestos y mirada:** `HumanoidBody.set_gesture()` y `look_at_point()` / `clear_look()`; los dibuja `HumanoidRig` con IK. La mirada es absoluta (`_steer`), no sumada a la animación: el reposo capturado ya mueve la cabeza.

## Revisión del PopulationManager

- Peatones y coches se revisan por turnos, unos pocos por paso de física (`check_interval` es la vuelta completa). No volver a recorrerlos todos en un paso: con 100 peatones y 50 coches daba un tirón de 20 ms cada medio segundo.

## Pruebas automáticas (headless)

No hay framework de tests: se usan scripts `extends SceneTree` ejecutados con `$GODOT --headless --path . -s <script.gd>` (fuera del proyecto, p. ej. en el scratchpad), que montan la escena en un `SubViewport`, inyectan toques con `push_input` y miden posiciones/velocidades. Para ajustar el manejo del coche, probarlo sobre un suelo enorme creado por código: en la arena choca con los muros.
