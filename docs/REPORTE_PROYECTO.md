# Santa Mónica: reporte de proyecto para la IA que redacta los prompts

Fecha: 18 de diciembre de 2026. Quien lee esto no ve el código: este documento reúne lo necesario para escribir buenos encargos a **Claude Code**, que es quien programa, modela y prueba dentro del proyecto.

## 1. Resumen

- **Qué es:** un sandbox 3D en tercera persona al estilo GTA, ambientado en una versión ficticia de La Piedad, Michoacán. El mapa vestido mide unas 21 hectáreas y parte de calles, manzanas, relieve y puentes reales. Alrededor hay un blocking recorrible de toda la ciudad, la periferia y Santa Ana Pacueco (10.2 × 8.8 km; mapa en `docs/mapa_ciudad_blocking.jpg`).
- **Plataformas:** PC y consola. Nació como juego móvil, pero eso se abandonó: los límites de iPhone ya no aplican.
- **Motor:** Godot 4.7.2, Forward+, física Jolt. Se desarrolla en una Mac con chip M5, con Vulkan.
- **Estado:** se puede jugar a pie y en coche, con tráfico, peatones, policía y una misión. Hay sonido básico (motores, pasos, disparos, choques, sirena y ambiente). No hay música, voces, historia ni contenido suficiente para una partida larga.
- **Objetivo visual:** acercarse a GTA V y VI, con un estilo sobrio y cinematográfico.
- **Equipo:** una persona dirige; Claude Code ejecuta.

## 2. Qué funciona hoy

| Sistema | Estado |
|---|---|
| Jugador | Caminar, correr, saltar, cámara sobre el hombro, apuntar (con ayuda en mando) |
| Armas | Puño, pistola 9 mm y subfusil; rueda de armas con cámara lenta |
| Conducción | Subir y bajar, robar coches con o sin conductor, freno de mano, daño, humo y explosión |
| Tráfico y peatones | 9 coches y 14 peatones que se reciclan alrededor del jugador; huyen, caen y sueltan dinero |
| Policía | Hasta 2 estrellas; solo cuentan los delitos con testigos. Patrullas, oficiales a pie, arresto y evasión |
| Misiones | **Una sola:** «Encargo al otro lado del Lerma» (recoger un paquete en el Santuario y cruzar el puente) |
| Interiores | 3 abiertos, sin pantalla de carga: tienda de abarrotes, casa segura (guardar y curarse) y taller mecánico |
| Interfaz | Dinero, estrellas, arma, salud, minimapa, pausa con calidad gráfica, guardado de partida |
| Entrada | Teclado y ratón, y mando. Táctil opcional y oculto |
| Día y noche | En marcha: un día dura 48 minutos reales y empieza a las 08:00 |

## 3. Mapa

- **Zona 1, Centro:** plaza, Santuario, portales, Teatro del Pueblo y 18 lotes de calles con fachadas.
- **Zona 2, Cuestas, y zona 3, Ribera y puente:** 15 calles con fachadas, Río Lerma y Puente Cabadas.
- Las fachadas siguen fotos de referencia; los negocios tienen nombres ficticios. Algunas partes sin foto son inventadas y están anotadas.
- Hay 924 modelos `.glb`. Se generan con scripts de Blender, no a mano.
- **Sin terminar:** la plazuela y el tramo peatonal de Padre Hidalgo viejo, algunas manzanas de la ribera con volúmenes genéricos y las calles fuera del límite jugable.
- **Farolas:** son solo geometría. Las luces de calles y fachadas las coloca la persona que dirige, a mano.

### Ciudad por sectores (21 de diciembre)

**Hay tres niveles de detalle.** Todos están en el mismo nivel, `levels/santa_monica_alpha.tscn`, y comparten coordenadas: X = este, −Z = norte, 1 unidad = 1 m.

