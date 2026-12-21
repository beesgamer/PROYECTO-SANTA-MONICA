# Mundo abierto: referencia GTA VI y cómo llevarlo a Santa Mónica

Análisis del video «GTA 6 Open World Gameplay on PS5 Slim» (13 min, 720p60; `~/Downloads`), hecho el 21/12/2026.
Alcance: **solo mundo abierto** (misiones fuera). Cada punto dice qué se ve (con minuto), qué tenemos y cómo hacerlo en Godot 4.7 respetando `CLAUDE.md`.
La lista priorizada está en `docs/REPORTE_PROYECTO.md`, sección 6.

Datos técnicos de referencia: GTA VI usa iluminación global y reflejos por trazado de rayos, mezclados con técnicas de pantalla, y apunta a 30 FPS en consola (Digital Foundry). Nosotros pedimos 60 FPS: **no se puede copiar su técnica, sí su resultado**, con trucos horneados y baratos.

---

## 1. Qué hace que se vea «GTA VI» (lo que más pesa)

| # | Qué se ve | Dónde | Nosotros hoy |
|---|---|---|---|
| A | Luz rebotada: el suelo soleado aclara los bajos de las fachadas, nada queda negro en la sombra | todo el video, 0:15, 4:32 | Solo en ULTRA (SDFGI); en ALTA/MEDIA, luz del cielo plana |
| B | **Densidad**: en cada encuadre hay de 10 a 30 coches, gente, postes, cables, conos, toldos, mesas | 0:45, 4:30, 5:30, 6:45 | Calles vestidas, pero tráfico solo en un circuito y nada estacionado |
| C | Calles **con vida propia**: terrazas con gente sentada, paseadores de perros, grupos, patinetes | 4:30, 8:30–8:45, 12:15 | Peatones que caminan, miran y huyen |
| D | Horizonte lleno: siempre hay ciudad, cerros o agua al fondo; el borde del mapa no se nota | 1:15, 6:30, 10:30 | `LimitesDelMapa` y fondo con huecos en varios sitios |
| E | Cámara de coche viva: baja, con retraso, desenfoque de movimiento y destello del sol | 1:00–2:30 | Cámara fija tras el coche, sin desenfoque |
| F | Vegetación densa que reacciona al paso (matas, palmas, pasto alto) | 2:00, 9:00, 11:30 | Pasto con viento; no reacciona |
| G | Huellas y marcas: pisadas en arena, rodadas en el pasto, polvo | 2:00, 11:15 | Solo agujeros de bala y quemaduras |

---

## 2. Iluminación y cámara

### 2.1 Rebote de luz sin SDFGI (A) — prioridad alta
SDFGI cuesta 8 ms al moverse y el `LightmapGI` no admite el ciclo de día: hay que fingirlo, como hacía GTA V.
1. **Rebote del suelo en el shader de muros** (`muro_comun.gdshaderinc`, común a `calles_muros` y `fachada_generica`): añadir a la luz ambiental `bounce = sol_energia * color_suelo * clamp(-NORMAL_mundo.y*0.5+0.5) * altura_falloff`, con `altura_falloff = exp(-altura/4 m)` (la `UV2.x` ya guarda la altura). `DayNightCycle` escribe `sol_energia` y `color_suelo` (asfalto cálido de día, casi cero de noche). Coste: unas pocas instrucciones y nada de GPU extra.
2. **Oclusión horneada por vértice** en Blender (`fachadas_kit.py`): esquinas, bajo balcones, toldos y cornisas, guardada en `COLOR.rgb` o en un canal libre. Es lo que da «peso» a la arquitectura en el video (4:32). El shader la multiplica solo con la luz ambiental, no con la directa.
3. **SSIL en ALTA**, solo si al medirlo con la cámara en movimiento cuesta menos de 1.5 ms; si no, dejarlo en ULTRA.
4. SSAO con radio mayor (1.5–2 m) y `light_affect` 0.1 para el contacto de coches y gente con el suelo.

