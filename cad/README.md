# Piezas impresas

[← Volver al README principal](../README.md) · [Ensamble](../docs/ENSAMBLE.md) · [BOM](../docs/BOM.md)

Fuente paramétrica: [`pendulo.scad`](pendulo.scad) (OpenSCAD). STL listos en [`stl/`](stl/), ya orientados para imprimir sin soportes.

Versión mínima: sin ejes, rodamientos ni acoples. La varilla va directo al eje del encoder θ y el encoder x hace de polea loca.

| STL | Cant. | Tornillería |
|---|---|---|
| `carro` | 1 | 4× M5×40 cabeza botón **pegada a la rueda por atrás** + separador 6 mm + arandela + tuerca al frente (la punta sale ~13 mm al frente; si sale por atrás choca con los soportes y el motor); 3× M3×10 al encoder θ |
| `cubo` | 1 | Barrenos de Ø6 para el eje del encoder y Ø6 para la varilla (`d_var`; antes Ø8 del plumón), +0.2 mm de holgura. 3× M3×16 + tuerca (1 aprieta el eje del encoder, 2 la varilla). La varilla va 6 mm más adelante que antes para librar las puntas de los M5×40 |
| `base_clamp` | 1 | 2× M3×16 desde la cara frontal del carro |
| `clamp_correa` | 1 | 4× M3×12 |
| `soporte_motor_home` | 1 | **Recomendada**: soporte del motor + `pata_home` en una pieza, con base a la mesa. 4× M3×8 al motor; 4× M5×10 + tuerca T al perfil; switch con 2× M2×12 + tuerca; 4 tornillos Ø4 o prensa a la mesa. Imprimir con la base en la cama |
| `soporte_motor` | (1) | 4× M3×8 al motor (cabeza hundida en el avellanado); 2× M5×10 + tuerca T al perfil. Solo si no usas `soporte_motor_home` |
| `soporte_encoder_pata` | 1 | **Recomendada**: soporte del encoder x + `pata` en una pieza, con base a la mesa. 3× M3×10 al encoder; 4× M5×10 + tuerca T al perfil; 4 tornillos Ø4 o prensa a la mesa. Tensor: corre la pieza entera por el perfil antes de apretar. Base en la cama |
| `soporte_encoder_x` | (1) | 3× M3×10 al encoder x; 2× M5×10 + tuerca T (ranuras = tensor) |
| `pata` | (1) | 2× M5×10 + tuerca T a la ranura trasera, junto al soporte del encoder x; 2 tornillos Ø4 o prensa a la mesa |
| `pata_home` | (1) | Igual, junto al soporte del motor; switch del Chiron con 2× M2×12 + tuerca. Solo si no usas `soporte_motor_home` |
| `polea_gt2` | 1 | Solo si no usas la polea del motor Y del Chiron agrandada a 6 mm. Entra a presión en el eje, sin tornillos |

PETG, 4 perímetros, 40 % de relleno. La `polea_gt2` con capa de 0.12 mm.

## Cómo va

- El carro corre por la cara frontal del 2020. Ruedas de arriba fijas; las de abajo van en ranura: se empujan hacia el perfil para quitar el juego y se aprietan.
- θ: el encoder se atornilla por su cara a la parte trasera del carro (cuerpo sobre el perfil) y su eje sale al frente. El cubo abraza el eje (8.5 mm) y la varilla, que pasa por delante del eje.
- x: el soporte va en la cara trasera del perfil, a la derecha. El encoder x se atornilla igual, con el cuerpo atrás, y la polea GT2 en su eje es la polea loca. La correa se tensa deslizando el soporte por sus ranuras. Tensión moderada: la carga el rodamiento del encoder.
- La correa (lazo cerrado) se prensa sin cortarla entre la `base_clamp` dentada y el `clamp_correa`.

## Revisado en el modelo

- Choques: el carro centrado y en ±256 mm contra el perfil, las ruedas, los soportes, el motor, las poleas, la correa, los encoders, la tornillería, y el péndulo (varilla, cubo y sus tornillos) girando 360°. Los únicos contactos son las caras de montaje y los ejes de los encoders dentro de su cubo/polea.
- Recorrido: la base del clamp toca la polea a 24 mm de su centro. Con `X_SWITCH_IZQ = -0.25` hacen falta **≥ 550 mm entre centros de poleas**.
- Encoder E38S6: escalón Ø20×5 en un hueco de Ø21; ranuras que cubren sus dos patrones de M3 (Ø28 y Ø30). Hay que confirmar las medidas con calibrador al recibirlo.
- El péndulo cuelga ~350 mm bajo el centro del perfil: el riel tiene que ir elevado al menos ~400 mm sobre la mesa.

## Ajustar si no coincide

`r_rueda` (39.6 mm entre centros de ruedas), `sep`, `enc_pcd`, `enc_eje`, `mot_l`, `d_var`, `dientes`. Si cambias `dientes`, cambia también `ENCX_DIENTES` en `firmware/include/config.h`. Para regenerar los STL:

```
openscad -D 'parte="carro"' -o stl/carro.stl pendulo.scad
```

O todos los STL y las vistas del manual de ensamble (`docs/img/ensamble/`) de una vez: `./vistas.sh` (las vistas salen de `ensamble.scad`; sin pantalla usa `xvfb-run`).