1. **Zonas vestidas originales** (`Zone01Centro`, `Zone02Cuestas`, `Zone03RiberaPuente`): unas 21 ha jugables, con fachadas hechas con fotos. Salen de `datos/mapa.json` y los lotes de calle.
2. **Base vestida del sector 05_04** (`Zone04Poniente` y `Zone05SantaAna`):
   - es el resto de la celda de 1 km que contiene el Centro (60 ha nuevas);
   - tiene 81 manzanas y 2,137 predios genéricos sobre huellas reales, sin fachadas por foto todavía;
   - su estructura es la misma que la de las zonas 1–3, para poder vestirla calle a calle.
3. **Blocking de la ciudad** (`Ciudad`):
   - cuadrícula de **11 × 9 = 99 sectores de 1 km × 1 km**, que cubre 10.2 × 8.8 km (La Piedad, periferia y Santa Ana Pacueco);
   - cada sector es una escena binaria `world/santa_monica/ciudad/sector_XX_YY.scn`; los nombres van de 00_00 (suroeste) a 10_08;
   - tiene relieve, calles, banquetas, río, vías y 35,763 volúmenes de 1–4 pisos (Overture Maps);
   - los sectores cuentan desde XX = 00 en x = −5,600 m y YY = 00 en 4,500 m al sur, así que la celda 05_04 tiene su esquina suroeste en (−600, −500).

**Cómo se conectan**
- El blocking y las zonas 4–5 recortan su geometría alrededor de la huella de las zonas que ya existen. No las tocan.
- El suelo nuevo entra 0.35 m por debajo del borde del suelo existente y el relieve se funde con ese borde en 60 m: no quedan rendijas.
- Las redes de calles (`RoadGraph`) y banquetas (`SidewalkGraph`) son un solo grafo, unido en los cruces. `WaypointGraph` indexa sus conexiones por celdas de 64 m.
- `LimitesDelMapa` está en el borde de la ciudad.

**Streaming: no hay.** Todo se carga al abrir el nivel: los 99 sectores y las 5 zonas.

**Lo que sí hay es detalle por distancia** (`visibility_range`):
- terreno detallado hasta 1.3 km y una versión simplificada (`TerrenoLejos`) más allá;
- calles hasta 1.5 km y volúmenes hasta 3 km;
- en las zonas vestidas, `DetailRanges` funde los edificios con sus versiones lejanas y `fusionar_lejanas.gd` agrupa esas versiones lejanas para ahorrar draw calls.

Aun así, **las cámaras del juego solo dibujan hasta 400 m** (`far`), así que la ciudad lejana no se ve.

Pendientes de esta arquitectura:
- streaming por sectores, si al vestir más sectores crece la memoria;
- versiones lejanas simplificadas (HLOD) de cada sector, para poder subir el `far`.

### Cómo se hizo el sector 05_04 (solo la fase A)

- **Método: kit procedural, sin Street View todavía.** `tools/la_piedad/preparar_sector.py` toma OSM, las huellas de Overture y el relieve (las fuentes de `datos_ciudad/`) y genera:
  - calles con los anchos de la zona 1 y el camellón del boulevard;
  - banquetas con bisel, lecho y agua del Lerma, árboles y pintura vial;
  - predios sobre las huellas reales (1–3 pisos al azar, con semilla fija) con puertas, ventanas y cortinas;
  - las dos redes.
- **Salida:** `datos/sector_05_04.json/.bin`, con el mismo formato que `mapa.json`.
- **Montaje:** `tools/build_sector.gd` crea `world/santa_monica/zone_04_poniente.tscn` y `zone_05_santa_ana.tscn`:
  - las mallas van en `world/santa_monica/meshes/sector_05_04/` y las referencias para Blender en `tools/la_piedad/referencia_blender/Block_Poniente_*.glb`;
  - las instancia en el nivel editando el texto, para conservar los `uid`;
  - elige las uniones de banquetas contra la colisión real.
- **Materiales: todos compartidos, ninguno nuevo.**
  - `fachada_generica.tres` (estuco del atlas, con suciedad y marcos de `acabar_genericos.gd`);
  - `calles_suelo_*` (lo pone `suelo_zona.gd`);
  - `agua_lerma.tres`;
  - los árboles de la plaza (`arbolado_zonas.gd`).
