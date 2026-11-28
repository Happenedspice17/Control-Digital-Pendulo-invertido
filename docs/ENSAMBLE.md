# Manual de ensamble

Péndulo invertido sobre carro: perfil 2020, NEMA 17 (LDO 42STH48), dos encoders E38S6G5 de 600 PPR (uno mide θ en el carro y otro mide x en la polea loca).

En las imágenes, **naranja** es lo que se coloca en ese paso, **beige** son las piezas impresas que ya están puestas, **azul** son los encoders y **gris o negro** es el hardware comprado. Las vistas explotadas separan las piezas para que se vea el orden; al armarlas van juntas.

Orientación usada en todo el manual:

- **Frente:** el lado del perfil donde corre el carro y cuelga el péndulo.
- **Atrás:** el lado opuesto, donde van el motor, la polea loca y los dos encoders.
- **Izquierda (−x):** el extremo del motor. **Derecha (+x):** el extremo del encoder x.

---

## 0. Antes de empezar

### Herramientas

- Llaves Allen de 2, 2.5, 3 y 4 mm.
- Desarmador plano chico, para los prisioneros del acople si son ranurados.
- Calibrador (vernier) y una regla metálica o escuadra.
- Prensa de banco, o un tornillo largo M8 con tuercas y arandelas, para meter los rodamientos.
- Segueta y lima, para cortar la varilla y los ejes.
- Loctite 243 (azul), para los prisioneros de las poleas y los acoples.
- Broca de 3 mm y de 5 mm, solo para repasar agujeros si salieron cerrados.

### Piezas impresas (PETG)

| Pieza | Cant. | Dónde va |
|---|---|---|
| `carro` | 1 | Placa que corre sobre el perfil; lleva los rodamientos del pivote |
| `soporte_u` | 2 | Sostiene cada encoder: uno en el carro (θ), otro en el soporte x |
| `base_clamp` | 1 | Repisa dentada bajo el carro donde se prensa la correa |
| `clamp_correa` | 1 | Tapa que prensa la correa contra la `base_clamp` |
| `cubo` | 1 | Une el eje del pivote con la varilla del péndulo |
| `soporte_motor` | 1 | Extremo izquierdo, detrás del perfil |
| `soporte_encoder_x` | 1 | Extremo derecho, detrás del perfil; también es el tensor |

### Hardware comprado

| Pieza | Cant. | Nota |
|---|---|---|
| Perfil 2020 V-slot | 1 | Ver el largo en el paso 9 |
| Ruedas V Ø24 (Chiron) | 4 | Con sus rodamientos |
| Rodamientos 608ZZ | 4 | 2 en el carro y 2 en el soporte x |
| Eje liso Ø8 × 60 mm | 1 | Pivote del péndulo |
| Eje liso Ø8 × 55 mm | 1 | Polea loca. Liso, **no** husillo |
| *(alternativa a los dos ejes)* | 2 | Tornillo M8 × 70 cuerda parcial (DIN 931), cabeza cortada; ver nota abajo |
| Acople flexible 6 ↔ 8 mm, Ø19 × 25 | 2 | De preferencia helicoidal |
| Encoder E38S6G5-600B-G24N | 2 | |
| Polea GT2 20T, barreno 5 mm | 1 | En el motor (Chiron) |
| Polea GT2 20T **dentada**, barreno 8 mm | 1 | Polea loca / encoder x |
| Correa GT2 6 mm cerrada | 1 | Ver su largo en el paso 9 |
| Motor LDO 42STH48 | 1 | |
| Varilla Ø8 × 400 mm | 1 | Aluminio o husillo Z del Chiron |

> **Ejes con tornillo M8.** Corta la cabeza de un M8 × 70 de cuerda parcial: quedan 48 mm lisos y 22 mm de rosca. Córtalo a 60 mm (pivote) o 55 mm (polea loca). La parte **lisa** va en los rodamientos, el cubo y la polea; la **rosca** queda dentro del acople. Mide el cuerpo liso con calibrador: debe dar ≥ 7.95 mm. Los tornillos de rosca rolada traen el cuerpo adelgazado (~7.2 mm) y no sirven.

### Tornillería

