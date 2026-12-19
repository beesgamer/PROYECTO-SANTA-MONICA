# Progreso de Zone01Centro

Lista de calles de `world/santa_monica/zone_01_centro.tscn`, una por lote. `[x]` = capturada, modelada, colocada y comprobada.
B05 = `Manzanas/Block_Centro_05`, etc.

**ESTADO →** los 18 lotes de la zona 01 están hechos. Pendientes en «Para revisar» al final de este documento. Nada a medias.

## Hecho antes de esta lista
- [x] Portales noreste y sur de la plaza (B05, B10)
- [x] Plaza Principal, Santuario y explanada
- [x] `plaza_1`: Melchor Ocampo, del portal sur a la fuente (B10)
- [x] `teatro`: foro, escuela y costado poniente del Santuario

## Pendiente
Primero lo que se ve desde la plaza; después, hacia fuera.
- [x] 01 `hidalgo`: Av. Hidalgo, de la plaza a Riva Palacio (B11 suroeste, B14 noreste)
- [x] 02 `mariano_silva`: Mariano Silva y Aceves, de la plaza a Benito Juárez (B14 oriente, B10 poniente)
- [x] 03 `pedro_chavolla`: Pedro Chavolla, de la plaza a Guillermo Prieto (B05 sureste, B11 noroeste)
- [x] 04 `presidencia`: Palacio Municipal y su costado (Block_Centro_Presidencia, B04)
- [x] 05 `aquiles_serdan`: Aquiles Serdán, de la plaza al norte (B03, B04)
- [x] 06 `morelos`: Morelos, de la plaza al boulevard (B03, B05)
- [x] 07 `25_de_julio`: 25 de Julio, costado poniente de la plaza (B07, B09, B04, B02)
- [x] 08 `benito_juarez`: Benito Juárez, detrás del Santuario (B08, B10, B12, B13)
- [x] 09 `melchor_ocampo_sur`: Melchor Ocampo, al sur de Juárez (B12, B13)
- [x] 10 `riva_palacio`: Riva Palacio (B11, B14, B17)
- [x] 11 `hidalgo_2`: Av. Hidalgo, de Riva Palacio a Manuel Doblado (B16, B17)
- [x] 12 `nicolas_bravo`: Nicolás Bravo (B11, B17, B19)
- [x] 13 `guillermo_prieto`: Guillermo Prieto (B05, B06)
- [x] 14 `20_de_noviembre`: 20 de Noviembre y el andador a Riva Palacio (B14, B15, B16, B18)
- [x] 15 `16_de_septiembre`: 16 de Septiembre y Manuel Doblado (B16, B18, B19, B20)
- [x] 16 `justo_mendoza`: Justo Mendoza (B13, B15, B18)
- [x] 17 `boulevard`: frentes al Blvd. Lázaro Cárdenas y Plazuela Cabadas (B01, B03, B05, B06)
- [x] 18 `madero`: Francisco I. Madero y Mariano Jiménez poniente (B02, B07, B09, B12)

## Receta de un lote
1. `python3 tools/capturar_street_view.py 04_presidencia a:x,n,rumbo ...` (abre su propia ventana de Safari y la pone al frente; si queda tapada, la captura sale lisa). Mirar las fotos antes de modelar.
   Para medir: con fov 90, una fachada a distancia D cumple `s = s_cámara + (px − centro) / (ancho/2) × 1.82 × D`.
   En calles angostas, añadir vistas oblicuas (±40° del eje, inclinación 18) para ver remates y alturas.
2. `tools/la_piedad/calles.py`: entrada nueva en `CALLES_FACHADAS` y `BANQUETA` (y `SENALES`, `POSTES`). Cada predio empieza en el lado de la calle.
   Si la acera se quiebra, un tramo por recta: `"Block_X"`, `"Block_X/2"`. Si un edificio se remete de la banqueta, añadir el hueco a `PATIOS`.
3. `preparar_mapa.py` (necesita un entorno con numpy, scipy, pillow y shapely ≥ 2.1). Solo deben cambiar las manzanas del lote.
4. `tools/build_calle_<nombre>.py` en Blender, con las piezas de `tools/fachadas_kit.py`. Modelo: `build_calle_hidalgo.py`.
5. `python3 tools/importar_calle.py <nombre>` → `godot --import` → `place_calle.gd -- <nombre>`.
6. `validar_calle.gd -- <nombre>`, `foto_calle.gd` y arrancar el nivel. Marcar aquí.