- **Fase B, sin empezar:** 26 lotes de calle (34–59) con capturas de Street View y modelos de Blender, igual que las zonas 1–3. Plan en `docs/SECTOR_05_04_PROGRESS.md`. Antes hay que adaptar `calles.py`, `place_calle.gd` y `validar_calle.gd` a las zonas 4 y 5.

## 4. Lo último que se hizo (18 de diciembre)

1. **Letreros y muros:** rediseño de rótulos, desgaste de paredes y eliminación de los errores de mallas vacías.
2. **Errores del video:** sombras dentadas, tirones al conducir en BAJA, letras rotas, humo y manchas en árboles.
3. **Realismo:**
   - personas con cuerpo realista, esqueleto, ropa, pelo y gorra (antes eran cápsulas);
   - un sedán nuevo estilo años noventa, con interior, placas y faros;
   - nubes fotográficas, asfalto escaneado, pasto con matas y luz con más contraste.
4. **Árboles y vidrios:**
   - tres especies de árbol con ramas, corteza y ramitas reales, en las mismas posiciones;
   - escaparates y ventanas con cuartos en 3D simulado (8 distintos), reflejo del cielo y de la calle, y luces que se prenden al anochecer.

Los modelos y texturas de terceros son CC0 (Blender Studio, Poly Haven y ambientCG) y están en `docs/CREDITOS_ARTE.md`. Comparativas en `docs/comparativas/`.

**Comprobado:** el juego y el editor abren con 0 errores y 0 avisos. **No comprobado:** una partida completa jugada por una persona después de estos cambios.

## 5. Rendimiento

Meta: 60 FPS a 1080p. Medido a 2912×1489 en la M5, recorriendo el circuito de la ciudad a 16 m/s con población:

| Calidad | FPS | GPU media | GPU p99 |
|---|---|---|---|
| AUTO | 64 | 14.0 ms | 15.1 ms |
| ALTA (de noche) | 60 | 14.1 ms | 15.1 ms |

- **ULTRA** no llega a 60 FPS en esta Mac: es la única con iluminación global (SDFGI).

**Medición del 21 de diciembre:** con la ciudad completa y las zonas 4–5 cargadas, en una ventana de 1920×1080 en la M5 (Vulkan sobre Metal). Se recorrieron 2.4 km por calles a 12 m/s, del Centro al poniente, al sur y de vuelta, en AUTO, con tráfico y peatones. AUTO se quedó en escala 1.0 todo el recorrido.

| Zona | FPS medio | Cuadro p95 | GPU media / p95 | Draw calls media / p95 / máx | Primitivas media | VRAM | RAM |
|---|---|---|---|---|---|---|---|
| Centro (zonas 1–3) | 82.5 | 13.9 ms | 11.9 / 13.8 ms | 1,226 / 1,740 / 2,048 | 1.4 M | 1,096 MB | 625 MB |
| Sector 05_04 (zonas 4–5) | 93.8 | 12.5 ms | 10.4 / 12.5 ms | 424 / 987 / 1,359 | 0.45 M | 1,096 MB | 631 MB |

- El sector nuevo es más barato que el Centro porque aún no tiene fachadas por foto. Cuando se vista, sus draw calls subirán hacia las del Centro.
- Hubo picos aislados de 76–134 ms en cuadros sueltos, al arrancar y al entrar a zonas nuevas, probablemente compilación de sombreadores.
- La VRAM y la RAM no cambian entre zonas porque todo está cargado desde el principio.
- No se ha medido en PC con Windows ni en consola.

**Oclusión de cámara (21 de diciembre).** `Oclusores` en el nivel: 19,470 cajas de `tools/build_oclusores.gd` dentro de los volúmenes macizos de las zonas 1–5 (portales, pasajes, locales abiertos, plaza, Teatro e interiores quedan fuera). Se activa en `GraphicsSettings` (`use_occlusion_culling`), sin tocar `project.godot`. Medido en el mismo recorrido de 2.4 km a 12 m/s y 1920×1080 en AUTO, **alternando sin y con oclusión cada segundo en la misma pasada** (dos pasadas seguidas daban hasta 1 ms de diferencia por la temperatura de la máquina, más que el efecto medido):

