class_name PhysicsLayers
extends RefCounted
## Capas de colisión 3D del proyecto (valores de bit para collision_layer/mask).
##
##   Capa 1 (WORLD)       → geometría estática, jugador, props y cajas.
##   Capa 2 (VEHICLES)    → coches conducibles (SedanBase) y tráfico (TrafficCar).
##   Capa 3 (PEDESTRIANS) → peatones civiles.
##
## Los peatones NO chocan con los coches (ni sus máscaras ni las de los coches
## incluyen la otra capa): un coche no se frena en seco contra un peatón. El
## atropello se detecta con el sensor de SedanBase, y el tráfico frena con su
## rayo frontal.

const WORLD: int = 1
const VEHICLES: int = 2
const PEDESTRIANS: int = 4
## Todo lo que una bala o un golpe puede alcanzar.
const HITTABLE: int = WORLD | VEHICLES | PEDESTRIANS