Reglas: sin luces, marcas ficticias y sin nombres ni teléfonos de personas.

## Checkpoints

### 01 `hidalgo` — 17/12/2026
- **Referencias:** `refs/calles/01_hidalgo/` (11 vistas y `puntos.txt`).
- **Creado:** `assets/models/streets/hidalgo/` (13 edificios y `mobiliario.glb`), texturas `calles_silleria_*` y `calles_asfalto_*` (2048), materiales `calles_silleria`, `calles_suelo_asfalto` y `calles_suelo_banqueta`.
- **Nodos de `zone_01_centro.tscn`:** `Manzanas/Block_Centro_11/ArtRoot/Calle_hidalgo`, `Manzanas/Block_Centro_14/ArtRoot/Calle_hidalgo`, `Suelo/ArtRoot/Calle_hidalgo`; `material_override` en `Suelo/ArtRoot/Asfalto_*` y `Banquetas_*` de toda la zona.
- **Mallas recortadas:** `block_centro_11*` y `block_centro_14*`. Suelo y su colisión, sin tocar.
- **Comprobado:** 0 rutas rotas, 0 luces, sin huecos en la colisión, 6 recorridos sin atascos, nivel sin errores.
- **Diferencias con la realidad:** la calle real mide unos 18 m entre fachadas y la del mapa 10.6; no hay cajones de estacionamiento. Esquinas encogidas.
- **Respaldo:** `tools/la_piedad/respaldo_antes_calle_hidalgo/`.

### 02 `mariano_silva` — 17/12/2026
- **Referencias:** `refs/calles/02_mariano_silva/` (20 vistas y `puntos.txt`).
- **Creado:** `assets/models/streets/mariano_silva/` (11 edificios y `mobiliario.glb`, con 4 postes de luz, sus cables y 1 señal), `tools/build_calle_mariano_silva.py`. Sin texturas nuevas.
- **Nodos de `zone_01_centro.tscn`:** `Manzanas/Block_Centro_14/ArtRoot/Calle_mariano_silva`, `Manzanas/Block_Centro_10/ArtRoot/Calle_mariano_silva`, `Suelo/ArtRoot/Calle_mariano_silva`.
- **Mallas recortadas:** `block_centro_10*` y `block_centro_14*`. Suelo y su colisión, sin tocar.
- **Comprobado:** 0 rutas rotas, 0 luces, sin huecos en la colisión, 6 recorridos sin atascos, 6 puertas con paso libre al quitar la hoja, nivel sin errores.
- **Corregido en el kit (afecta también a `hidalgo`, reexportada y revalidada):** las rampas de las puertas llevan faldones laterales; antes su costado atascaba al jugador en las banquetas con pendiente.
- **Postes y señales:** aquí van a unos 20 cm del filo de la banqueta, que es angosta, fuera del paso de los peatones; los de `hidalgo` siguen a 48 cm. Su colisión es octogonal en las dos calles. No se probó con vehículo.
- **Encuentros:** `CasonaCostado` continúa las molduras de `CasonaDelBanco` (cota 14.301). `MuroDelPortal` termina a ras del portal sur; el predio de detrás usa `edificio_portal()`.
- **Respaldo:** `tools/la_piedad/respaldo_antes_calle_mariano_silva/`.

### 03 `pedro_chavolla` — 17/12/2026
- **Referencias:** `refs/calles/03_pedro_chavolla/` (24 vistas y `puntos.txt`).
- **Creado:** `assets/models/streets/pedro_chavolla/` (15 edificios y `mobiliario.glb`, con 4 postes de luz y 3 señales), `tools/build_calle_pedro_chavolla.py`. Sin texturas nuevas.
- **Nodos de `zone_01_centro.tscn`:** `Manzanas/Block_Centro_05/ArtRoot/Calle_pedro_chavolla`, `Manzanas/Block_Centro_11/ArtRoot/Calle_pedro_chavolla`, `Suelo/ArtRoot/Calle_pedro_chavolla`.
- **Mallas recortadas:** `block_centro_05*` y `block_centro_11*`. Suelo y su colisión, sin tocar.
- **Comprobado:** 0 rutas rotas, 0 luces, sin huecos en la colisión, 9 recorridos sin atascos, 10 puertas con paso libre al quitar la hoja (incluida la escalinata del pórtico), nivel sin errores. `hidalgo` y `mariano_silva` revalidadas. No se probó con vehículo.
- **Validador:** ahora carga las tres zonas y marca `CAE AL VACÍO`; antes daba por bueno un recorrido que caía donde el suelo es de otra zona.
- **Encuentros:** `CasonaRojaPortal` termina a ras del portal noreste; `FarmaciaCostado` sigue a `FarmaciaPlaza`.
- **Suelo de los cruces:** los de Nicolás Bravo y Guillermo Prieto son de `zone_02_cuestas`; con permiso del usuario llevan ya `calles_suelo_*` (`tools/suelo_zona.gd -- zone_02_cuestas`; respaldo en `tools/la_piedad/respaldo_antes_suelo_zona_02/`).
- **Diferencias con la realidad:** los extremos (banco y casa rosada) van algo encogidos. La acera sureste pasado Nicolás Bravo es de la zona 2 y sigue con edificios genéricos.
- **Respaldo:** `tools/la_piedad/respaldo_antes_calle_pedro_chavolla/`.

