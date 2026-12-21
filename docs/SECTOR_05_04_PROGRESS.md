# Progreso del sector 05_04 (zonas 4 y 5)

El sector 05_04 de la ciudad (x −600…400, de 500 m al norte a 500 m al sur del origen) contiene las tres zonas
vestidas originales (0.4 km²). El resto (0.6 km²) se viste aquí, con la misma receta que `docs/ZONE01_PROGRESS.md`.

- **Zone04Poniente** (`world/santa_monica/zone_04_poniente.tscn`): todo lo que queda al sur del Lerma: poniente,
  sur y oriente del Centro. 61 manzanas `Block_Poniente_NN`.
- **Zone05SantaAna** (`world/santa_monica/zone_05_santa_ana.tscn`): la orilla norte del Lerma (Santa Ana Pacueco).
  20 manzanas `Block_SantaAna_NN`.

## Estado (21/12/2026)

**Fase A, base de las dos zonas: hecha.** Calles, camellón del boulevard, banquetas con bisel, suelo con
`calles_suelo_*`, lecho y agua del Lerma, 2,137 predios genéricos sobre las huellas reales (Overture) con
vanos y marcos, árboles en camellón y ribera, pintura vial, redes de calles y banquetas unidas a las originales.
La ciudad (blocking) ya se recorta alrededor del sector.

**Fase B, lotes de calle: sin empezar.** Ver «Plan de lotes». Antes del primer lote hay que adaptar las
herramientas de calle a las zonas 4 y 5 (ver «Herramientas pendientes»).

## Cómo se genera

1. `uv run --python 3.12 --with "shapely>=2.1" --with numpy --with scipy --with pillow python tools/la_piedad/preparar_sector.py`
   (~30 s) → `tools/la_piedad/datos/sector_05_04.json/.bin`, con el formato de `mapa.json`. Fuentes: las de
   `datos_ciudad/` (OSM, Overture y relieve); el relieve es el del blocking, ya fundido con el borde de las zonas originales.
2. `godot --headless --path . -s res://tools/build_sector.gd -- --force` → las dos escenas, mallas en
   `world/santa_monica/meshes/sector_05_04/`, referencias `.glb` para Blender en `tools/la_piedad/referencia_blender/`,
   instancias en el nivel y `SidewalkGraph` (red original + la del sector; las uniones se eligen contra la colisión real
   y se quitan los tramos propios que chocan). **Sobrescribe las dos zonas:** con lotes colocados, preguntar antes.
3. `suelo_zona.gd -- zone_04_poniente` y `-- zone_05_santa_ana`, `arbolado_zonas.gd -- zone_04_poniente zone_05_santa_ana`,
   `acabar_genericos.gd`.
4. `preparar_ciudad.py` y `build_ciudad.gd`: la ciudad lee `ZONAS_NUEVAS` (preparar_ciudad.py) para recortarse y unir
   `RoadGraph` (red de `mapa.json` + sector + ciudad).

5. `build_oclusores.gd` (oclusores de cámara de las zonas 1–5, desde la colisión real): repetir tras cada lote.

Respaldo del nivel anterior: `tools/la_piedad/respaldo_antes_sector_05_04/`.

## Comprobado

- Rayos cada 3 m por todo el sector (110,889): 0 huecos.
- `validar_vehiculos.gd`: ningún choque en las zonas 4 y 5 (los que lista son de la ciudad, ya conocidos).
- `validar_peatones.gd`: 4,913 tramos, solo los 2 escalones que ya tenía la red original (Plaza, x ≈ −260).
- Redes: 98 % de los puntos nuevos de `RoadGraph` y 96 % de `SidewalkGraph` en la misma pieza que la red original.
- Fotos a pie de calle y aéreas (HORA = 10.5): mismo aspecto que el blockout de las zonas originales.
- El nivel arranca sin errores.

## Plan de lotes (≈ 22 km de fachada en 69 calles)

Mismo orden que en la zona 1: primero lo que se ve desde lo ya vestido, después hacia fuera. Cada lote ronda
400–700 m de fachada (las dos aceras). Manzanas: `P` = `Block_Poniente_`, `S` = `Block_SantaAna_`.

