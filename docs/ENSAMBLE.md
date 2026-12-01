# Manual de ensamble

Péndulo invertido sobre carro, versión mínima. Perfil 2020, NEMA 17 (LDO 42STH48) y dos encoders E38S6G5 de 600 PPR. No lleva ejes, rodamientos ni acoples: la varilla va directo al eje del encoder θ, y el encoder x es la polea loca.

En las imágenes, **naranja** es lo que se coloca en ese paso, **beige** son las piezas impresas que ya están puestas, **azul** son los encoders y **gris o negro** es el hardware. Las vistas se generan del modelo CAD con `cad/vistas.sh`.

Orientación usada en todo el manual:

- **Frente:** el lado del perfil donde corre el carro y cuelga el péndulo.
- **Atrás:** el lado opuesto, donde quedan el motor y el cuerpo de los dos encoders.
- **Izquierda (−x):** el extremo del motor. **Derecha (+x):** el extremo del encoder x.

---

## 0. Antes de empezar

### Herramientas

- Llaves Allen de 1.5, 2, 2.5, 3 y 4 mm.
- Calibrador (vernier) y una escuadra.
- Segueta y lima, para la varilla.
- Taladro con broca de 6 mm, solo si vas a agrandar la polea del Chiron.
- Loctite 243 (azul), para los prisioneros de las poleas.

### Piezas impresas (PETG)

| Pieza | Cant. | Dónde va |
|---|---|---|
| `carro` | 1 | Placa que corre sobre el perfil; lleva el encoder θ |
| `cubo` | 1 | Une el eje del encoder θ con la varilla |
| `base_clamp` | 1 | Repisa dentada bajo el carro donde se prensa la correa |
| `clamp_correa` | 1 | Tapa que prensa la correa |
| `soporte_motor_home` | 1 | Extremo del motor, detrás del perfil, con base a la mesa y el respaldo del switch |
| `soporte_encoder_pata` | 1 | Extremo del encoder x, detrás del perfil, con base a la mesa; también es el tensor |
| `polea_gt2` | 0–1 | Solo si no usas la polea del Chiron (ver paso 5) |

### Hardware (todo del Chiron o ya comprado)

| Pieza | Cant. | Nota |
|---|---|---|
| Perfil 2020 V-slot | 1 | Largo: ver paso 7 |
| Ruedas V Ø24 | 4 | Del carro X del Chiron |
| Encoder E38S6G5-600B-G24N | 2 | |
| Motor LDO 42STH48 | 1 | |
| Polea GT2 20T, barreno 5 mm | 2 | Las de los motores X y Y del Chiron: una va al motor, la otra se agranda a 6 mm para el encoder x |
| Correa GT2 6 mm cerrada | 1 | Largo: ver paso 7 |
| Varilla Ø8 × 150 mm | 1 | Plumón (8 g) |

### Tornillería

| Tornillo | Cant. | Uso |
|---|---|---|
| M5 × 40 cabeza botón | 4 | Ejes de las ruedas |
| Separador 6 mm + arandela M5 + tuerca M5 | 4 c/u | Ruedas |
| M5 × 10 + tuerca T para 2020 | 8 | Extremos al perfil (4 cada uno) |
| M2 × 12 + tuerca | 2 | Final de carrera |
| Tornillo para madera Ø4 o prensa | 6 | Bases de los extremos a la mesa |
| M3 × 10 | 6 | Encoders (3 + 3) |
| M3 × 8 | 4 | Motor |
| M3 × 12 | 4 | Clamp de correa |
| M3 × 16 | 5 | Base del clamp (2) y cubo (3) |
| Tuerca M3 | 3 | Cubo |

### Revisiones antes de armar

1. **Encoders.** Mide el escalón del frente (Ø20 × 5 mm), el largo del eje (≈ 13 mm sobre el escalón) y la posición de los agujeros M3. Las ranuras de las piezas cubren círculos de Ø26 a Ø34. Si algo no coincide, cambia `enc_boss`, `enc_eje` o `enc_pcd` en `cad/pendulo.scad` y vuelve a imprimir.
2. **Ruedas.** Mide la distancia entre centros de las ruedas de arriba y de abajo en el carro original del Chiron. El diseño usa 39.6 mm, y las ranuras de abajo dan ±2 mm de ajuste.
3. **Agujeros de 2.8 mm** (base del clamp): son para que el M3 se rosque en el plástico. Mete y saca el tornillo una vez antes del montaje final.
4. **Agujeros de paso** (3.4 mm para M3, 5.2 mm para M5): si salieron cerrados, repásalos con broca a mano.