### 04 `presidencia` — 17/12/2026
- **Referencias:** `refs/calles/04_presidencia/` (24 vistas y `puntos.txt`).
- **Creado:** `assets/models/streets/presidencia/` (6 módulos), `tools/build_calle_presidencia.py`. Sin texturas nuevas ni mobiliario.
- **Nodos de `zone_01_centro.tscn`:** `Manzanas/Block_Centro_Presidencia/ArtRoot/Calle_presidencia`. En `Blockout` queda solo el volumen trasero.
- **Corredor:** se recorre entero por las dos alas, con rampas en la colisión donde se ven peldaños, y gradas hacia la plaza.
- **Comprobado:** 0 rutas rotas, 0 luces, 6 recorridos por el frente, 7 rutas por el corredor y las gradas, puertas, nivel sin errores. Las sondas de fachada no se aplican: los locales están 4 m detrás de los arcos.
- **Diferencias con la realidad:** el nombre del archivo, tesorería y demás letreros son genéricos. El anexo bajo de la esquina oriente va en el lote 05.
- **Respaldo (lotes 04 a 18):** `tools/la_piedad/respaldo_antes_lotes_04_18/`.

### 05 `aquiles_serdan` — 17/12/2026
- **Referencias:** `refs/calles/05_aquiles_serdan/` (36 vistas y `puntos.txt`).
- **Creado:** `assets/models/streets/aquiles_serdan/` (23 edificios), `tools/build_calle_aquiles_serdan.py` y `tools/fachadas_tipos.py` (generador de fachadas por ficha y clase `Portal`, que ahora usa también `presidencia`).
- **Nodos de `zone_01_centro.tscn`:** `Manzanas/Block_Centro_04/ArtRoot/Calle_aquiles_serdan` (11) y `Manzanas/Block_Centro_03/ArtRoot/Calle_aquiles_serdan` (12).
- **Portales que se recorren:** PortalGarcia, EdificioRosa y PortalBalaustrada (esquina con Morelos), comunicados entre sí.
- **Comprobado:** 0 rutas rotas, 0 luces, 7540 sondas (las 7 señaladas al final de PiedraPuertasVerdes son las gradas laterales del portal), 9/9 recorridos, 48/48 puertas, rutas por los portales, nivel sin errores. No se ha probado con un vehículo: es andador.
- **Diferencias con la realidad:** los puestos ambulantes no se han modelado. El quiebro de la plazuela (ZapateriaEsquina) es el del mapa. El frente de la manzana a la plazuela va en el lote 17.

### 06 `morelos` — 17/12/2026
- **Referencias:** `refs/calles/06_morelos/` (26 vistas y `puntos.txt`).
- **Creado:** `assets/models/streets/morelos/` (28 edificios) y `tools/build_calle_morelos.py`. Sin texturas nuevas ni mobiliario.
- **Nodos de `zone_01_centro.tscn`:** `Calle_morelos` en los `ArtRoot` de `Block_Centro_03` (14) y `Block_Centro_05` (14).
- **Comprobado:** 0 rutas rotas, 0 luces, 7488 sondas sin problema, 6/6 recorridos, 41/41 puertas, nivel sin errores. Es andador: no probado con vehículo.
- **Diferencias con la realidad:** `CasaArena` (u 30.4–36.4) no sale en ninguna foto y es inventada; tampoco se modelan los puestos ambulantes.