| Zona | Oclusión | FPS | GPU media / p95 | Draw calls total media / p95 / máx | de cámara media / máx | de sombras media | Primitivas total / de cámara |
|---|---|---|---|---|---|---|---|
| Centro | No | 81.5 | 12.16 / 14.20 ms | 1,230 / 1,769 / 1,979 | 508 / 947 | 681 | 1.38 M / 0.43 M |
| Centro | **Sí** | **84.8** | **11.73 / 13.35 ms** | **999 / 1,634 / 1,976** | **270 / 541** | 688 | **1.25 M / 0.27 M** |
| 05_04 | No | 88.2 | 11.16 / 12.74 ms | 431 / 991 / 1,263 | 241 / 743 | 149 | 0.45 M / 0.25 M |
| 05_04 | **Sí** | **90.1** | **10.83 / 12.20 ms** | **297 / 673 / 1,041** | **106 / 357** | 150 | **0.36 M / 0.16 M** |

- Draw calls de cámara: −47 % en el Centro y −56 % en 05_04. El total baja menos (−19 % y −31 %) y el máximo del Centro no cambia, porque lo ponen las sombras, que la oclusión no toca.
- CPU de render: +0.1 ms (el trazado de rayos del búfer de oclusión). VRAM y RAM: sin cambio.
- **Comprobado que no desaparece nada:** 104 vistas fijas alrededor de la plaza y los portales y 6 giros de esquina, renderizados sin y con oclusión con la escena congelada y comparados píxel a píxel. 80 vistas salen idénticas; en el resto quedan como mucho 136 píxeles sueltos de ruido temporal en bordes. Los giros dan 0 píxeles distintos salvo cuando la cámara de prueba atraviesa un muro, cosa que en juego impide el brazo de cámara. Capturas: `docs/comparativas/2026-12-21_oclusion_esquinas.jpg`.

**Sombras de coches y personas (21 de diciembre).** Sin población, el Centro hace ~290 llamadas de sombra; con tráfico y peatones, ~680: cada coche eran ~15 llamadas por cascada (una por pieza y superficie: defensas, micas, llantas…) y cada persona 5–6 (una por prenda). Ahora cada coche proyecta su sombra con una sola malla combinada (`VehicleArt`, misma silueta) y las personas dejan de dar sombra con zapatos, pelo y gorra desde 25 m y con la cabeza desde 60 m. Mismo recorrido, código anterior y nuevo en orden antes-después-después-antes tras calentar la máquina:

| Centro | Antes | Después |
|---|---|---|
| Draw calls de sombra media / máx | 681 / 1,600 | 508 / 1,133 |
| Draw calls totales media / p95 / máx | 995 / 1,607 / 1,962 | 822 / 1,294 / 1,472 |
| GPU media | 12.5 ms | 12.6–13.4 ms (sin diferencia medible: los triángulos son los mismos; la segunda pasada ya iba con la máquina caliente) |

- En 05_04 las llamadas de sombra bajan de 149 a 126.
- El ahorro es de CPU y del controlador (menos llamadas), no de GPU. Con la máquina caliente tras cinco recorridos seguidos la media bajó a 61 FPS en AUTO (GPU 13.4 ms, todavía por debajo del objetivo de 14.5 ms con el que AUTO baja la escala): conviene medir en Windows y en consola.
- Comprobado con capturas del código anterior y el nuevo (sedán y patrulla al atardecer): sombras en el suelo idénticas; en la carrocería solo cambian matices en las juntas.
- El límite es la GPU: conviene pedir siempre que se mida antes y después, con la cámara en movimiento.

## 6. Qué falta, por secciones

Actualizado el 21/12/2026 con el análisis del gameplay de GTA VI. Las soluciones técnicas de cada punto marcado con § están en `docs/MUNDO_ABIERTO_GTA6.md`. Las misiones quedan fuera por ahora. Dentro de cada sección, lo primero es lo que más se nota.

