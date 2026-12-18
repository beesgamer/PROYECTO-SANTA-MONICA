# Sustituir el blockout de Santa Mónica por modelos de Blender

El mapa es la planta real de La Piedad a escala 1:1 (1 unidad = 1 m), orientada al norte:
**X = este, -Z = norte**. El Centro queda al sur (+Z) y el Río Lerma al norte (-Z). En tus
capturas de Google Earth el sur está arriba; por eso se ven giradas 180°.

- Origen (0, 0, 0): 20.3410° N, 102.0204° O. **Y = 0 es el agua del Lerma (1668.5 m s. n. m.)**.
- Tu polígono, en (X, Z): (13.6, 235.0) · (-288.8, 35.7) · (-264.8, -219.5) · (-213.2, -280.1) · (257.8, -163.3) · (351.3, 32.4).

**No vuelvas a ejecutar `tools/build_santa_monica.gd` cuando empieces a poner modelos:
sobrescribe las escenas.**

## Empieza por la referencia

Las manzanas son irregulares: no las modeles desde una tabla. En
`tools/la_piedad/referencia_blender/` hay un `.glb` por contenedor (`Block_….glb`,
`PuenteCabadas.glb`…) con el volumen exacto y **el origen ya en su sitio**. Impórtalo en
Blender (*File > Import > glTF*), modela encima sin moverlo y bórralo antes de exportar.

## Reglas de exportación

1. Aplica escala y rotación (`Ctrl+A`) y exporta en `.glb` con *+Y Up*.
2. El origen es el (0, 0, 0) del contenedor. En altura es el nivel de la **banqueta** en ese
   punto; como las calles tienen pendiente, el resto de la manzana queda más arriba o abajo.
3. Un punto de Godot `(x, y, z)` es `(x, -z, y)` en Blender: el norte es **+Y en Blender**.
4. Guarda los `.glb` en `res://assets/models/world/`.
5. Reutiliza los 5 materiales de `res://assets/materials/world/` o un atlas: cada material
   distinto por manzana es un draw call más.

### Colocar un modelo

1. Abre la zona (`world/santa_monica/zone_0X_….tscn`) y busca `Manzanas/<contenedor>`.
2. Borra `Blockout` y `Detalles` de su `ArtRoot` y arrastra el `.glb` dentro, en (0, 0, 0).
3. No muevas ni borres `ArtRoot`, `Collision` ni nada de `Suelo`.
4. En las mallas de detalle pon `Visibility Range > End` = 110 m.

### Colisiones

`Collision` ya tiene la forma del blockout. Si respetas el volumen, no necesitas más. Si lo
cambias, borra los hijos de `Collision` y usa estos sufijos en el nombre del objeto:

| Sufijo | Qué hace Godot al importar | Cuándo usarlo |
|---|---|---|
| `-colonly` | Solo colisión (malla cóncava), no se dibuja | Lo recomendado: una versión simplificada |
| `-col` | Se dibuja y además es su propia colisión | Piezas de muy pocos polígonos |
| `-convcolonly` | Solo colisión, convexa | Columnas, jardineras, postes |

No dejes a la vez la colisión del blockout y una importada.

**Escaleras:** modela los escalones, pero haz la colisión como una rampa lisa (`-colonly`) de
menos de 45°. El jugador no sube escalones; en el blockout esa rampa es `Collision/Rampas`.

### Escala de referencia

Personas de 1.72 m de alto y unos 0.48 m de ancho. Pisos de 4.0 m, puertas de 2.8 m y arcos de
portal de 3.5 m de claro en altura.

## Calles

| Tipo | Calzada | Banqueta por lado |
|---|---|---|
| Blvd. Lázaro Cárdenas (dos cuerpos con camellón arbolado) | 8.4 m cada cuerpo | 2.4 m |
| Av. Padre Hidalgo | 8.4 m | 2.4 m |
| Madero, Juárez, Hidalgo, 25 de Julio, P. Chavolla, 20 de Noviembre | 7.2 m | 1.7 m |
| Zaragoza, Riva Palacio, Bravo, Cuauhtémoc, Margen del Río… | 6.4 m | 1.5 m |
| Accesos al Puente Cabadas | 5.6 m | 1.6 m |
| Peatonales (Morelos, Aquiles Serdán, M. Jiménez, G. Prieto) | 8.0 m a nivel de banqueta | — |