### 07 `25_de_julio` — 17/12/2026
- **Referencias:** `refs/calles/07_25_de_julio/` (48 vistas y `puntos.txt`).
- **Creado:** `assets/models/streets/25_de_julio/` (19 edificios y mobiliario) y `tools/build_calle_25_de_julio.py`.
- **Nodos de `zone_01_centro.tscn`:** `Calle_25_de_julio` en los `ArtRoot` de `Block_Centro_04` (7), `Block_Centro_02` (8) y `Block_Centro_07` (4), y `Suelo/ArtRoot/Calle_25_de_julio` (guarnición y señales).
- **Presidencia:** el volumen genérico que cortaba la banqueta y parte de la calle junto al Palacio ya no existe. Por eso, **después de este lote hay que repetir `place_calle.gd -- presidencia`**.
- **Comprobado:** 0 rutas rotas, 0 luces, 7932 sondas sin problema, todos los recorridos, 33/33 puertas, nivel sin errores. No probado con un vehículo en marcha.
- **Queda para el lote 17:** mercado y resto de los frentes a la plazuela. El costado del Santuario y la escuela ya estaban hechos.

### 08 `benito_juarez` — 17/12/2026
- **Referencias:** `refs/calles/08_benito_juarez/` (42 vistas y `puntos.txt`).
- **Creado:** `assets/models/streets/benito_juarez/` (22 edificios y mobiliario) y `tools/build_calle_benito_juarez.py`.
- **Nodos de `zone_01_centro.tscn`:** `Calle_benito_juarez` en los `ArtRoot` de `Block_Centro_10` (7), `Block_Centro_13` (7) y `Block_Centro_12` (8), y `Suelo/ArtRoot/Calle_benito_juarez` (guarnición, 4 señales y 3 postes de madera sin luz).
- **Herramienta corregida:** `place_calle.gd` vacía `block_*_detalles.res` cuando la manzana se queda sin detalles genéricos (antes se veían puertas planas de la versión anterior; pasaba en B10).
- **Comprobado:** 0 rutas rotas, 0 luces, 8816 sondas sin problema, 9/9 recorridos, 40/40 puertas, señales y postes a 0.72 m o más de la red peatonal, nivel sin errores. No probado con un vehículo en marcha.
- **Sin tocar:** el costado del Santuario (ya modelado) y CasonaDePiedra (lote 02).

### 09 `melchor_ocampo_sur` — 17/12/2026
- **Referencias:** `refs/calles/09_melchor_ocampo_sur/` (26 vistas y `puntos.txt`; las de a06 a a12 quedan al sur del límite del mapa y no se usan).
- **Creado:** `assets/models/streets/melchor_ocampo_sur/` (9 edificios y mobiliario) y `tools/build_calle_melchor_ocampo_sur.py`.
- **Nodos de `zone_01_centro.tscn`:** `Calle_melchor_ocampo_sur` en los `ArtRoot` de `Block_Centro_13` (4) y `Block_Centro_12` (5), y `Suelo/ArtRoot/Calle_melchor_ocampo_sur` (guarnición, 3 señales y 3 postes de madera sin luz).
- **Comprobado:** 0 rutas rotas, 0 luces, sondas sin problema, todos los recorridos a pie, 20/20 puertas, nivel sin errores. No probado con un vehículo en marcha.
- **Detalle:** la trasera de `Estacionamiento` se sale 10.6 m² de la huella de la manzana, del lado del límite sur del mapa.

### 10 `riva_palacio` — 17/12/2026
- **Referencias:** `refs/calles/10_riva_palacio/` (28 vistas y `puntos.txt`; de a05 en adelante son manzanas de la zona 2 y no se usan).
- **Creado:** `assets/models/streets/riva_palacio/` (6 edificios y mobiliario) y `tools/build_calle_riva_palacio.py`.
- **Nodos de `zone_01_centro.tscn`:** `Calle_riva_palacio` en los `ArtRoot` de `Block_Centro_11` (2) y `Block_Centro_17` (4), y `Suelo/ArtRoot/Calle_riva_palacio` (guarnición, 2 señales y 2 postes sin luz).
- **Comprobado:** 0 rutas rotas, 0 luces, 3104 sondas (18 señaladas: umbral alto de `CasaPuertaTurquesa` y arranque de la esquina redondeada, sin hueco real), todos los recorridos, 7/7 puertas, nivel sin errores. No probado con un vehículo en marcha.
- **Pendiente (zona 2):** Riva Palacio al oriente de Nicolás Bravo tiene fotos (a06 a a13) pero pertenece a `zone_02_cuestas.tscn`, que no se toca.

