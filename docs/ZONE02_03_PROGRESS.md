# Progreso de Zone02Cuestas y Zone03RiberaPuente

Continúa `docs/ZONE01_PROGRESS.md` (misma receta, mismas reglas). Orden de colocación: los 18 lotes de la zona 1 y después estos, en orden.

## Estado (18/12/2026)

| Lote | Calle (`place_calle.gd -- …`) | Edificios | Manzanas | Fotos (`refs/calles/`) |
|---|---|---|---|---|
| 19 | `nicolas_bravo_ote` | 32 | Cuestas 02, 04, 06, 08, 09 | `12_nicolas_bravo` (`*_izq`) |
| 20 | `riva_palacio_ote` | 19 | Cuestas 02, 04 | `10_riva_palacio` (a06–a13) |
| 21 | `pedro_chavolla_ote` | 11 | Cuestas 02 | `21_pedro_chavolla_ote` |
| 22 | `eje_cavadas` | 58 | Cuestas 01, 02, 04, 05, 06, 08 | `22_eje_cavadas` |
| 23 | `riva_palacio_3` | 35 | Cuestas 01, 03, 05 | `23_riva_palacio_3` |
| 24 | `cuauhtemoc` | 35 | Cuestas 03, 05 | `24_cuauhtemoc` |
| 25 | `zaragoza` | 49 | Cuestas 03, 05, 07, 08, 09, 10 | `25_zaragoza` |
| 26 | `melgar_escobedo` | 31 | Cuestas 04, 06, 08 | `26_melgar_escobedo` |
| 27 | `boulevard_ote` | 17 | Cuestas 01 | `27_boulevard_2` |
| 28 | `boulevard_sur` | 20 | Cuestas 03 | `27_boulevard_2` |
| 29 | `boulevard_norte` | 37 | Ribera 10 | `27_boulevard_2` (`*_izq`) |
| 30 | `boulevard_cabadas` | 21 | Ribera 09 y esquina de la 08 | `17_boulevard` (`*_der`) |
| 31 | `boulevard_mercado` | 21 | Ribera 08 (boulevard) y 09 (Padre Hidalgo nuevo, mercado) | `29_ribera` (g, f) |
| 32 | `margen_rio` | 61 | Ribera 01, 03, 04, 07, 11 (Margen del Lerma) | `29_ribera` (a, d) |
| 33 | `hidalgo_norte` | 53 | Ribera 02, 03, 04 (Hidalgo y Abasolo) | `29_ribera` (b, c) |

Cada lote: `tools/build_calle_<nombre>.py` → `assets/models/streets/<nombre>/`. Nodos: `Manzanas/<Block>/ArtRoot/Calle_<nombre>` y `Suelo/ArtRoot/Calle_<nombre>`. Paleta y piezas comunes en `tools/fachadas_cuestas.py`; las de la ribera (tabique alrededor de los vanos, tendederos, puestos, barandales pintados), en `tools/fachadas_ribera.py`.

**Comprobado** (`validar_calle.gd`, con los volúmenes genéricos ya puestos): 0 rutas rotas, 0 luces y todos los recorridos a pie en los 15 lotes. Hay sondas con aviso en cinco: `riva_palacio_ote` 66, `pedro_chavolla_ote` 53, `eje_cavadas` 16, `zaragoza` 17 y `melgar_escobedo` 66; las revisadas (las dos últimas) son umbrales altos en cuesta. El nivel arranca sin errores. GPU a pie de calle, en MEDIA: 4.5–6.7 ms, igual que el Centro.

**Vehículos:** `tools/validar_vehiculos.gd` barre una caja de 1.8 × 4.2 m por `TrafficCircuit` y las 682 calles de `RoadGraph`: ningún choque en las zonas 2 y 3. Sí marca 16 posiciones de una calle de la red contra `Block_Centro_PlazaPrincipal` (zona 1, cerca de x = -216, 13.6 al norte), sin revisar.

**No probado:** conducir a mano por las calles nuevas, ni jugar con tráfico, policía y peatones en ellas.

## Pendiente