---

## 1. Encoder θ en el carro

![Encoder θ en el carro](img/ensamble/paso01.png)

1. Coloca el encoder por la **cara lisa** del carro (atrás, la que va hacia el perfil). El escalón de Ø20 entra en el agujero grande de arriba y el eje sale por el frente.
2. Gira el encoder hasta que sus agujeros M3 coincidan con las 3 ranuras. Pon el cable **hacia arriba**: abajo está el perfil y el cuerpo queda sobre él.
3. Atornilla 3 × M3 × 10 desde el **frente** del carro hacia el encoder. Aprieta suave: la rosca del encoder es de aluminio y tiene pocos milímetros.
4. Revisa que el eje gire libre y que salga ≈ 12 mm por el frente del carro.

---

## 2. Ruedas del carro

![Ruedas, separadores y tornillos](img/ensamble/paso02.png)

Las ruedas van por la cara lisa (atrás). Los tornillos entran **desde atrás de la rueda** y la tuerca queda al frente.

1. Para cada una de las 4 ruedas, arma la pila en este orden: tornillo M5 × 40 de cabeza botón, pegado a la rueda por atrás → rueda → separador de 6 mm → arandela M5 → carro → tuerca M5 al frente.
2. **Ruedas de arriba** (agujeros redondos): aprieta firme.
3. **Ruedas de abajo** (ranuras): deja la tuerca floja. Se ajustan en el paso 8.
4. Revisa que cada rueda gire libre y sin cabeceo.

---

## 3. Base del clamp

![Base del clamp atrás del carro](img/ensamble/paso03.png)

1. La `base_clamp` va en la **cara lisa** del carro, abajo y al centro. La cara dentada queda hacia arriba.
2. Atorníllala con 2 × M3 × 16 desde el **frente**: son los dos agujeros de abajo, a los lados del centro.

---

## 4. Soporte del motor

![Motor en su soporte](img/ensamble/paso04.png)

El `soporte_motor_home` es una sola pieza: placa del motor, base a la mesa y respaldo del final de carrera.

1. El motor va por atrás del soporte, entre las costillas, con el conector hacia abajo o hacia afuera del riel. El cubo de centrado del motor entra en el agujero grande.
2. Atornilla con 4 × M3 × 8 desde el frente. Las cabezas quedan hundidas en los avellanados: si sobresalen, pegan con el clamp del carro al final del recorrido.
3. Pon una polea GT2 20T en el eje del motor, con el cubo de la polea hacia el soporte. **Centra sus dientes a 12 mm del frente del soporte**: ese es el plano de la correa. Pon Loctite 243 y deja un prisionero sobre la parte plana del eje.

---

## 5. Encoder x (polea loca)

![Encoder x con su polea](img/ensamble/paso05.png)

### La polea del encoder x

Usa la segunda polea GT2 20T del Chiron (la del motor Y):

1. Sácale los prisioneros.
2. Agranda el barreno de 5 a **6 mm** con broca, en taladro de banco o con la polea bien sujeta en prensa para que quede derecho.
3. Quita la rebaba.

Si no tienes taladro o la polea no es de 20 dientes, imprime `polea_gt2` (capa de 0.12 mm). Entra a presión en el eje, sin tornillos.

> Si tu polea es de otro número de dientes, ajusta `ENCX_DIENTES` en `firmware/include/config.h`, o la medida de x saldrá mal.

### Montaje

1. Coloca el encoder x por **atrás** del `soporte_encoder_pata`, entre los nervios. El escalón entra en el agujero grande y el eje sale al frente. Cable hacia abajo.
2. Atornilla 3 × M3 × 10 desde el frente.
3. Mete la polea en el eje con el cubo hacia el soporte, dejando 0.5 mm de holgura. Sus dientes deben quedar **a 12 mm del frente del soporte**, igual que los del motor. Aprieta el prisionero sobre la parte plana del eje, con Loctite.
4. La polea debe girar libre junto con el eje del encoder.

---

## 6. Correa y clamp

![Correa prensada entre base y clamp](img/ensamble/paso06.png)

La correa es un lazo cerrado y **no se corta**.

1. Con el carro al centro, el tramo de **arriba** pasa por encima de la `base_clamp`. Los dientes de la correa encajan en las ranuras de la base.
2. Pon el `clamp_correa` encima y aprieta los 4 × M3 × 12 en cruz y poco a poco.
3. El tramo de **abajo** pasa libre por debajo de la base.