| Tornillo | Cant. | Uso |
|---|---|---|
| M5 × 30 cabeza botón (ISO 7380) | 4 | Ejes de las ruedas |
| Separador 6 mm (ID 5) | 4 | Entre rueda y carro |
| Arandela M5 | 4 | Junto al separador |
| Tuerca M5 (de preferencia con nylon) | 4 | Al frente del carro |
| M5 × 10 + tuerca T para 2020 | 4 | Soportes de los extremos al perfil |
| M3 × 8 | 6 | Encoders a los soportes U (3 por encoder) |
| M3 × 10 | 4 | Motor al soporte |
| M3 × 12 | 4 | Clamp de correa |
| M3 × 16 | 6 | U θ al carro (4) y base del clamp (2) |
| M3 × 20 + tuerca M3 | 2 + 2 | Cubo del péndulo |
| M3 × 25 | 4 | U x al soporte del encoder x |

### Revisiones antes de armar

1. **Encoders.** Mide con calibrador el escalón del frente (debe ser Ø20 × 5 mm) y la posición de los agujeros M3. Las ranuras del soporte U cubren círculos de Ø26 a Ø34. Si tu encoder trae otra medida, cambia `enc_pcd` o `enc_boss` en `cad/pendulo.scad` y vuelve a imprimir el `soporte_u`.
2. **Ruedas.** Mide la distancia entre centros de las ruedas de arriba y de abajo en el carro original del Chiron. El diseño usa 39.6 mm (`r_rueda = 9.8`). Las ranuras de abajo dan ±2 mm de ajuste.
3. **Asientos de 608ZZ.** Prueba un rodamiento en cada asiento. Debe entrar a presión firme con la prensa, no a mano. Si queda flojo, una gota de Loctite 641 o una vuelta de cinta Kapton. Si no entra, lija el asiento por dentro, poco a poco.
4. **Agujeros M3 de 2.8 mm** (en las U, la base del clamp y el cubo) son para que el tornillo se rosque en el plástico. Mete y saca cada tornillo una vez antes del montaje final para formar la rosca.
5. **Agujeros de paso** (3.4 mm para M3, 5.2 mm para M5): si salieron cerrados por la impresión, repásalos con la broca a mano.

---

## 1. Rodamientos del carro

![Rodamientos en el carro](img/ensamble/paso01.png)

1. Coloca el `carro` con la cara lisa (la que va hacia el perfil) sobre la mesa. El cilindro grande queda hacia arriba: ese es el frente.
2. El asiento tiene dos escalones: uno se abre por la cara lisa y otro por la punta del cilindro. Entre los dos hay un reborde que sirve de tope.
3. Mete el primer 608ZZ por la **cara lisa** hasta que asiente contra el reborde. Empuja **solo sobre el anillo exterior**, con un dado de 22 mm o una arandela grande en la prensa. Si empujas el anillo interior, dañas el rodamiento.
4. Voltea el carro y mete el segundo 608ZZ por la **punta del cilindro**, igual, hasta el tope.
5. Pasa el eje de Ø8 × 60 por los dos rodamientos: debe entrar sin forzar y girar libre. Si se atora, los rodamientos no quedaron alineados; sácalos y vuelve a meterlos derechos.

---

## 2. Ruedas del carro

![Ruedas, separadores y tornillos](img/ensamble/paso02.png)

Las ruedas van por la **cara lisa** (atrás del carro, hacia el perfil). Los tornillos entran **desde atrás de la rueda** y la tuerca queda al frente. Así la punta del tornillo no pega con los soportes de los extremos.

1. Para cada una de las 4 ruedas, arma la pila en este orden: tornillo M5 × 30 de cabeza botón → rueda → separador de 6 mm → arandela M5 → agujero del carro → tuerca M5 al frente.
2. **Ruedas de arriba** (agujeros redondos): aprieta firme.
3. **Ruedas de abajo** (agujeros en ranura): deja la tuerca floja por ahora. El ajuste se hace en el paso 10, ya montado en el perfil.
4. Revisa que cada rueda gire libre y sin cabeceo.

---

## 3. Encoder θ en su soporte U

![Encoder atornillado al soporte U](img/ensamble/paso03.png)

Este paso se hace **antes** de montar la U en el carro: ya montada no hay acceso a estos tornillos.