### 2.2 Desenfoque de movimiento en coche (E)
Godot no lo trae. Hacer un `CompositorEffect` (compute shader) que lea el búfer de velocidades (Forward+ ya lo genera con TAA; si no hay TAA, desenfoque radial por velocidad de la cámara). Solo al conducir y por encima de ~40 km/h, con 8 muestras. Clase `core/motion_blur_effect.gd`, que se añade al `Compositor` de la cámara del coche.

### 2.3 Cámara de coche (E)
En `SedanBase`: muelle crítico amortiguado con retraso en la posición (0.15 s) y en el giro (0.25 s); mira adelante en curvas (`look_ahead` según la velocidad angular); FOV de 56 a 64 con la velocidad; altura más baja (1.6 m sobre el techo). Sacudida suave por baches (ya existe `CameraShake`).

### 2.4 Destello del sol
`CompositorEffect` o un `Sprite` de pantalla que pinte un halo y unas manchas de lente según `dot(cámara, sol)`, con oclusión por un rayo al sol cada 0.1 s. Sutil, como a la 1:15 del video.

### 2.5 Humo de escapes y calor
Camiones y combis echan humo (2:30). Usar `ParticleLibrary` con `volumen.gdshader`: un emisor por vehículo pesado que se enciende al acelerar.

---

## 3. Densidad del mundo

### 3.1 Tráfico en toda la red, no solo en el circuito (B) — prioridad muy alta
Hoy `TrafficCar` va sobre un `PathFollow3D` en una vuelta de 1.9 km. GTA tiene tráfico en cada calle.
- **Red de carriles** generada desde `datos/mapa.json` con un script nuevo (`tools/build_carriles.gd`): por cada calle de `RoadGraph`, un carril por sentido (respetando los sentidos de OSM) desplazado del eje, y en cada cruce las conexiones posibles (recto, izquierda, derecha) como curvas de Bézier. Se guarda como `Resource` (`LaneGraph`), no como nodos.
- **Conducción**: cada coche guarda (carril, distancia) y avanza con el **modelo IDM** (Intelligent Driver Model: acelera hasta su velocidad deseada y frena según la distancia y la velocidad del coche de delante). En los cruces, **prioridad por ALTO** (el atlas ya pinta los ALTO, así que se usan esos datos) y semáforos solo en los cruces del boulevard.
- **Dos niveles de simulación**: a menos de 150 m de la cámara es un `TrafficCar` del pool (como ahora); más lejos es solo un número en un arreglo que avanza por el grafo, sin nodo. Así puede haber 150–200 coches «vivos» con 50 nodos.
- El rayo frontal, `set_person_ahead()`, `receive_impact()`, `hijack()` y `hear_danger()` siguen igual: solo cambia quién da la posición.

### 3.2 Coches estacionados (B) — prioridad muy alta
En el video media calle tiene coches en la orilla (3:00, 4:30, 8:00).
- `tools/build_estacionados.gd`: pone puntos a lo largo de la guarnición **donde no hay** guarnición amarilla, puertas de cochera ni esquinas (la información ya está en `detalle_calles.gd`), más los estacionamientos reales.
- `PopulationManager` llena los puntos cercanos con un pool de `SedanBase` **dormidos** (`freeze`, sin `_physics_process`, mismo modelo y color que el tráfico). Robarlos es el delito leve actual. Al alejarse se reciclan: el punto recuerda si el jugador se llevó el coche.

### 3.3 Más tipos de vehículo
Lo que da carácter mexicano a La Piedad: **combis/peseras** (rutas fijas de pasaje), **camión urbano**, **pipa de gas**, **camión de reparto**, **motos** (muchas) y **bicicletas**. Las motos llevan un `VehicleBody3D` de dos ruedas con estabilización por torque (como la ayuda de `SedanBase`) y caída con ragdoll del conductor.

### 3.4 Mobiliario y desorden (B)
Por calle, desde las recetas de `calles.py`: mesas y sombrillas de las fondas (4:30), puestos ambulantes y tianguis, botes, cajas, diableros, macetas, motos estacionadas, **conos y obra** (1:00), tendederos y **más cables** cruzando las calles secundarias (5:30). Todo en MultiMesh por trozos y con `visibility_range`, como `detalle_calles`.