- Los anchos son por tipo de calle, estimados con las huellas de edificios; no están medidos calle por calle.
- Banqueta: **0.14 m** de alto, con bisel de **0.45 m** (17°) en todo el borde. El radio
  mínimo de las esquinas es de 3 m.

## Relieve

La altura sigue el terreno real, suavizado: 14 m en la plaza, unos 15.6 m en Zaragoza y Madero,
6–9 m en el boulevard y 2–5 m en la ribera norte. **Ya no hay una cuesta única de 4.5°**: cada
calle tiene su pendiente. No hay escalones entre calles ni entre zonas.

## Manzanas

Origen a nivel de banqueta. "Caja" es el rectángulo que encierra la manzana.

### Zona 1: Centro

| Contenedor | Origen en Godot | Caja X × Z (m) | Área (m²) | Predios | Calles que lo rodean |
|---|---|---|---|---|---|
| `Block_Centro_01` | (-302.46, 7.17, -211.73) | 68.2 × 83.0 | 2932 | 13 | Plazuela Cabadas, Aquiles Serdán, 25 de Julio, Blvd. Lázaro Cárdenas |
| `Block_Centro_02` | (-314.26, 9.98, -114.74) | 70.9 × 148.0 | 6770 | 45 | Aquiles Serdán, 25 de Julio, Mariano Jiménez |
| `Block_Centro_03` | (-195.54, 9.92, -128.87) | 170.8 × 150.9 | 12107 | 57 | Aquiles Serdán, Morelos, 25 de Julio, Plazuela Cabadas, Blvd. Lázaro Cárdenas |
| `Block_Centro_04` | (-242.77, 11.44, -72.76) | 80.3 × 103.0 | 4523 | 20 | Aquiles Serdán, 25 de Julio, Mariano Jiménez |
| `Block_Centro_05` | (-100.89, 11.55, -34.82) | 146.6 × 146.9 | 11327 | 47 | Aquiles Serdán, Guillermo Prieto, Morelos, Nicolás Bravo, Pedro Chavolla Eje Norte |
| `Block_Centro_06` | (-26.29, 9.37, -67.30) | 99.8 × 76.2 | 3123 | 12 | Guillermo Prieto, Pedro Chavolla Eje Norte, Blvd. Lázaro Cárdenas |
| `Block_Centro_07` | (-323.21, 13.15, -12.99) | 64.2 × 80.8 | 4175 | 21 | 25 de Julio, Av. Benito Juárez, Mariano Jiménez |
| `Block_Centro_08` | (-246.12, 15.11, 29.52) | 82.0 × 76.3 | 3720 | 3 | Melchor Ocampo, Av. Benito Juárez, 25 de Julio, Mariano Jiménez, Av. Francisco I. Madero |
| `Block_Centro_09` | (-332.25, 15.63, 57.05) | 60.6 × 66.1 | 2620 | 17 | Av. Francisco I. Madero, Av. Benito Juárez, 25 de Julio |
| `Block_Centro_10` | (-166.52, 15.32, 69.48) | 108.7 × 104.3 | 6620 | 34 | Melchor Ocampo, Mariano Jiménez, Mariano Silva y Aceves, Av. Benito Juárez |
| `Block_Centro_11` | (-57.45, 13.40, 60.98) | 78.4 × 84.4 | 3618 | 11 | Nicolás Bravo, Riva Palacio, Mariano Silva y Aceves, Aquiles Serdán, Av. Miguel Hidalgo |
| `Block_Centro_12` | (-269.33, 17.37, 98.07) | 80.5 × 96.5 | 4398 | 17 | Melchor Ocampo, Av. Benito Juárez, Av. Francisco I. Madero |
| `Block_Centro_13` | (-193.29, 17.65, 140.10) | 84.3 × 97.8 | 4827 | 28 | Mariano Silva y Aceves, Justo Mendoza, Melchor Ocampo, Av. Benito Juárez |
| `Block_Centro_14` | (-97.43, 14.90, 112.61) | 65.7 × 78.8 | 2906 | 10 | Mariano Silva y Aceves, Av. Miguel Hidalgo, Av. 20 de Noviembre, Riva Palacio, Av. Benito Juárez |
| `Block_Centro_15` | (-87.47, 16.70, 196.89) | 139.0 × 111.9 | 6406 | 29 | Justo Mendoza, Mariano Silva y Aceves, Manuel Doblado, Av. 20 de Noviembre |
| `Block_Centro_16` | (-40.48, 15.37, 167.52) | 101.9 × 95.5 | 3384 | 18 | Av. 20 de Noviembre, Av. Miguel Hidalgo, Manuel Doblado |
| `Block_Centro_17` | (13.26, 13.85, 151.75) | 120.7 × 139.0 | 6956 | 23 | Nicolás Bravo, Mariano Escobedo, Agustín Melgar, Riva Palacio, Zaragoza |
| `Block_Centro_18` | (-20.14, 17.11, 250.87) | 70.9 × 56.9 | 1535 | 17 | Manuel Doblado, Justo Mendoza, 16 de Septiembre, Av. 20 de Noviembre |
| `Block_Centro_19` | (77.51, 13.88, 240.96) | 78.8 × 75.7 | 3259 | 16 | Nicolás Bravo, Zaragoza, Av. Miguel Hidalgo, 16 de Septiembre |
| `Block_Centro_20` | (17.22, 15.79, 280.20) | 96.8 × 73.9 | 3618 | 19 | 16 de Septiembre, Av. Miguel Hidalgo, Av. 20 de Noviembre |