**1. Mundo vivo: tráfico y vehículos**
1. Tráfico en toda la red de calles, con carriles, cruces con ALTO, semáforos en el boulevard y simulación lejana sin nodos (§3.1). Hoy solo circula por una vuelta de 1.9 km.
2. Coches estacionados en la orilla y en los estacionamientos, que se pueden robar (§3.2).
3. Más vehículos: combis y peseras, camión urbano, pipa de gas, camión de reparto, motos y bicicletas (§3.3). Faltan moto y camión desde antes.
4. Puertas que se abren y se quedan abiertas, romper la ventana o puentear para robar (§7).
5. Daño visible: abolladuras, vidrios rotos, humo del cofre y aviso de motor dañado (§7).
6. Humo de escape en vehículos pesados (§2.5).
7. Opcional: lancha en el Lerma (§7).

**2. Mundo vivo: gente y animales**
1. Puntos de escena: gente sentada en bancas y fondas, recargada, vendiendo o al teléfono (§4.1).
2. Grupos que caminan juntos y paseadores de perros (§4.2).
3. Perros callejeros y palomas en la plaza (§4.3).
4. Población y tráfico distintos según la hora (§4.4).

**3. Ciudad: densidad y horizonte**
0. (Hecho el 21/12/2026) Blocking de toda la ciudad: relieve, calles, banquetas, Lerma, arroyos, vías, puentes y 36,984 volúmenes, todo recorrible y con la red de calles unida. Falta detallarlo por zonas como el Centro. (21/12/2026) El resto del sector 05_04 ya tiene su base vestida (zonas 4 y 5: 81 manzanas, 2,137 predios); faltan sus 26 lotes de calle (`docs/SECTOR_05_04_PROGRESS.md`). Pendiente: los 17 pasos superiores (libramiento y entronques) van a nivel porque OSM no trae terraplenes; modelarlos con sus rampas.
1. Horizonte: las cámaras solo ven 400 m. Para ver la ciudad de lejos hay que subir `far` con versiones lejanas (HLOD) de los sectores y cerros fuera del recuadro (§3.5).
2. Mobiliario y desorden: mesas y sombrillas, puestos y tianguis, conos y obras, tendederos y más cables (§3.4). Flechas, ALTO, manchas, botes y bolardos ya están (`detalle_calles`).
3. Variedad de pavimento: adoquín hexagonal y losetas de colores (§6.3).
4. Señalética de dirección en el boulevard (§8).
5. Lo pendiente del mapa: Padre Hidalgo viejo y la plazuela, manzanas genéricas de la ribera, la privada de Zaragoza y lo que queda fuera de `LimitesDelMapa` (ver `ZONE01_PROGRESS.md` y `ZONE02_03_PROGRESS.md`).
6. Luces de calle y fachadas: las coloca el usuario a mano.

**4. Imagen: luz, cámara y superficie**
1. Rebote de luz sin SDFGI: luz del suelo en el shader de muros y oclusión horneada en las fachadas (§2.1). Es lo que más acerca la imagen a GTA VI.
2. Cámara de coche con retraso, mirada adelante y FOV según la velocidad (§2.3).
3. Desenfoque de movimiento al conducir (§2.2) y destello del sol (§2.4).
4. Vegetación que se dobla al pasar el jugador o un coche (§6.2).
5. Huellas en arena y tierra, y rodadas en el pasto (§6.1).
6. Vidrios: el cuarto que se ve no coincide con el letrero (una farmacia puede enseñar ropa).
7. Setos altos recortados, todavía sencillos.

**5. Jugador a pie**
1. Pies adaptados a las cuestas con IK (§5).
2. Tropezar con guarniciones y empujar al pasar entre gente (§5).
3. Nadar y bucear en el Lerma (§5).
4. Animaciones de subir y bajar del coche, y captura propia de pistola.