### 3.5 Horizonte (D)
Fuera de `LimitesDelMapa`: anillo de **colonias de relleno** (cajas con `fachada_generica.tres` y azoteas con tinacos, generadas desde las huellas de Overture) hasta 600 m, y más lejos los **cerros** (malla de relieve real a baja resolución) con la bruma de `DayNightCycle`. Revisar desde el puente y las cuestas, que es donde más se ve el fondo.

---

## 4. Gente y animales

### 4.1 Puntos de escena (C) — prioridad alta
Es el sistema «scenario» de GTA: lugares donde un peatón hace algo en vez de caminar.
- `ScenarioPoint` (`Marker3D` con script): tipo (`SENTARSE`, `MESA`, `RECARGARSE`, `VENDER`, `FUMAR`, `TELÉFONO`, `PLATICAR`, `LIMPIAR`), orientación, horario y probabilidad. Se ponen por herramienta junto al mobiliario (bancas de la plaza, mesas de fonda, puertas de negocio) y en las recetas de calle.
- `PopulationManager` asigna peatones libres a los puntos cercanos; `CivilianPedestrian` gana el estado `SCENARIO` (anima, mira con `look_at_point()` y sale huyendo con la misma `perceive()` de siempre).
- Hace falta animación de estar sentado, recargado y con el teléfono: nuevos clips CMU en `clips.json`.

### 4.2 Grupos y paseadores
Peatones en parejas o tríos que comparten ruta (un líder y seguidores con desfase lateral) y que platican al detenerse. Señoras con bolsa del mercado, niños con uniforme a la salida de la escuela (por hora).

### 4.3 Animales
- **Perros callejeros y con correa**: cuadrúpedo sencillo con esqueleto propio y 4 clips (caminar, trotar, echarse, ladrar); huyen con `CrowdSenses`. Son muy de La Piedad.
- **Palomas en la plaza**: bandadas en GPU (MultiMesh con un shader que anima el aleteo y calcula el vuelo), que levantan el vuelo al acercarse el jugador o con un disparo. Sin nodos por ave.

### 4.4 Población según la hora
Densidad y tipo de peatón por franja horaria (mercado por la mañana, plaza llena al atardecer, poca gente de madrugada), leída en `PopulationManager` desde `time_of_day_changed`. Tráfico igual.

---

## 5. Jugador a pie

| Qué | Video | Cómo |
|---|---|---|
| **Tropezar** con guarniciones y al chocar corriendo con gente | 5:15 | Rayo a la altura del pie al correr; si hay escalón de más de 12 cm sin velocidad vertical, ragdoll parcial (`HumanoidRagdoll` solo en piernas) o clip de tropiezo y recuperación |
| **Empujar al pasar** entre gente | 12:15 | Impulso lateral y gesto de hombro en el peatón (`react_to_hit` suave), sin delito |
| **Pies en cuestas** | todo el video | IK de dos huesos por pierna en `HumanoidRig` (ya resuelve brazos): rayos desde las caderas y la pelvis baja lo que haga falta |
| **Nadar y bucear** en el Lerma | 9:15 | Estado `SWIM` en `player.gd` cuando el `WaterVolume` cubre más de 1.2 m; flotabilidad, clips de nado y salida por las orillas bajas |
| Pasar entre matas | 11:30 | Ver §6.2 |

---

## 6. Superficie del mundo

### 6.1 Huellas y rodadas (G)
Una **textura de rastro** de 1024² que sigue a la cámara (128 m) donde los pies y las ruedas pintan, con un `SubViewport` fijo o, mejor, una escritura por compute shader. La leen `pasto.gdshader` (aplasta las briznas), `suelo_escaneado.gdshader` (tierra y arena más oscuras y hundidas) y la arena de la orilla. Se borra poco a poco.

### 6.2 Vegetación que reacciona (F)
Uniform global con hasta 8 «empujadores» (jugador, coches cercanos y peatones cerca de la cámara), escrito una vez por cuadro; `follaje_comun.gdshaderinc` y `pasto.gdshader` doblan los vértices alejándolos de ellos. Sin coste de CPU por planta.

