# Datos del mapa de La Piedad

1. `python3 preparar_mapa.py` (numpy, scipy, pillow, shapely ≥ 2.1) crea `datos/mapa.json` y `datos/mapa.bin`.
2. `godot --headless --path . -s res://tools/build_santa_monica.gd -- --force` monta las escenas. **Sobrescribe zonas, interiores y nivel.**
3. `godot --headless --path . -s res://tools/place_portales.gd` vuelve a colocar los portales de la plaza (solo toca dos bloques; se puede repetir).
4. `godot --headless --path . -s res://tools/place_plaza.gd` vuelve a colocar el Santuario, la plaza, el arbolado del Centro y la tienda de abarrotes (siempre después del paso 3).
5. `godot --headless --path . --import`.

`respaldo_antes_portales/` guarda la zona 1 y los datos previos a los portales.
`respaldo_antes_plaza/` guarda la zona 1, la tienda, los scripts y los datos previos al kit de la plaza.

| Archivo | Contenido |
|---|---|
| `terreno.py` | Origen de coordenadas, relieve, polígono y orillas del río |
| `red.py` | Anchos de calle, camellón, puentes, manzanas y límite jugable |
| `preparar_mapa.py` | Predios, monumentos, árboles, pintura, redes y circuito |
| `referencia_blender/*.glb` | Cada bloque con su origen, para modelar encima |

Origen (0, 0, 0): 20.3410° N, 102.0204° O, a 1668.5 m. X = este, Z = sur, 1 unidad = 1 m.

## Fuentes y créditos obligatorios

- Calles, plaza y Santuario: © colaboradores de OpenStreetMap (ODbL).
- Huellas de edificios: Overture Maps (Microsoft ML Buildings, Google Open Buildings, OpenStreetMap; ODbL).
- Relieve: Terrain Tiles (Mapzen/AWS; SRTM y otras).
- Orillas del Lerma y polígono: trazados sobre capturas de Google Earth.

El juego debe mostrar en sus créditos "© OpenStreetMap contributors" y "Overture Maps Foundation".

## Calles vestidas

`calles.py` define cada calle y `preparar_mapa.py` escribe `datos/calle_<nombre>.json`. Orden completo tras regenerar el mapa: `build_santa_monica.gd -- --force`, `place_portales.gd`, `place_plaza.gd`, `place_calle.gd -- plaza_1` y `place_calle.gd -- explanada`. Copia previa de la zona: `respaldo_antes_calle_plaza_1/`. Al final, `place_calle.gd -- teatro` (foro, escuela, asta y monumento); si cambia la terraza hay que rehacer también `santuario_la_piedad` con `build_plaza_santuario_kit.py`.

Calles de fachadas (`CALLES_FACHADAS` en `calles.py`, sin suelo propio): después de `teatro`, `place_calle.gd -- <nombre>` para cada lote marcado en `docs/ZONE01_PROGRESS.md`, en su orden (01, 02, 03…). El suelo de la zona 2 se viste con `suelo_zona.gd -- zone_02_cuestas`. Lista, receta y estado: `docs/ZONE01_PROGRESS.md`. Las zonas 2 y 3 siguen en `docs/ZONE02_03_PROGRESS.md`; al terminar, `arbolado_zonas.gd` y `resolver_zfighting.gd -- --zona=…`.

## Cierre tras tocar calles o manzanas (dic. 2026)

1. `tools/resolver_zfighting.gd`, 2. `tools/acabar_genericos.gd`, 3. `tools/fusionar_lejanas.gd`, 4. `python3 tools/sanear_zonas.py`.
Los rótulos salen de `tools/rotulos_kit.py` y el desgaste de `muro_comun.gdshaderinc`; detalles en `CLAUDE.md`.