Monumentos (contenedores propios):

| Contenedor | Origen en Godot | Notas |
|---|---|---|
| `Block_Centro_Santuario` | (-252.00, 15.46, 38.00) | Planta real. Incluye el atrio arbolado (piso a Y = 15.2) y su escalinata: peldaño 0.16 × 0.32 m. Cúpula de 23 m; las alturas son estimadas |
| `Block_Centro_PlazaPrincipal` | (-165.00, 13.41, -2.00) | Jardín triangular, seto de laureles, quiosco de Ø 13.2 m y 4 fuentes |
| `Block_Centro_Presidencia` | (-230.00, 12.47, -40.00) | Planta real, 2 pisos con portal |
| `Block_Centro_Escuela` | (-260.33, 14.22, 9.90) | Primaria José María Cavadas |
| `Block_Centro_Teatro` | (-261.19, 12.67, -27.56) | Teatro del Pueblo: foro abierto de 10.7 × 6.8 m, escenario a 2.1 m, 3.9 m de alto libre, escalera de 1.3 m en cada costado |

### Zona 2: Cuestas

| Contenedor | Origen en Godot | Caja X × Z (m) | Área (m²) | Predios | Calles que lo rodean |
|---|---|---|---|---|---|
| `Block_Cuestas_01` | (128.82, 7.43, -67.38) | 123.5 × 95.1 | 6388 | 36 | Riva Palacio, Cuauhtémoc, Eje José María Cavadas, Blvd. Lázaro Cárdenas |
| `Block_Cuestas_02` | (20.81, 10.67, -1.30) | 133.5 × 129.6 | 9136 | 48 | Eje José María Cavadas, Nicolás Bravo, Riva Palacio, Pedro Chavolla Eje Norte, Guillermo Prieto |
| `Block_Cuestas_03` | (208.36, 7.17, 14.56) | 121.7 × 190.5 | 12267 | 75 | Privada de Zaragoza, Riva Palacio, Cuauhtémoc, Zaragoza, Blvd. Lázaro Cárdenas |
| `Block_Cuestas_04` | (62.85, 10.41, 65.56) | 117.1 × 89.9 | 6484 | 36 | Eje José María Cavadas, Agustín Melgar, Riva Palacio, Nicolás Bravo |
| `Block_Cuestas_05` | (143.66, 8.36, 59.98) | 94.4 × 173.5 | 8328 | 57 | Eje José María Cavadas, Mariano Escobedo, Zaragoza, Riva Palacio, Cuauhtémoc |
| `Block_Cuestas_06` | (74.84, 11.37, 126.89) | 96.4 × 51.9 | 3065 | 25 | Nicolás Bravo, Mariano Escobedo, Agustín Melgar, Eje José María Cavadas |
| `Block_Cuestas_07` | (251.08, 7.62, 117.36) | 90.4 × 75.2 | 3861 | 31 | Cuautla, Zaragoza, Cuauhtémoc, Privada de Zaragoza, Blvd. Lázaro Cárdenas |
| `Block_Cuestas_08` | (106.45, 11.38, 159.69) | 67.1 × 55.3 | 1727 | 4 | Zaragoza, Mariano Escobedo, Eje José María Cavadas, Nicolás Bravo |
| `Block_Cuestas_09` | (128.62, 12.12, 206.11) | 67.7 × 80.1 | 3138 | 19 | Zaragoza, Nicolás Bravo, Eje José María Cavadas |
| `Block_Cuestas_10` | (182.45, 10.02, 175.60) | 61.4 × 90.9 | 3423 | 20 | Cuauhtémoc, Eje José María Cavadas, Zaragoza, Cuautla |

