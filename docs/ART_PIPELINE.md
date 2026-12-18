# Sustituir el arte provisional por modelos .glb

Todo lo visible de cada entidad cuelga de un nodo `ArtRoot`. Colisiones, cámaras, ruedas
físicas, luces y sockets están fuera y no se tocan.

## Pasos

1. En Blender: escala aplicada, 1 unidad = 1 m, origen en el suelo y en el centro de la
   entidad. El frente debe mirar a **-Z en Godot** (en Blender, `+Y` con la opción *+Y Up*
   del exportador glTF).
2. Copia el `.glb` a `res://assets/models/` y deja que Godot lo importe.
3. Abre la escena de la entidad, borra los hijos de `ArtRoot` y arrastra el `.glb` dentro.
   Si la escala o la altura no cuadran, corrige la transformación del modelo, no la de
   `ArtRoot`.
4. Ajusta a ojo los sockets de la tabla y, si cambia el tamaño, el `CollisionShape3D`.
5. En las mallas, pon `Visibility Range > End` (80 m detalles, 150 m carrocerías).

No borres ni renombres `ArtRoot` ni los nodos de fuera.

## Escenas

| Escena | Dónde va el modelo | Marker3D (sockets) | Otros nodos que conviene ajustar |
|---|---|---|---|
| `player.tscn` | `VisualPivot/ArtRoot` | `VisualPivot/WeaponSocket` (mano), `WeaponSocket/Muzzle` (boca del arma) | `WeaponSocket/GunMesh` (malla del arma) |
| `police_officer.tscn` | `VisualPivot/ArtRoot` | `VisualPivot/WeaponSocket`, `WeaponSocket/Muzzle` | `WeaponSocket/GunMesh` |
| `civilian_pedestrian.tscn` | `VisualPivot/ArtRoot` | ninguno | |
| `sedan_base.tscn` | `ArtRoot` | `ExitPoint` (donde baja el jugador) | `HeadlightSpot`, `TaillightOmni`, `WheelFL/FR/RL/RR` (física) |
| `police_sedan.tscn` | `PoliceArtRoot` | `SirenMount` (torreta), `ExitPoint` | los de `sedan_base.tscn` |
| `traffic_car.tscn` | `ArtRoot` | ninguno | `HeadlightSpot`, `TaillightOmni` |
| `police_car.tscn` | `ArtRoot` | `SirenMount` (torreta) | `HeadlightSpot`, `TaillightOmni` |

- **Variantes de coche:** `sedan_base` y `traffic_car` aceptan un recurso `VehicleModel` en `model` (`assets/models/vehicles/*.tres`): cambia mallas, caja de colisión, luces, colores y juntas de la pintura. Ruedas y suspensión son siempre las del sedán; el manejo (masa, aceleración, frenos, volante, agarre) y el tono del motor son factores del propio recurso. Sin `model` queda el sedán.
- El humo y el fuego salen de `hood_offset` en el nodo `VehicleHealth`: ajústalo al cofre del
  modelo.
- `GunMesh` está asignado al `WeaponSystem`: conserva el nodo y cambia su `mesh`.
- `LightRed` y `LightBlue` cuelgan de `SirenMount` y parpadean por código: cambia su malla
  o muévelas, pero mantén los nombres.
- La misma patrulla usa dos escenas (la de la IA y la que conduce el jugador): pon el
  modelo en ambas. Lo mismo con `sedan_base` y `traffic_car`.

## Nombres dentro del modelo (opcionales)

Los scripts buscan estas piezas por nombre en cualquier nivel del `.glb`. Si falta alguna,
no hay error: solo se pierde ese efecto.

| Nombre del objeto | Efecto |
|---|---|
| `WheelFL`, `WheelFR`, `WheelRL`, `WheelRR` | Ruedan, giran y siguen la suspensión. Origen en el centro de la rueda |
| `BodyMesh…` o `Paint…` | Reciben la pintura aleatoria. Sepáralas de cristales y molduras: se pinta el objeto entero |
| `Taillight…` | Brillan al frenar o en reversa |
| `Headlight…` | Brillan de noche con el coche en marcha |
| `Body…`, `Head…` (peatón) | Color de ropa y piel al azar, solo si su material usa `pedestrian_body.gdshader` |

El destello al recibir daño funciona con cualquier malla. Las personas usan el
esqueleto humanoide estándar de Godot (`SkeletonProfileHumanoid`): un personaje nuevo con ese
esqueleto, en pose en T y mirando a +Z, puede usar `assets/animations/persona_anims.res`.