(La correa se pasa por las poleas en el paso 8; aquí solo se muestra el prensado.)

---

## 7. Largo de la correa y del perfil

La correa cerrada fija la distancia entre poleas, y el tensor solo da ±5 mm. Cuadra esto antes de fijar nada:

1. Mide la correa: cuenta los dientes y multiplica por 2 mm.
2. Calcula la distancia entre centros de poleas:

   `C = (L_correa − 40 mm) / 2`

   Ejemplo: una correa de 1160 mm da C = 560 mm.
3. **C debe ser ≥ 550 mm** para tener ±250 mm de recorrido. A 257 mm del centro la base del clamp ya toca la polea. Si te da menos, reduce `X_SWITCH_IZQ` y `X_SUAVE` en el firmware al recorrido que sí tengas.
4. El perfil debe medir al menos C. Las poleas quedan en las puntas, y los tornillos de cada soporte van 14 y 34 mm hacia adentro del eje de su polea.
5. Fija los soportes con C unos 3 mm menor y luego tensa.

---

## 8. Montaje en el perfil

![Soportes en los extremos del perfil](img/ensamble/paso07.png)

1. Mete 4 tuercas T en la ranura **trasera** del perfil, 2 en cada extremo.
2. **Carro:** deslízalo por una punta, con las ruedas en las ranuras V de arriba y de abajo y el eje del encoder hacia el frente.
3. **Ajuste de ruedas:** con las tuercas de abajo flojas, empuja cada rueda de abajo hacia arriba contra el perfil hasta que el carro no tenga juego. Aprieta.
   - Prueba: el carro corre todo el perfil sin trabarse ni cabecear.
   - Cada rueda debe poder girarse con el dedo, con un poco de resistencia.
4. **Soporte del motor:** extremo izquierdo, por atrás, con 4 × M5 × 10. Escuádralo con el perfil antes de apretar.
5. **Soporte del encoder x:** extremo derecho, con 4 × M5 × 10, flojo y lo más hacia adentro posible.
6. **Correa:** pásala por las dos poleas, con los dientes hacia adentro, y préndela en el carro como en el paso 6.
7. **Tensado:** corre el soporte del encoder x entero hacia afuera por el perfil y aprieta los M5.
   - Presionando con un dedo a la mitad del tramo, la correa debe bajar **4–5 mm**: firme, pero sin sonar como cuerda de guitarra.
   - Esa tensión la carga el rodamiento del encoder x, así que no te pases.
8. **Alineación:** la correa debe correr centrada en las dos poleas y paralela al perfil. Si se carga hacia un lado, mueve la polea de ese lado en su eje.

---

## 9. Cubo y varilla

![Cubo en el eje del encoder y varilla](img/ensamble/paso08.png)

1. La varilla es un plumón de 150 mm y 8 g.
2. Mete las 3 tuercas M3 en los alojamientos laterales del `cubo` y pasa los 3 × M3 × 16 desde el otro lado, sin apretar.
3. **Eje:** mete el cubo en el eje del encoder θ, hasta que el eje toque el fondo del agujero. Entre el cubo y las cabezas de los tornillos del encoder queda ~0.5 mm. Aprieta el tornillo de **abajo y atrás**: es el que cierra la ranura del eje.
4. **Varilla:** pásala por el agujero de adelante, de arriba hacia abajo, hasta que su punta quede al ras con la base del cubo. Aprieta los 2 tornillos de adelante. El cubo es bajo a propósito (31 mm sobre el eje): así libra las tuercas de las ruedas al girar.
5. La varilla debe quedar perpendicular al eje: revísala con una escuadra.
6. **Revisión de giro:** dale una vuelta completa al péndulo. Debe pasar los 360° sin tocar el carro, las tuercas de las ruedas ni el perfil.

> El rodamiento del encoder carga el péndulo: no le cuelgues masas grandes en la punta.

---

## 10. Riel elevado y finales de carrera

![Ensamble completo](img/ensamble/paso09.png)