### 11 `hidalgo_2` — 17/12/2026
- **Referencias:** `refs/calles/11_hidalgo_2/` (62 vistas y `puntos.txt`; de a19 en adelante quedan al sur del límite del mapa).
- **Creado:** `assets/models/streets/hidalgo_2/` (35 edificios y mobiliario) y `tools/build_calle_hidalgo_2.py`.
- **Nodos de `zone_01_centro.tscn`:** `Calle_hidalgo_2` en los `ArtRoot` de `Block_Centro_17` (10), `Block_Centro_16` (12), `Block_Centro_19` (7) y `Block_Centro_20` (6), y `Suelo/ArtRoot/Calle_hidalgo_2` (guarnición, 7 señales y 5 postes sin luz).
- **Comprobado:** 0 rutas rotas, 0 luces, 14096 sondas (51 señaladas, todas el umbral alto de `RojaCantera`), todos los recorridos, 67/68 puertas, nivel sin errores. No probado con un vehículo en marcha.
- **Detalle:** en la puerta central de `CasaOcre` el cuerpo de prueba se engancha en una arista de la banqueta si entra justo por el centro; a los lados pasa.
- **Adelantado:** el tramo de Hidalgo al sur de Zaragoza (B19 y B20) se hizo en este lote.

### 12 `nicolas_bravo` — 17/12/2026
- **Referencias:** `refs/calles/12_nicolas_bravo/` (54 vistas y `puntos.txt`; las `_izq` son manzanas de la zona 2 y no se usan).
- **Creado:** `assets/models/streets/nicolas_bravo/` (23 edificios y mobiliario) y `tools/build_calle_nicolas_bravo.py`. Retocado `CineEsquina` de `riva_palacio` (guardapolvo rojo hacia Nicolás Bravo).
- **Nodos de `zone_01_centro.tscn`:** `Calle_nicolas_bravo` en los `ArtRoot` de `Block_Centro_11` (4), `Block_Centro_17` (13) y `Block_Centro_19` (6), y `Suelo/ArtRoot/Calle_nicolas_bravo` (guarnición, 4 señales y 4 postes sin luz).
- **Comprobado:** 0 rutas rotas, 0 luces, 10052 sondas (112 señaladas, todas el umbral alto del portón de `EsquinaBeige`), todos los recorridos, 35/35 puertas, nivel sin errores. No probado con un vehículo en marcha.
- **Inventado:** `CasaOcreZaragoza` y el costado de `ModernaGris` sobre Zaragoza solo se ven de lejos en las fotos.
- **Pendiente (zona 2):** la acera oriente de Nicolás Bravo tiene fotos pero está en `zone_02_cuestas.tscn`.

### 13 `guillermo_prieto` — 17/12/2026
- **Referencias:** `refs/calles/13_guillermo_prieto/` (22 vistas y `puntos.txt`).
- **Creado:** `assets/models/streets/guillermo_prieto/` (24 edificios y mobiliario) y `tools/build_calle_guillermo_prieto.py`. Piezas nuevas comunes en `fachadas_tipos.py`: `Tejas`, `RejaAlta`, `Grafos`, `Fronton`, `Balaustrada`, `Ondas`, `Celosia`.
- **Nodos de `zone_01_centro.tscn`:** `Calle_guillermo_prieto` en los `ArtRoot` de `Block_Centro_05` (10) y `Block_Centro_06` (14), y `Suelo/ArtRoot/Calle_guillermo_prieto` (guarnición, 3 señales y 3 postes sin luz).
- **Comprobado:** 0 rutas rotas, 0 luces, sondas sin problema, todos los recorridos, 42/42 puertas, nivel sin errores. No probado con un vehículo en marcha.
- **Diferencias con la realidad:** el estacionamiento es una barda con portón y malla (no se ve el patio); los puestos ambulantes no se modelan. `CasaCenefaAzul`, `EdificioGrisPaso` y `CasaTejadilloVieja` son inventadas: ninguna foto las muestra de frente.