1. Toma un `soporte_u`. La pared con el agujero grande es donde se apoya el encoder; las dos paredes laterales son las que se atornillan al carro.
2. Apoya el frente del encoder contra la pared, por **fuera** de la U. El escalón de Ø20 entra en el agujero central.
3. Gira el encoder hasta que sus agujeros M3 coincidan con las tres ranuras. Pon el cable hacia abajo o hacia un lado, donde no estorbe al recorrido.
4. Atornilla 3 × M3 × 8 desde **dentro** de la U hacia el encoder. Aprieta suave: la rosca del encoder es de aluminio y poco profunda.
5. Mete el lado de **6 mm** del acople flexible en el eje del encoder, hasta que toque el escalón, y retíralo 1 mm. Pon Loctite 243 en el prisionero y apriétalo sobre la parte plana del eje.

---

## 4. Eje del pivote y encoder θ en el carro

![Eje del pivote y soporte U con encoder](img/ensamble/paso04.png)

1. Mete el eje de Ø8 × 60 desde el **frente** del carro, por los dos rodamientos.
2. Déjalo así: **≈ 13.5 mm** salido por atrás (cara lisa) y **≈ 24.5 mm** salido por el frente (punta del cilindro). Mide con el calibrador.
3. Acerca la U con el encoder por atrás del carro. El lado de 8 mm del acople entra en el eje. Las paredes laterales de la U quedan a los lados del eje, arriba de las ruedas.
4. Atornilla la U con 4 × M3 × 16 desde el **frente** del carro: pasan por los 4 agujeros que rodean el cilindro y se roscan en las paredes de la U.
5. Por las aberturas de arriba o abajo de la U, aprieta el prisionero del lado de 8 mm del acople, con Loctite 243.
6. **Revisión:**
   - Debe quedar 0.5 a 1 mm entre el acople y el rodamiento. Usa una tarjeta como galga. Si el acople toca el rodamiento, frena el eje.
   - Gira el eje con los dedos: debe girar libre y sin cabeceo, y el acople no debe quedar doblado.
   - Si el acople se ve torcido, afloja la U, céntrala y vuelve a apretar.

---

## 5. Base del clamp y cubo del péndulo

![Base del clamp atrás y cubo al frente](img/ensamble/paso05.png)

### Base del clamp

1. La `base_clamp` va en la **cara lisa** del carro, abajo y al centro. La cara dentada queda hacia **arriba**.
2. Atorníllala con 2 × M3 × 16 desde el **frente** del carro: son los dos agujeros de abajo, a los lados del centro.

### Cubo

1. El `cubo` tiene dos ranuras. La de abajo aprieta el eje del pivote y la de arriba aprieta la varilla.
2. Mete una tuerca M3 en cada alojamiento hexagonal y pasa los 2 × M3 × 20 desde el otro lado sin apretar.
3. Mete el cubo en el eje por el frente. Deja **1 mm** entre el cubo y la punta del cilindro del carro (otra vez la tarjeta). Aprieta el tornillo de abajo.
4. **La varilla se coloca hasta el paso 11**, ya con el carro en el perfil, para no golpearla mientras armas.

> Si con el uso aparece juego axial (el eje se desliza hacia adelante o atrás), pon entre el cubo y el rodamiento un espaciador que toque **solo el anillo interior** (arandela de 8 × 12 × 1 mm). Una arandela M8 normal roza el anillo exterior y frena el eje.

---

## 6. Soporte del motor

![Motor en su soporte](img/ensamble/paso06.png)

1. El `soporte_motor` tiene una cara plana (frente, la que da hacia la polea) y unas costillas en la otra (atrás). El motor va por atrás, entre las costillas.
2. Presenta el motor por atrás con el conector hacia abajo o hacia afuera del riel. El cubo de centrado del motor entra en el agujero grande.
3. Atornilla con 4 × M3 × 10 desde el frente.
4. Pon la polea GT2 20T (barreno 5 mm) en el eje del motor, del lado del frente. **Centra sus dientes a 10 mm del frente del soporte**: ese es el plano de la correa (el centro del perfil). Loctite 243 en los prisioneros; uno debe ir sobre la parte plana del eje.

---

## 7. Soporte del encoder x (polea loca y tensor)

![Soporte del encoder x explotado](img/ensamble/paso07.png)