### Zona 3: Ribera

| Contenedor | Origen en Godot | Caja X × Z (m) | Área (m²) | Predios | Calles que lo rodean |
|---|---|---|---|---|---|
| `Block_Ribera_01` | (-136.18, 2.72, -359.94) | 174.7 × 132.0 | 11720 | 65 | Privada Abasolo, Querétaro, Prolongación Abasolo, Margen del Río Lerma, Abasolo |
| `Block_Ribera_02` | (0.56, 5.75, -365.37) | 135.5 × 97.8 | 7241 | 32 | Prolongación Abasolo, Abasolo, Cueramaro, Av. Padre Hidalgo, Av. Cuatro Milpas |
| `Block_Ribera_03` | (-39.79, 3.83, -299.59) | 172.7 × 92.8 | 10063 | 57 | Margen del Río Lerma, Prolongación Abasolo, Abasolo, Av. Padre Hidalgo, Privada Abasolo |
| `Block_Ribera_04` | (105.19, 5.30, -284.62) | 96.5 × 76.9 | 5692 | 23 | Silao, Margen del Río Lerma, Av. Cuatro Milpas, Av. Padre Hidalgo |
| `Block_Ribera_05` | (-267.05, 6.05, -257.51) | 80.0 × 55.4 | 1907 | 5 | Blvd. Lázaro Cárdenas |
| `Block_Ribera_06` | (45.11, 4.39, -261.96) | 13.8 × 15.9 | 158 | 1 | Margen del Río Lerma, Av. Padre Hidalgo |
| `Block_Ribera_07` | (205.65, 4.26, -262.44) | 121.9 × 74.0 | 5686 | 28 | Silao, Margen del Río Lerma, Yuriria, Av. Cuatro Milpas |
| `Block_Ribera_08` | (-137.89, 6.78, -196.14) | 207.2 × 105.2 | 8047 | 12 | Av. Padre Hidalgo, Blvd. Lázaro Cárdenas |
| `Block_Ribera_09` | (-4.37, 8.04, -147.00) | 103.2 × 98.8 | 6745 | 7 | Av. Pedro Chavolla Eje Norte, Blvd. Lázaro Cárdenas, Av. Padre Hidalgo |
| `Block_Ribera_10` | (273.14, 3.00, -65.72) | 292.2 × 243.7 | 18773 | 31 | Av. Pedro Chavolla Eje Norte, Zaragoza, Blvd. Lázaro Cárdenas, Eje José María Cavadas, Pedro Chavolla Eje Norte |
| `Block_Ribera_11` | (373.47, 2.50, -99.82) | 202.7 × 349.1 | 21440 | 121 | Margen del Río Lerma, Yuriria, Av. Cuatro Milpas |
| `Block_Ribera_12` | (331.65, 4.51, 87.11) | 50.8 × 82.7 | 2359 | 2 | Zaragoza, Blvd. Lázaro Cárdenas |

## Portales de la Plaza Principal

Kit en `assets/models/architecture/`, generado por `tools/build_portales_kit.py` (Blender) y colocado
por `tools/place_portales.gd` en `Block_Centro_05` y `Block_Centro_10` (`ArtRoot/Portales`).

| Pieza | Planta X × Z (m) | Triángulos (cerca / lejos) |
|---|---|---|
| `portal_modulo_tramo`, `portal_modulo_tramo_cortina` | 3.0 × 3.7 | 968 / 342 |
| `portal_modulo_esquina` (arcos a -Z y +X), `portal_modulo_esquina_espejo` (a -Z y -X) | 3.7 × 3.7 | 1473 / 627 |

- Origen en el centro de la planta, a nivel de banqueta; frente hacia -Z. Piso del portal a +0.18 m,
  arranque del arco a 2.25 m y clave a 3.5 m sobre ese piso, terraza a 4.15 m y remate a 8.4 m.
- El corredor está dentro del predio: el blockout de esos bloques ya viene recortado 4.05 m desde
  `preparar_mapa.py` (`PORTALES`). Sus `.glb` de `referencia_blender/` son anteriores al recorte.