### 6.3 Variedad de pavimento
Adoquín hexagonal, losetas de colores y adocreto en la plaza y las banquetas nuevas (12:00). Celdas nuevas en las texturas `calles_*` comunes, no texturas por calle.

---

## 7. Vehículos: robo y daños

| Qué | Video | Cómo |
|---|---|---|
| **Puertas que se abren** al subir y se quedan abiertas al bajar | 2:45, 4:30 | Puertas como piezas separadas en `build_sedan.py` (`DoorFL`…) con bisagra animada por `VehicleArt` (opcional por nombre, como las ruedas). El jugador se pone en el punto de la puerta con IK de mano en la manija |
| Animación de entrar y salir | 3:00 | Clips de mocap (pendiente de animación ya anotado) |
| **Romper la ventana o puentear** un coche estacionado | 3:15, 4:45 | Opción al robar uno estacionado: romper el vidrio (rápido, ruido que oyen los testigos con `CrowdSenses`) o puentear con un minijuego de dos gatillos (silencioso, lento). Vidrio roto = cambio de superficie en `CabinMesh` + partículas |
| **Daño visible** («motor dañado») | 2:45 | Deformación por vértices de `BodyMesh` en la CPU **solo al chocar** (abolladura esférica en el punto de impacto, limitada), humo del cofre en `CRITICAL` (ya existe el estado) y aviso en el HUD |
| Vehículos de agua | 9:30–11:00 | Opcional: lancha sencilla en el Lerma (flotación con 4 puntos en `agua.gdshader`, que debería exponer las olas en GDScript con la misma fórmula). Prioridad baja: el Lerma real no se navega |

---

## 8. Navegación e interfaz

- **Ruta GPS en el minimapa** (0:45, 3:30, 6:00): A* sobre `RoadGraph` respetando los sentidos, recalculada cada 1 s o al salirse; dibujada en `minimap.gd` con `ShapeBatch`. Indicación de giro «Gira a la izquierda · 20 m» con el estilo de `HudStyle` (texto suelto, sin caja gris, según las reglas de arte).
- **Mapa grande** en la pausa con marcador elegible.
- Minimapa que se **aleja con la velocidad** y gira con la cámara.
- **Nombre de la calle** al entrar en ella (abajo a la derecha, 2 s).
- **Señalética vial** de la ciudad: placas de calle ya hechas; faltan las de dirección (Morelia, Guadalajara, Centro) en el boulevard y las salidas.

---

## 9. Rendimiento para sostener la densidad

GTA VI va a 30 FPS en consola; para 60 con todo lo anterior hace falta:
1. **Oclusión** (`OccluderInstance3D`): **hecho el 21/12/2026** en las zonas 1–5 (`tools/build_oclusores.gd`; resultados en `docs/REPORTE_PROYECTO.md` §5). Los draw calls de cámara bajaron a la mitad, pero las sombras, que la oclusión no toca, son ahora la mayor parte. Plan original: Hornear oclusores por manzana (cajas de los volúmenes genéricos: baratas y conservadoras) y activar `rendering/occlusion_culling/use_occlusion_culling`. En calles encajonadas debería quitar entre la mitad y dos tercios de las llamadas de dibujo.
2. Simulación por niveles para tráfico y peatones (§3.1): nodos solo cerca.
3. Impostores para coches y gente de lejos (`*_lejos`, como los árboles).
4. Medir en Windows con **Direct3D 12**: es el controlador de Windows del proyecto (`driver.windows="d3d12"`) y nunca se ha probado.

---

## 10. Lo que no conviene copiar

- Trazado de rayos para GI y reflejos: no cabe en 60 FPS; se finge (§2.1).
- Cajas de aviso grises del video (3:30): las reglas de arte del proyecto las prohíben; texto suelto con sombra.
- Rascacielos, autopistas elevadas y playa de Miami: La Piedad tiene otra escala. El equivalente en densidad son el mercado, el tianguis, las combis y la plaza llena.

Fuentes técnicas: Digital Foundry sobre el tráiler de GTA VI (pushsquare.com, purexbox.com); notas de Godot 4.6 y 4.7 (godotengine.org/releases).