1. Mete 2 × 608ZZ en el bloque del `soporte_encoder_x`, igual que en el paso 1: uno por la cara del frente y otro por la cara trasera del bloque, empujando solo el anillo exterior.
2. Mete el eje de Ø8 × 55 desde el **frente** y deja ≈ 18 mm salidos por el frente.
3. Pon la polea GT2 20T **dentada** de 8 mm en esa punta, con los dientes **centrados a 10 mm del frente del soporte**, igual que la del motor. Entre la polea y el rodamiento debe quedar un hueco de ~2 mm. Loctite 243 en los prisioneros.
4. Arma el segundo encoder en el otro `soporte_u`, igual que en el paso 3, con su acople.
5. Acerca la U con el encoder por atrás del bloque. El lado de 8 mm del acople entra en el eje.
6. Atornilla con 4 × M3 × 25 desde el **frente** del soporte. Las cabezas quedan metidas en los avellanados.
7. Aprieta el prisionero del lado de 8 mm del acople y revisa lo mismo que en el paso 4: debe haber hueco entre el acople y el rodamiento, la polea debe girar libre y el acople no debe quedar doblado.

---

## 8. Correa y clamp

![Correa prensada entre base y clamp](img/ensamble/paso08.png)

La correa es un lazo cerrado y **no se corta**: el tramo de arriba se prensa en el carro.

1. Pasa la correa por las dos poleas (dientes de la correa hacia adentro, contra las poleas). Esto se hace en el paso 10, ya con todo en el perfil; aquí solo se explica el prensado.
2. Con el carro al centro, el tramo de **arriba** pasa por encima de la `base_clamp`. Los dientes de la correa encajan en las ranuras de la base.
3. Pon el `clamp_correa` encima y aprieta los 4 × M3 × 12 **en cruz y poco a poco**, para que prense parejo.
4. El tramo de **abajo** pasa libre por debajo de la base: no debe rozar.
5. Revisa que la correa no quede torcida y que corra recta, centrada en el perfil.

---

## 9. Largo del perfil y de la correa

Antes de fijar los soportes hay que cuadrar tres medidas: la correa cerrada, la distancia entre poleas y el recorrido.

1. **Largo de la correa.** Cuenta los dientes y multiplica por 2 mm (o mide el lazo estirado y multiplica por 2).
2. **Distancia entre centros de poleas** que da esa correa con dos poleas de 20 dientes:

   `C = (L_correa − 40 mm) / 2`

   Ejemplo: una correa de 1160 mm da C = 560 mm.
3. **C debe ser ≥ 550 mm** para tener ±250 mm de recorrido hasta los finales de carrera. El modelo se revisó hasta ±256 mm; a 257 mm la base del clamp ya pega con la polea. Si tu correa da menos de 550 mm, consigue una más larga o reduce `X_SWITCH_IZQ` y `X_SUAVE` en el firmware.
4. **Largo del perfil:** debe ser al menos igual a C. Los ejes de las poleas quedan aproximadamente en los extremos del perfil. Los soportes se atornillan a 14 y 34 mm hacia adentro de cada eje de polea.
5. El tensor da ±5 mm. Por eso los soportes se fijan con C unos 3 mm **menor** al calculado, y luego se tensa.

---

## 10. Montaje en el perfil

![Soportes de los extremos en el perfil](img/ensamble/paso10.png)

1. Mete **4 tuercas T** en la ranura **trasera** del perfil, 2 en cada extremo. Si son de deslizar, entran por la punta antes de que nada estorbe.
2. **Carro:** deslízalo por una punta del perfil, con las ruedas en las ranuras V de arriba y de abajo y el cilindro del pivote hacia el frente.
3. **Ajuste de las ruedas de abajo:** con las tuercas flojas, empuja cada rueda de abajo hacia arriba, contra el perfil, hasta que el carro **no tenga juego** al jalarlo arriba y abajo. Aprieta la tuerca.
   - Prueba: el carro debe correr todo el perfil sin trabarse y sin cabeceo. Debes poder girar cada rueda con el dedo con un poco de resistencia.
   - Si se traba, aflojaste demasiado poco: baja un poco la rueda y repite.