1. Los dos extremos ya traen su base: el perfil queda a 80 mm de la mesa. (Las piezas sueltas `soporte_motor`, `soporte_encoder_x`, `pata` y `pata_home` siguen en `cad/stl/` para quien ya las imprimió.) Pon la cara frontal del perfil **5–10 mm fuera del borde de la mesa** para que el péndulo cuelgue por fuera, y fija las bases con prensas o tornillos para madera (Ø4.5).
2. Deja libre el frente en todo el recorrido.
3. **Final de carrera** (uno basta):
   - **Izquierdo** (lado motor, `X-`, PA5): va en el respaldo del `soporte_motor_home` con 2× M2×12 + tuerca, el botón hacia el centro. Mide el recorrido con el encoder x y pon la mitad en `X_SWITCH_IZQ` (negativa, en metros; con el prototipo final, 388.1 mm → −0.1941). Con él se hace el homing.
   - Cablea **C y NC**, no NO: el firmware espera el switch normalmente cerrado (cable roto = paro).
   - **Derecho** (opcional, `BL_T` IN, PB1): si lo pones, simétrico al izquierdo y `USAR_LIM_DER 1` en `firmware/include/config.h`. Sin él, ese lado lo cuidan el límite por software (`X_SUAVE`, ±150 mm), el encoder x y el tope de hule.
   - Los dos deben activarse antes de que la base del clamp toque una polea.
4. Topes de hule en los dos extremos: justo después del switch izquierdo y a ~255 mm del centro en el derecho.

---

## 11. Cableado

Sigue `docs/CONEXIONES.md`. Lo específico del ensamble:

Hay un diagrama con todos los conectores de la placa (Creality V4.2.2 con **STM32F103RCT6**). Resumen:

| Qué | Conector |
|---|---|
| Motor | `X` |
| Rojos (+5 V) de los **dos** encoders, unidos | `BL_T` V (5 V). **No** a `J1` V: da 3.3 V |
| Negros (0 V) de los **dos** encoders, unidos | `J1` G (3 pines junto a `X-`; atrás dice `V G S`) |
| Encoder θ: A / B / malla | `BL_T` OUT / `EXP1` pin 5 / `EXP1` pin 9. Con `TH_EXTI 0` (C12 y C13 quitados): `Y-` S / `Z-` S / `Z-` G |
| Encoder x: A / B / malla | `J1` S / `BL_T` IN / `BL_T` G |
| Switch izquierdo | `X-` |
| ESP32: GND / RX2 / TX2 | `EXP1` pin 9 / 3 / 4. **Alimentarlo con su propio cargador USB**, no del pin 10 |
| 24 V | Borne de entrada, con el paro en serie en el + |

1. **Antes de conectar:** identifica S y G de cada conector con el multímetro. Con la placa encendida, S da ≈ 3.3 V, G da 0 V y V da ≈ 5 V. El pin 1 de `EXP1` está marcado con ▲.
2. **Unir rojos y negros:** suelda los dos hilos a uno corto que vaya al pin, con termofit. No metas dos cables en el mismo pin del JST.
3. **Encoder θ** viaja con el carro: deja un lazo de cable con holgura para todo el recorrido y amárralo con cincho al carro. El cable sale hacia arriba y atrás, lejos del péndulo.
4. **Encoder x** y **motor**: amárralos al perfil.
5. **Malla** de los encoders a GND solo del lado de la placa.
6. **Ningún pin de señal tolera 5 V** (PB0 menos que ninguno): antes de conectar los encoders, aliméntalos con A y B sueltos y comprueba que no haya 5 V fijos en A ni en B (salida de colector abierto).
7. El **ESP32** se alimenta con su propio cargador USB: del pin 10 de `EXP1` hacía que el encoder θ perdiera cuentas (ver `docs/CONEXIONES.md`).

---

## 12. Revisión final antes de energizar

- [ ] El carro corre a mano de un extremo al otro sin trabarse y sin juego.
- [ ] El péndulo gira 360° libre.
- [ ] Al mover el carro a mano gira el eje del encoder x.
- [ ] La correa está tensa (4–5 mm de flecha), centrada y sin roces.
- [ ] Los prisioneros de las poleas tienen Loctite.
- [ ] El switch izquierdo se activa antes de que el clamp llegue a la polea del motor.
- [ ] El cable del encoder θ no se estira en los extremos.

Después sigue la **Puesta en marcha** de `firmware/README.md`: signo del encoder θ, homing, y comparación de `x_enc` con `x_pasos` con el comando `i`.

## 13. Medidas para el control

Mide y actualiza `python/parametros.py`:

- `m_var`: masa de la varilla en báscula.
- `L_var`: largo total de la varilla (0.15 m). `a_var`: hueco entre el eje y el extremo inferior (−0.0265 m con este cubo).
- `m_tip`, `L_tip`: el cubo con sus tornillos (17 g, centro de masa a 9.5 mm del eje).

Luego corre `python python/diseno_lqr.py` para regenerar `firmware/include/gains.h`. Más fácil: el botón **Calibrar** del dashboard (comando `y`) identifica la varilla y calcula las ganancias sin recompilar.
