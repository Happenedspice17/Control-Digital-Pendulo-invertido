# Piezas impresas

Fuente paramétrica: [`pendulo.scad`](pendulo.scad) (OpenSCAD). STL listos en [`stl/`](stl/), ya orientados para imprimir sin soportes.

| STL | Cant. | Tornillería |
|---|---|---|
| `carro` | 1 | 4× M5×30 cabeza botón (ISO 7380) desde atrás de la rueda + separador 6 mm + arandela + tuerca al frente; 2× 608ZZ a presión |
| `soporte_u` | 2 | 4× M3×16 al carro / 4× M3×25 al soporte x; 3× M3×8 al encoder |
| `base_clamp` | 1 | 2× M3×16 desde la cara frontal del carro |
| `clamp_correa` | 1 | 4× M3×12 |
| `cubo` | 1 | 2× M3×20 + tuerca (aprieta eje y varilla) |
| `soporte_motor` | 1 | 4× M3×10 al motor; 2× M5×10 + tuerca T al perfil |
| `soporte_encoder_x` | 1 | 2× 608ZZ a presión; 2× M5×10 + tuerca T (ranuras = tensor) |

PETG, 4 perímetros, 40 % de relleno.

## Cómo va

- El carro corre por la cara frontal del 2020. Ruedas de arriba fijas; las de abajo van en ranura: se empujan hacia el perfil para quitar el juego y se aprietan.
- θ: el eje Ø8×60 entra por 2×608ZZ en el carro. El péndulo va al frente y el encoder atrás, en la U, unido con un acople 6↔8. Ninguna fuerza carga el rodamiento del encoder.
- x: los soportes van a la cara trasera del perfil y las poleas quedan bajo el perfil, en el plano de la correa. La polea loca es una GT2 20T de bore 8, montada en un eje Ø8×55 con 2×608ZZ; el encoder x se acopla atrás, igual que el de θ. La correa se tensa deslizando este soporte por sus ranuras.
- La correa (lazo cerrado) se prensa sin cortarla entre la `base_clamp` dentada y el `clamp_correa`.
- El encoder se atornilla primero a su U y después la U se fija al carro (o al soporte x). Una vez montada, no hay acceso a esos tornillos.

## Revisado en el modelo

- Choques: el carro centrado y en ±256 mm contra el perfil, las ruedas, los soportes, el motor, las poleas, la correa, los encoders, los acoples, y la varilla girando 360°. Los únicos contactos son las caras de montaje.
- Recorrido: la base del clamp toca la polea a 24 mm de su centro (en ±257 ya choca). Con `X_SWITCH_IZQ = -0.25` hacen falta **≥ 550 mm entre centros de poleas**.
- Encoder E38S6: escalón Ø20×5 en un hueco de Ø21; ranuras que cubren sus dos patrones de M3 (Ø28 y Ø30); eje 6×13 con 13 mm dentro del acople. Hay que confirmar las medidas con calibrador al recibirlo.
- El péndulo cuelga 400 mm bajo el riel: el riel tiene que ir elevado al menos ~420 mm sobre la mesa.

## Ajustar si no coincide

`r_rueda` (39.6 mm entre centros de ruedas), `sep`, `d_608` (apriete), `enc_pcd`, `mot_l`, `d_var`. Para regenerar los STL:

```
openscad -D 'parte="carro"' -o stl/carro.stl pendulo.scad
```