| Lote | Calle(s) | Manzanas |
|---|---|---|
| 34 | Blvd. Lázaro Cárdenas poniente, del Centro al puente de Juárez | P02, P03, P04, P06, P08–P11 |
| 35 | Blvd. Lázaro Cárdenas oriente y sur | P25, P37, P49, P50, P60, P61 |
| 36 | Independencia y Pino Suárez | P05–P07, P09, P12, P13, P15 |
| 37 | Carrillo Puerto, 5 de Febrero (norte) y Guadalupe Victoria | P06, P09, P13, P15–P17 |
| 38 | Mariano Jiménez, Arteaga y Aquiles Serdán | P11, P12, P14–P20 |
| 39 | Av. Benito Juárez y Galeana | P18, P19, P21–P23 |
| 40 | 5 de Febrero (sur) y Vasco de Quiroga | P19–P22, P24, P26, P27 |
| 41 | Santos Degollado | P18, P21, P23, P27, P28, P32, P38, P39 |
| 42 | Mariano Matamoros | P21–P24, P26–P31, P33 |
| 43 | Av. Francisco I. Madero | P24, P29, P30, P33, P40, P45, P52, P53 |
| 44 | Juan Álvarez y Melchor Ocampo | P28–P31, P33, P39, P40, P45 |
| 45 | Corregidora y Justo Sierra | P28, P29, P39, P40, P45, P52, P53 |
| 46 | Mariano Silva y Aceves, Juan Álvarez (sur) y Manuel Doblado | P31, P33, P34, P41, P42, P45, P51 |
| 47 | 16 de Septiembre y Ramón Corona | P41–P43, P46, P51, P54–P56 |
| 48 | Simón Bolívar (norte) | P34, P41–P43, P46 |
| 49 | Simón Bolívar (sur) y Aldama | P47–P49, P59–P61 |
| 50 | Francisco Javier Mina, Belisario Domínguez y Pedro Aceves | P43, P46, P47, P56–P59 |
| 51 | Av. Miguel Hidalgo y Gutenberg | P35, P43, P44, P47, P48, P59–P61 |
| 52 | Nicolás Bravo, Eje Cavadas, Cuauhtémoc y Mariano Arista | P35–P37, P44, P48–P50 |
| 53 | Calles cortas del poniente (Nicolás Romero, González Ortega, Régules, Pulido, Serapio Rendón, Gabino Ortiz, Leona Vicario, Guelatao) | P01–P10 |
| 54 | Calles cortas del sur (Mariano Silva y Paredes, Jesús Romero Flores, Castillo Pérez, Francisco Mendoza, Río Balsas, Privada Manuel Acuña) | P25, P27, P32, P37–P39, P50, P52–P54 |
| 55 | Prolongación León | S03, S04, S10–S12, S14, S17 |
| 56 | Av. Cuatro Milpas y Moroleón | S10, S14–S19 |
| 57 | Yuriria, Irapuato y Silao | S04–S06, S10–S12, S14–S16 |
| 58 | Cueramaro, Cerrada Cueramaro, Reyes Heroles, Prolongación Abasolo y Padre Hidalgo | S01–S04, S08–S10 |
| 59 | Av. Villagrán, Azurita, Obsidiana y Querétaro | S07, S08, S13 |

Las manzanas de las esquinas aparecen en varios lotes: cada lote solo pone los edificios de su calle.

## Herramientas pendientes (antes del lote 34)

- `calles.py` / `preparar_mapa.py`: las calles de fachadas leen las manzanas de `MANZANAS` (zonas 1–3). Para las zonas
  4 y 5 deben leerlas de `sector_05_04.json` (`contorno` + `origen`) y escribir `datos/calle_<nombre>.json` igual.
- `place_calle.gd`, `validar_calle.gd`, `resolver_zfighting.gd`, `despejar_arboles.gd`, `fusionar_lejanas.gd` y
  `sanear_zonas.py`: añadir `zone_04_poniente` y `zone_05_santa_ana` a sus listas de zonas; las mallas genéricas de
  estas zonas están en `meshes/sector_05_04/` (`place_calle.gd -- manzana` debe regenerarlas desde `sector_05_04.bin`).
- `acabar_genericos.gd` ya las incluye.

## Aproximado o inventado

- Alturas: 1 a 3 pisos al azar (fijo por semilla), como el blockout de la zona 1; cada lote las corrige con fotos.
- Los cruces de banqueta salen de OSM: donde no hay cruce marcado, la manzana queda como anillo suelto (4 % de los puntos).
- Sin puentes nuevos dentro del sector (OSM no marca ninguno fuera de las zonas originales).