4. **Soporte del motor:** en el extremo izquierdo, por atrás del perfil, con 2 × M5 × 10 en las tuercas T. El eje del motor queda en la punta del perfil. Escuadra el soporte con el perfil antes de apretar.
5. **Soporte del encoder x:** en el extremo derecho, igual, con 2 × M5 × 10 en sus ranuras, **sin apretar**. Ponlo lo más hacia adentro que dejen las ranuras.
6. **Correa:** pásala por las dos poleas y préndela en el carro como en el paso 8.
7. **Tensado:** jala el soporte del encoder x hacia afuera hasta que la correa quede tensa. Presionado con un dedo a la mitad del tramo, debe bajar unos 3–4 mm. Aprieta los 2 × M5.
8. **Alineación:** mira la correa desde arriba. Debe correr centrada en las dos poleas y paralela al perfil, sin subirse a las pestañas. Si se va hacia un lado, ajusta la posición de la polea de ese lado en su eje.

---

## 11. Varilla del péndulo

![Ensamble completo](img/ensamble/paso09.png)

1. Corta la varilla a 400 mm y quita la rebaba con la lima.
2. Métela en el agujero de arriba del cubo hasta el fondo (entra 36 mm) y aprieta el tornillo de arriba.
3. La varilla debe quedar **perpendicular al eje**. Revísala con una escuadra en dos direcciones.
4. **Revisión de giro:** dale una vuelta completa al péndulo. Debe pasar libre los 360°, sin tocar el carro, el perfil ni la correa.

---

## 12. Riel elevado y finales de carrera

1. Con la varilla de 400 mm, la punta queda ~370 mm debajo del centro del perfil al colgar. Monta el perfil con su centro a **≥ 420 mm** sobre la mesa o la base. Usa patas firmes en los dos extremos: cualquier vibración del riel la lee el encoder.
2. El frente (lado del péndulo) debe quedar libre en todo el recorrido.
3. **Finales de carrera** (no tienen pieza impresa; usa los soportes de los switches del Chiron con tuercas T en la ranura del frente o la de arriba):
   - **Izquierdo** (lado motor, entrada PA5): colócalo para que se active con el **centro del carro a ~250 mm** del centro del perfil. Mide la distancia real y escríbela en `X_SWITCH_IZQ` (negativa, en metros) en `firmware/include/config.h`.
   - **Derecho** (lado encoder x, entrada PB1): simétrico, a ~250 mm del centro.
   - Los dos deben activarse **antes** de que la base del clamp toque una polea (256 mm).
4. Pon los topes de goma en los extremos, justo después de los switches.

---

## 13. Cableado

Sigue [`CONEXIONES.md`](CONEXIONES.md). Lo específico del ensamble:

1. **Encoder θ** (viaja con el carro): deja un lazo de cable con holgura para todo el recorrido (~550 mm) y amárralo con cincho a una pared de la U, para que el jalón no llegue al encoder. El lazo no debe cruzar el plano del péndulo (frente).
2. **Encoder x** y **motor** quedan fijos atrás: amárralos al perfil.
3. **Malla** de los dos encoders a GND solo del lado de la placa.
4. **PB0 no tolera 5 V**: antes de conectar el encoder x, haz la prueba de colector abierto de `CONEXIONES.md`.

---

## 14. Revisión final antes de energizar

- [ ] El carro corre a mano de un switch al otro sin trabarse y sin juego.
- [ ] El péndulo gira 360° libre y no tiene juego axial.
- [ ] Al mover el carro a mano gira la polea loca, y con ella el eje del encoder x.
- [ ] La correa está tensa, centrada en las dos poleas y sin roces.
- [ ] Ningún acople roza su rodamiento.
- [ ] Todos los prisioneros tienen Loctite.
- [ ] Los switches se activan antes de que la base del clamp llegue a una polea.
- [ ] El cable del encoder θ no se estira al llegar a los extremos.

Después sigue la **Puesta en marcha** de [`firmware/README.md`](../firmware/README.md): signo del encoder θ, homing, y comparación de `x_enc` con `x_pasos` con el comando `i`.

## 15. Medidas para el control

Ya armado, mide y actualiza `matlab/parametros.m` antes de calcular el LQR:

- `m_var`: masa de la varilla en báscula. Si usas el husillo Z, pesa ~130 g.
- `L_var`: largo desde el **eje del pivote** hasta la punta (≈ 408 mm con este cubo).
- `m_tip`, `L_tip`: si agregas masa en la punta.
- La masa del cubo y los tornillos (~15–20 g a pocos mm del eje) se puede sumar como `m_tip` con `L_tip` pequeño.

Luego corre `diseno_lqr.m` para regenerar `firmware/include/gains.h`.