### 14 `20_de_noviembre` — 17/12/2026
- **Referencias:** `refs/calles/14_20_de_noviembre/` (61 vistas y `puntos.txt`).
- **Creado:** `assets/models/streets/20_de_noviembre/` (33 edificios y mobiliario) y `tools/build_calle_20_de_noviembre.py`.
- **Nodos de `zone_01_centro.tscn`:** `Calle_20_de_noviembre` en los `ArtRoot` de `Block_Centro_14` (7), `Block_Centro_15` (14), `Block_Centro_16` (9) y `Block_Centro_18` (3), y `Suelo/ArtRoot/Calle_20_de_noviembre`.
- **Comprobado:** 0 rutas rotas, 0 luces, 13600 sondas (18 por el umbral alto del portal de `CoralArcos`), todos los recorridos, 50/50 puertas, nivel sin errores. No probado con un vehículo en marcha.
- **Diferencias con la realidad:** `CasaJardinRosa` va a ras de banqueta (la real tiene jardín delante); la academia no tiene el retranqueo con escalones; el lote de lámina lleva una puerta. Las fotos no muestran de frente `CasaCafeFarol`, `CasaNaranjaBalcon`, `LocalesPeatonal`, `AnexoBanco` ni `AcademiaCostado` (Hidalgo peatonal): alturas y colores de la foto en escorzo, vanos inventados.

### 15 `16_de_septiembre` — 17/12/2026
- **Referencias:** `refs/calles/15_16_de_septiembre/` (54 vistas y `puntos.txt`; la serie `a` es Manuel Doblado).
- **Creado:** `assets/models/streets/16_de_septiembre/` (26 edificios y mobiliario) y `tools/build_calle_16_de_septiembre.py`. La paleta y las piezas de los lotes 13 y 14 (`Arquivolta`, `Azulejo`, `Lamina`, `Seto`, `Malla_`, `Visera`…) pasaron a `fachadas_tipos.py`.
- **Nodos de `zone_01_centro.tscn`:** `Calle_16_de_septiembre` en los `ArtRoot` de `Block_Centro_15` (7), `Block_Centro_18` (12) y `Block_Centro_20` (7), y `Suelo/ArtRoot/Calle_16_de_septiembre`.
- **Comprobado:** 0 rutas rotas, 0 luces, 9392 sondas (1 de umbral), todos los recorridos, 34/34 puertas, nivel sin errores. No probado con un vehículo en marcha.
- **Diferencias con la realidad:** la acera oriente de 16 de Septiembre va comprimida al 88 % para caber en el mapa; las dos entradas del estacionamiento son portones, no se cruza la manzana.

### 16 `justo_mendoza` — 17/12/2026
- **Referencias:** `refs/calles/16_justo_mendoza/` (la serie `a` es el callejón, con fotos de 2010 y 2024; la `b`, Mariano Silva).
- **Creado:** `assets/models/streets/justo_mendoza/` (6 edificios y mobiliario) y `tools/build_calle_justo_mendoza.py`. `validar_calle.gd` lista ahora todas las sondas con problema.
- **Nodos de `zone_01_centro.tscn`:** `Calle_justo_mendoza` en los `ArtRoot` de `Block_Centro_13` (4) y `Block_Centro_15` (2), y `Suelo/ArtRoot/Calle_justo_mendoza`.
- **Alcance:** el callejón Justo Mendoza queda entero fuera de `LimitesDelMapa` y su acera sur no existe en el mapa. Solo se viste lo que se ve desde dentro: Mariano Silva hasta la esquina. Si algún día se amplía el límite, las fotos de la serie `a` ya están.
- **Comprobado:** 0 rutas rotas, 0 luces, 4/4 puertas, nivel sin errores. Las sondas con aviso son umbrales (`CoralCochera`) y la primera parte de `CasaBlancaCantera`, girada 2.8° respecto a su frente. No probado con un vehículo en marcha.

### 17 `boulevard` — 17/12/2026
- **Referencias:** `refs/calles/17_boulevard/` (52 vistas; la serie `b` es la Plazuela Cabadas).
- **Creado:** `assets/models/streets/boulevard/` (39 edificios y mobiliario) y `tools/build_calle_boulevard.py`.
- **Nodos de `zone_01_centro.tscn`:** `Calle_boulevard` en los `ArtRoot` de `Block_Centro_06` (13), `Block_Centro_03` (17), `Block_Centro_01` (7) y `Block_Centro_02` (el mercado), y `Suelo/ArtRoot/Calle_boulevard`.
- **Comprobado:** 0 rutas rotas, 0 luces, 16288 sondas sin problema, todos los recorridos, 81 puertas, nivel sin errores. No probado con un vehículo en marcha.
- **Diferencias con la realidad:** la acera de B03 al boulevard solo se ve tras los árboles del camellón: `ToldoAzulBoulevard` … `PlasticosBlanco` son inventadas, salvo `ModaTelas` y la cremería de la esquina. El mercado (B02) y el frente de B01 al boulevard quedan fuera de `LimitesDelMapa`: se ven, pero no se puede llegar a ellos.