- Un solo material, `assets/materials/architecture/portales_atlas.tres`; el color por vértice tiñe los
  muros y lleva la sombra del corredor. El LOD es la malla `…Lejos` (45–190 m): no activar los LOD
  automáticos del `.import`, deforman la herrería.
- Las medidas se repiten en `build_portales_kit.py` y `preparar_mapa.py`: cambiarlas en los dos.

## Plaza Principal y Santuario

`tools/build_plaza_santuario_kit.py` (Blender) genera los `.glb` y el atlas `plaza_*.png` (2048 px, un solo material:
`assets/materials/architecture/plaza_atlas.tres`). Plantas y sitios salen de `tools/la_piedad/datos/plaza.json`, que escribe
`preparar_mapa.py` (`hacer_plaza()`). `tools/place_plaza.gd` lo coloca en la zona 1 y se puede repetir.

| Archivo | Triángulos cerca / lejos | Cambio de versión |
| --- | --- | --- |
| `santuario_la_piedad.glb` (incluye atrio y escalinata) | 40 207 / 13 148 | 80 m |
| `plaza_kiosco_fuente.glb` | 10 086 / 3 132 | 40 m |
| `plaza_jardin.glb` (seto, troncos, prados) | 7 967 / 3 122 | 80 m |
| `plaza_fuentes_garza.glb`, `plaza_fuentes_bicentenario.glb` | 1 818 / 967, 908 / 570 | 35 y 40 m |
| `plaza_mobiliario_kit.glb` (banca, farola, jardinera, laurel, árbol A y B, palmera, rosal) | 184 a 1 898 por pieza | `RANGES` en `place_plaza.gd` |
| `abarrotes_interior.glb` | 2 472 | se oculta a 45 m |

- **Sin luces exteriores.** Cada farol deja un `Marker3D` a la altura del vidrio en `Block_Centro_PlazaPrincipal/ArtRoot/PuntosDeLuz`.
- El mobiliario y los árboles van en `MultiMeshInstance3D`, un par cerca/lejos por tipo y celda de 36 m. `place_plaza.gd`
  reescribe esos nodos: los cambios a mano en `Mobiliario` y `Arbolado` se pierden al volver a ejecutarlo.
- En modo headless los MultiMesh solo conservan sus transformadas si se escribe `buffer` entero.
- La copia de la colisión de cada mueble está en `Block_Centro_PlazaPrincipal/Collision`; la de los `.glb` grandes va dentro (`-colonly`).
- **Abarrotes** es el tramo 14 de la fila Sur (`TRAMO_TIENDA` en `preparar_mapa.py`, módulo `portal_modulo_tramo_tienda.glb`).

## Río Lerma

Cauce de unos 20 m de ancho (es lo que mide en la foto satelital), superficie en Y = 0 y lecho
en Y = -1.2. Se puede vadear; los bordos son taludes de tierra por los que un coche puede salir.

## Puente Cabadas

Contenedor `PuenteCabadas`. No está girado: su eje corre en diagonal, usa el `.glb` de referencia.

| Elemento | Medida |
|---|---|
| Largo | 65.0 m |
| Ancho total | 8.9 m |
| Calzada | 5.6 m |
| Banquetas | 1.3 m por lado |
| Pretiles | 0.35 m de ancho, 1.0 m sobre la banqueta |
| Calzada en el extremo sur / centro / norte | Y = 6.48 / 6.34 / 4.4 |
| Arcos | 5, elípticos, claro de 10.0 m, flecha de 3.6 m |
| Pilas / estribos | 4 de 2.2 m con tajamares de 1.8 m / 3.1 m |
| Espesor en la clave | 0.8 m |

| Arco (de sur a norte) | Centro, desde el extremo sur (m) | Clave (Y) | Arranque (Y) |
|---|---|---|---|
| 1 | 8.1 | 5.64 | 2.04 |
| 2 | 20.3 | 5.74 | 2.14 |
| 3 | 32.5 | 5.54 | 1.94 |
| 4 | 44.7 | 4.79 | 1.19 |
| 5 | 56.9 | 3.91 | 0.31 |

La calzada por la que circulan los coches es `ColisionCalzada`, aparte del arte.

`PuentePadreHidalgo` (el moderno): 79.0 m de largo, 11.7 m de ancho, calzada de 8.4 m.

## Interiores

Escenas en `world/santa_monica/interiors/`. Origen en el centro del piso, fachada hacia **-Z
local** (+Y en Blender), muros de 0.25 m.