- Padre Hidalgo viejo (manzanas 09 y 10, al norte de la plazuela): Street View no tiene fotos de ese tramo peatonal. La plazuela (columna, pérgola y gradas) no está modelada; se ve en `17_boulevard/a00_der` y `29_ribera/e03_der`.
- `Block_Ribera_06` (isleta junto al puente), `Block_Ribera_12`, los costados de Abasolo, Silao y Yuriria más allá de las esquinas, y el oriente de la 11: volúmenes genéricos.
- En la zona 2, el interior de la privada de Zaragoza y las calles al sur de Zaragoza, fuera del límite.

## Aproximado o inventado

- `boulevard_norte`: los árboles del camellón tapan las fotos entre el puente y la plaza comercial (`FondaLonaAzul` … `AzulCallejon`); esos paños son aproximados.
- `boulevard_cabadas`: los autobuses tapan parte de `BlancaVentanaAncha` y `BancoRojo`; `BlancoTerrazas` solo se ve de lejos.
- `margen_rio`: en la realidad las casas están retiradas 5–10 m del camino, con patios y escalones; aquí dan a la banqueta, en la línea de la manzana. Los árboles tapan `PortonArboles`, `JardinBarda` y `BlancaPatio`.
- `hidalgo_norte`: las fotos de Abasolo son de 2010. `LadrilloSinPintar` (hueco entre dos fotos) y la reja de `AzulCelesteEsquina` son supuestas.

## Cambios en herramientas

- `place_calle.gd` y `validar_calle.gd` admiten las tres zonas. **Fallo corregido:** `_update_block()` solo leía la zona 1 y dejaba vacíos el volumen y la colisión genéricos de cada manzana que tocaba en las otras; se regeneraron las 22 manzanas con `place_calle.gd -- manzana …` (ahora con `fachada_generica.tres`).
- `resolver_zfighting.gd` y `despejar_arboles.gd` aceptan `--zona=zone_02_cuestas` (por defecto, el Centro). Pasar el primero por las zonas 2 y 3 después de colocar.
- `arbolado_zonas.gd -- zone_02_cuestas zone_03_ribera_puente`: cambia los árboles facetados por los de la plaza (118), en el mismo sitio. `despejar_arboles.gd` marca uno de la ribera que toca un muro, en (340, 60 sur): no se ha quitado.
- `suelo_zona.gd -- zone_03_ribera_puente`: asfalto y banquetas con los materiales de calle.

## Avisos para el próximo lote

- Las capturas necesitan la pantalla desbloqueada y Safari a la vista. Un punto sin panorama también da «captura en blanco»: saltarlo.
- El nombre de un edificio no lleva cifras: Godot y Python las pasan a `snake_case` de forma distinta y el `.glb` no se encuentra.
- Caras de `caja()`: `u U y Y d D`. Otra letra no da error, pero la cara sale mal.
- Un poste en el borde de la banqueta, justo en la línea de paso, detiene al recorrido: moverlo unos metros o quitarlo.
- Respaldo anterior a estos lotes: `tools/la_piedad/respaldo_antes_zonas_02_03/`.

## Cierre tras tocar calles o manzanas (dic. 2026)

1. `tools/resolver_zfighting.gd`, 2. `tools/acabar_genericos.gd`, 3. `tools/fusionar_lejanas.gd`, 4. `python3 tools/sanear_zonas.py`.
Los rótulos salen de `tools/rotulos_kit.py` y el desgaste de `muro_comun.gdshaderinc`; detalles en `CLAUDE.md`.

## Casa segura y taller en edificios reales (19/12/2026)

- **Casa segura:** `CasaTejaVerde` (Riva Palacio, `refs/calles/10_riva_palacio/a11_der.jpg`), en el mismo sitio de antes. La puerta peatonal del portón es añadida, para poder entrar.
- **Taller:** dentro de `LlanteraBlanca`, la llantera del boulevard; su local ahora tiene 11 m de fondo. En el hueco del taller anterior están `RusticosTerraza` y `MoradaPuertaBlanca` (`refs/calles/27_boulevard_2/a16_izq.jpg` y `a17_izq.jpg`).
- **Comprobado:** entrar a pie y guardar, entrar conduciendo y reparar, recorridos de banqueta, rutas de coches (0 choques) y de peatones.