### 18 `madero` — 17/12/2026
- **Referencias:** `refs/calles/18_madero/` (61 vistas; la serie `b` es Mariano Jiménez).
- **Creado:** `assets/models/streets/madero/` (23 edificios y mobiliario) y `tools/build_calle_madero.py`.
- **Nodos de `zone_01_centro.tscn`:** `Calle_madero` en los `ArtRoot` de `Block_Centro_12` (7), `Block_Centro_09` (6), `Block_Centro_07` (4) y `Block_Centro_02` (6), y `Suelo/ArtRoot/Calle_madero`.
- **Comprobado:** 0 rutas rotas, 0 luces, 8172 sondas sin problema, los 12 recorridos, 36 puertas, nivel sin errores. No probado con un vehículo en marcha.
- **Alcance:** las dos calles salen de `LimitesDelMapa` a los 13–15 m: lo demás es el fondo que se ve desde la plaza y el jardín. Mariano Jiménez va comprimida al 90 %.

## Para revisar (lotes 13 a 18)

- Ningún lote se ha probado con un vehículo en marcha: solo a pie, con sondas y con recorridos de cápsula.
- Fuera de `LimitesDelMapa` (se ven, pero no se puede entrar): el callejón Justo Mendoza (sin vestir), casi todo Madero y Mariano Jiménez, el mercado y el frente de B01 al boulevard.
- Inventadas por falta de foto de frente: tramo de B03 al boulevard, el costado peatonal de Hidalgo, `CasaCenefaAzul`, `EdificioGrisPaso` y `CasaTejadilloVieja`.
- `Caramelos` (benito_juarez) se reconstruyó con la marca ficticia «Banco Lerma».
- Las luces siguen sin colocar: las farolas son solo geometría.

## Correcciones del 17/12/2026 (toldos y Palacio)

- **Toldos sin cara de abajo:** `calles_kit.toldo()` y el toldo de `plaza_1` dibujaban el envés con los mismos vértices que el haz y se perdía al soldar la malla. Ahora usan `Malla.doble(..., enves=color)` (envés 1.5 mm detrás, más oscuro). Reconstruidas todas las calles con toldos.
- **Palacio Municipal:** `Portal.arqueria(..., cierre=)` quita la cara del pilar de esquina que coincidía con el muro de `costado()` (z-fighting en `PalacioPoniente` y `PalacioOriente`); ese tramo del costado es ahora de cantera. `Portal.bajos()` cierra el costado de las gradas en los extremos sin `faldon` (antes se veían huecas; también afecta a `PortalGarcia` y `EdificioRosa`).
- Al reconstruir, `aquiles_serdan` y `morelos` recogieron además el corte de los muros a 0.45 m que el kit añadió después de esos lotes (misma superficie, más triángulos).
- **Respaldo:** `tools/la_piedad/respaldo_antes_toldos_y_palacio/` (todos los `.glb` de calles y los scripts tocados).

## Cierre tras tocar calles o manzanas (dic. 2026)

1. `tools/resolver_zfighting.gd`, 2. `tools/acabar_genericos.gd`, 3. `tools/fusionar_lejanas.gd`, 4. `python3 tools/sanear_zonas.py`.
Los rótulos salen de `tools/rotulos_kit.py` y el desgaste de `muro_comun.gdshaderinc`; detalles en `CLAUDE.md`.

## Mercado municipal (19/12/2026)

- `MercadoArcada` rehecho según la foto del playtest: portal abierto de 12 arcos con columnas de cantera rosa, portada central con frontón, escudo y copas, muro interior encalado con guardapolvo azul y el rótulo «MERCADO MPAL. Gral. Gildardo Magaña» (nombre real del edificio). Receta `mercado()` en `tools/build_calle_boulevard.py`. Sigue fuera de `LimitesDelMapa`.
- Inventado: el número de arcos por lado y lo que queda fuera del encuadre de la foto.