| Interior | Planta X × Z (m) | Altura libre | Puerta | Posición | Giro Y |
|---|---|---|---|---|---|
| Tienda de Abarrotes (dentro del portal sur) | 9.0 × 5.3 | 3.5 | 2.2 × 2.8 | (-155.61, 14.52, 44.75) | -27.7° |
| Casa Segura | 10.0 × 9.0 | 3.2 | 1.6 × 2.4 | (50.59, 10.49, 39.45) | 37.0° |
| Taller Mecánico | 14.0 × 11.0 | 5.0 | 5.0 × 4.0 | (265.67, 4.40, -41.59) | 113.5° |

- Deja al menos 2.6 m de altura libre o la cámara atravesará el techo.
- Si cambias la planta, ajusta `zone_size` en `InteriorZone`. No pongas luces dentro del `.glb`.

## Si mueves una calle

`TrafficCircuit`, `RoadGraph` y `SidewalkGraph` (en `levels/santa_monica_alpha.tscn`) están
calculados para este trazado. Cambia `tools/la_piedad/red.py` y regenera (ver su `LEEME.md`).

## Calles del Centro (`tools/build_calle_<nombre>.py`)

Cada calle se viste por separado con sus referencias (`refs/<nombre>/`). Pasos para una calle nueva:

1. `tools/la_piedad/calles.py`: línea de fachada, orden y ancho de los negocios, polígono del suelo y mobiliario. `preparar_mapa.py` recorta el predio genérico y la banqueta, y escribe `datos/calle_<nombre>.json`.
2. `tools/build_calle_<nombre>.py`: modela con las piezas de `tools/calles_kit.py` (muros con huecos, portadas de cantera, cortinas, toldos, rótulos, interiores).
3. `.import` de cada `.glb` (copiar el de una calle hecha): material externo y `visibility_range` por nodo.
4. `godot --headless --path . --import` y `-s res://tools/place_calle.gd -- <nombre>`.

**Materiales comunes** (`assets/materials/streets/`): `calles_muros` (atlas), `calles_adoquin` y `calles_losa` (se repiten cada 5 m). Los tres con filtro anisotrópico. El color por vértice se recorta a 1: no sirve para aclarar una textura, solo para oscurecerla o teñirla.

**`plaza_1` (calle Melchor Ocampo).** De norte a sur: Esquina, Fonda, MuroEncalado, Colonizarte, Fragola, ElRegalo, ToldoVerde, Paleteria, Cortina, Dulceria y OFY.

| Nodo del `.glb` | Contenido |
|---|---|
| `Fachada` / `FachadaLejos` | Muros, marcos, toldo, rótulo y azotea; cambia a 45 m |
| `Puertas` + `PuertasColision` | Hojas y cortinas cerradas. Para abrir el local, ocultar una y desactivar la otra |
| `Interior` | Piso, muros y cielo vacíos. Para modelarlo, ocultar este nodo y poner el nuevo `.glb` en su sitio |
| `Colision` | Muros, piso, azotea y rampas; ya deja libres los huecos |

Origen de cada negocio: su esquina izquierda vista desde la calle, a nivel de la banqueta; frente -Z. Los peldaños son solo visuales (rampa lisa en la colisión).


**`explanada` (suelo de toda la plaza).** Losa de cantera de 50 × 25 cm (`calles_explanada`) con franjas curvas de piedra gris. El contorno (`CASCO`) y las franjas (`franjas_explanada()`) están en `tools/la_piedad/calles.py`. Es un solo `suelo.glb` en 14 trozos de 42 m, para que cada uno admita sus propias 8 luces. Orden: `place_plaza.gd`, `place_calle.gd -- plaza_1`, `place_calle.gd -- explanada`.

**`teatro` (foro y costado poniente del Santuario).** Referencias en `refs/teatro`. `foro.glb` (escenario, columnas, friso, águila, mampara y escaleras), `escuela.glb` (muro de piedra braza, portada y aulas; las puertas están cerradas y no hay interior) y `mobiliario.glb` (asta, monumento, palma y árboles). Sitios y medidas: final de `tools/la_piedad/calles.py`. La escalinata de la terraza tiene 14 peldaños y la del atrio 11 (`N_PELDANOS`, `N_ATRIO`), porque al poniente el piso baja. Las regiones nuevas del atlas `calles_muros` (`friso`, `celosia`, `persiana`) se añaden al final de `piezas_muros()` para no cambiar el azar de las anteriores. Los reflectores del foro son solo malla.
