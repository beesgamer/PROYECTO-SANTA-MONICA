# Santa Mónica: reporte de proyecto para la IA que redacta los prompts

Fecha: 18 de diciembre de 2026. Quien lee esto no ve el código: este documento reúne lo necesario para escribir buenos encargos a **Claude Code**, que es quien programa, modela y prueba dentro del proyecto.

## 1. Resumen

- **Qué es:** un sandbox 3D en tercera persona al estilo GTA, ambientado en una versión ficticia de La Piedad, Michoacán. El mapa mide unas 21 hectáreas y parte de calles, manzanas, relieve y puentes reales.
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
- El límite es la GPU: conviene pedir siempre que se mida antes y después, con la cámara en movimiento.

## 6. Qué falta, por impacto

**Visual**
1. (Hecho) Arbustos de los prados de la plaza. Los setos altos recortados siguen siendo sencillos.
2. Vidrios: el cuarto no coincide con el giro del letrero (una farmacia puede enseñar ropa).
3. Variedad de vehículos: ya hay sedán, compacto, taxi, camioneta y pickup. Cada uno tiene su manejo (peso, aceleración, frenos y volante). Faltan moto y camión.
4. Animación: ya hay movimientos capturados y caída física. Falta captura propia de pistola, pies adaptados a las cuestas y animación de subir y bajar del coche.
5. Calles: flechas, líneas gastadas, basura, cables y mobiliario.
6. Noche: cielo, ventanas y faros ya están. Faltan las luces de calle y fachada, que se colocan a mano.

**Juego**
1. Audio: faltan música, voces con diálogo, radio y sonidos de interfaz. Lo básico ya existe (`SoundDirector`).
2. Contenido: solo hay una misión, sin historia ni personajes.
3. Tercer nivel de policía: reservado en el código, sin implementar.
4. Economía: pocas cosas en las que gastar.
5. Población distinta según la hora.
6. Prueba en un PC con Windows y en consola: todavía no se ha hecho ninguna.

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
- **Hay Git local** (rama `main`, sin copia en internet). Antes de un cambio grande, pedir un commit.
- Los generadores `build_santa_monica.gd`, `place_plaza.gd` y `place_calle.gd` sobrescriben trabajo: preguntar antes de ejecutarlos.
- Después de rehacer calles hay una secuencia de cierre obligatoria, descrita en `CLAUDE.md`.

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
2. Jugar una partida completa en AUTO y anotar fallos.
3. (Hechos los arbustos) Cuartos acordes con el letrero.
4. (Hecho) Audio básico: motor, pasos, disparos y ambiente. Sigue: música y voces.
5. (Hecho) Manejo propio para cada vehículo (la pickup más pesada, el compacto más ágil).
6. (Hecho, salvo las luces de calle) Noche: luna, estrellas, ventanas y faros.
7. Más misiones y una historia corta.

## 10. Ficha técnica

- Escena principal: `levels/santa_monica_alpha.tscn`. La de pruebas es `levels/sprint1_arena.tscn`. (`CLAUDE.md` aún nombra la arena como principal: está desactualizado.)
- Código: unas 12,000 líneas de GDScript en el juego y 3,000 más en herramientas, además de unos 56 scripts de Python para Blender y el mapa.
- Autoloads: `EventBus`, `GameManager`, `InputManager`, `SaveManager`.
- Carpetas: `core/` sistemas, `entities/` personajes y vehículos, `world/` mapa, `ui/` interfaz, `levels/` niveles, `assets/` arte, `tools/` generadores, `docs/` documentación.
- Más detalle: `CLAUDE.md`, `docs/ZONE01_PROGRESS.md`, `docs/ZONE02_03_PROGRESS.md`, `docs/ART_PIPELINE.md` y `docs/BLENDER_MAP_PIPELINE.md`.
- Los créditos del juego deben citar a OpenStreetMap y Overture Maps (licencia ODbL).