**6. Navegación e interfaz**
1. Ruta GPS en el minimapa con indicaciones de giro (§8).
2. Mapa grande en la pausa, con marcador.
3. Minimapa que se aleja con la velocidad y nombre de la calle al entrar en ella (§8).

**7. Rendimiento y plataformas**
1. (Hecho 21/12) Oclusión de cámara en las zonas 1–5 y llamadas de sombra de coches y personas (−25 %). Lo que queda de sombras son los edificios (~160 llamadas en el Centro), ya con su HLOD.
2. Simulación por niveles e impostores para coches y gente lejanos (§9).
3. Pruebas en un PC con Windows (Direct3D 12) y en consola: todavía no se ha hecho ninguna.
4. Conducir de verdad por las tres zonas: ningún lote de calles se ha probado con un vehículo en marcha. Además, 16 posiciones de la red chocan contra `Block_Centro_PlazaPrincipal`.

**8. Audio**
1. Tráfico ambiental, radio, música, voces y sonidos de interfaz. Lo básico ya existe (`SoundDirector`).

**9. Juego (después del mundo abierto)**
1. Contenido: solo hay una misión, sin historia ni personajes.
2. Tercer nivel de policía: reservado en el código (`MILITARY_3`), sin implementar.
3. Economía: pocas cosas en las que gastar.

## 7. Reglas que todo prompt debe respetar

**Código**
- GDScript con tipado estricto en todo.
- Los sistemas se comunican por señales del autoload `EventBus`, no con referencias directas.
- Sin rutas frágiles (`get_node("../../...")`). Reutilizar nodos, no crearlos ni destruirlos en bucles.
- Si se pide solo código, no tocar escenas `.tscn`. `project.godot` se cambia desde el editor.

**Arte**
- No poner luces `OmniLight3D` ni `SpotLight3D` en calles ni fachadas.
- Nada de cajas grises redondeadas en la interfaz, colores neón, cilindros de luz tipo láser u objetos flotando y girando.
- No simplificar el trazado real de las calles.
- Marcas y negocios ficticios. Material de terceros solo con licencia compatible y acreditado.
- Texturas PBR de 2K, con niveles de detalle por distancia.

**Proceso**
- **Hay Git local, sin copia en internet:** 16 commits; se trabaja en la rama `playtest-19-dic`.
  - El blocking de la ciudad y el sector 05_04 **aún no tienen commit**.
  - Además, cada generador guarda una copia del nivel en `tools/la_piedad/respaldo_*/`.
  - Antes de un cambio grande, pedir un commit.
- Los generadores `build_santa_monica.gd`, `place_plaza.gd` y `place_calle.gd` sobrescriben trabajo: preguntar antes de ejecutarlos.
- Después de rehacer calles hay una secuencia de cierre obligatoria, descrita en `CLAUDE.md`.
- **Ciudad y sectores:**
  - Orden de los generadores: `build_puentes.gd` → `build_sector.gd` → `preparar_ciudad.py` → `build_ciudad.gd`. Los tres primeros reescriben los grafos o la huella que usa el último.
  - `build_sector.gd -- --force` sobrescribe las zonas 4–5: cuando ya tengan lotes, preguntar antes.
  - No editar a mano `ciudad/sector_*.scn` ni `datos/sector_05_04.*`: se regeneran.
  - No guardar `santa_monica_alpha.tscn` con `PackedScene.pack()` desde un script: se edita como texto.
  - Al pedir otro sector vestido, crear su propio `datos/sector_XX_YY` y añadirlo a `ZONAS_NUEVAS` en `preparar_ciudad.py`; no regenerar `mapa.json`, que reordena las manzanas de las zonas 1–3.
  - Recorrer `WaypointGraph` con `get_links_near()`, nunca la lista `links` entera.
  - Después de cambiar edificios o colisiones de cualquier zona (lotes de calle, `place_calle.gd`, `build_sector.gd`), volver a ejecutar `tools/build_oclusores.gd`: los oclusores se sacan de la colisión real.

## 8. Cómo escribir un buen prompt para este proyecto

Claude Code lee `CLAUDE.md` por su cuenta: **no hace falta repetir la arquitectura**. Sirve más esto:

1. **Un objetivo por encargo.** «Rehacer los árboles» funciona mejor que «mejorar todos los gráficos».
2. **Referencia visual:** captura o video con la ruta completa del archivo y el segundo donde se ve el problema.
3. **Lugar concreto:** calle, negocio o zona.
4. **Resultado esperado,** descrito como lo vería quien juega.
5. **Límites:** qué no tocar y cuánto rendimiento se puede gastar.
6. **Comprobación:** capturas de antes y después desde la misma cámara, FPS antes y después, y 0 errores.

Evitar: pedir que «se vea igual que GTA VI», dar por hechas funciones de otros motores, inventar nombres de archivos o nodos, y fijar soluciones técnicas sin necesidad. Es mejor describir el problema y dejar que Claude Code elija la solución.

### Plantilla

```text
OBJETIVO: [una sola cosa]
DÓNDE: [calle, objeto o sistema]
PROBLEMA ACTUAL: [qué se ve o qué pasa] (captura: /ruta/completa)
RESULTADO ESPERADO: [cómo debe verse o comportarse]
REFERENCIA: [/ruta/completa]
NO TOCAR: [lista]
RENDIMIENTO: mantener 60 FPS en AUTO; medir antes y después con la cámara en movimiento.
ENTREGA: capturas antes/después desde la misma cámara, 0 errores y lista de lo que quede pendiente.
Haz una copia de seguridad antes de empezar.
```

### Ejemplo

```text
OBJETIVO: rehacer los árboles de calles y plaza para que no parezcan bolas.
DÓNDE: camellón del boulevard y plaza principal.
PROBLEMA ACTUAL: copas redondas y macizas; la corteza se estira de cerca.
RESULTADO ESPERADO: copas irregulares con huecos por donde pasa la luz, ramas visibles y al
menos 3 variantes. Conservar las posiciones actuales y el viento.
NO TOCAR: edificios, calles, colisiones ni luces.
RENDIMIENTO: mantener 60 FPS en AUTO; medir antes y después con la cámara en movimiento.
ENTREGA: capturas antes/después en el boulevard y la plaza, 0 errores y pendientes.
Haz una copia de seguridad antes de empezar.
```

## 9. Orden sugerido

1. (Hecho) Repositorio Git local. Falta una copia fuera de la computadora.
2. Jugar una partida completa en AUTO, conduciendo por las tres zonas, y anotar fallos.
3. (Hecho) Oclusión de cámara y recorte de las llamadas de sombra.
4. Tráfico en toda la red y coches estacionados.
5. Rebote de luz falso y oclusión horneada en las fachadas.
6. Puntos de escena y grupos de gente.
7. Horizonte fuera del límite del mapa.
8. Cámara de coche, desenfoque de movimiento y ruta GPS.
9. Después: robo con puertas y daño visible, animales, nado, y las misiones.

## 10. Ficha técnica

- Escena principal: `levels/santa_monica_alpha.tscn`. La de pruebas es `levels/sprint1_arena.tscn`. (`CLAUDE.md` aún nombra la arena como principal: está desactualizado.)
- Código: unas 12,000 líneas de GDScript en el juego y 3,000 más en herramientas, además de unos 56 scripts de Python para Blender y el mapa.
- Autoloads: `EventBus`, `GameManager`, `InputManager`, `SaveManager`.
- Carpetas: `core/` sistemas, `entities/` personajes y vehículos, `world/` mapa, `ui/` interfaz, `levels/` niveles, `assets/` arte, `tools/` generadores, `docs/` documentación.
- Más detalle: `CLAUDE.md`, `docs/ZONE01_PROGRESS.md`, `docs/ZONE02_03_PROGRESS.md`, `docs/ART_PIPELINE.md`, `docs/BLENDER_MAP_PIPELINE.md` y `docs/MUNDO_ABIERTO_GTA6.md` (referencia GTA VI).
- Los créditos del juego deben citar a OpenStreetMap y Overture Maps (licencia ODbL).
