# Dashboard (USB)

[← Volver al README principal](../README.md) · [Firmware](../firmware/README.md)

Página única que lee la Creality por el cable USB con Web Serial. El control corre en la placa; el dashboard nunca entra al lazo.

**Índice:** [Uso](#uso) · [Qué tiene](#qué-tiene) · [Calibrar varilla](#calibrar-varilla)

## Uso

Con la Creality conectada a la PC, abrir `dashboard/index.html` con doble clic en **Chrome o Edge**, tocar «toca aquí para conectar USB» y elegir el puerto de la Creality (USB-SERIAL CH340). Cerrar antes el monitor serie de PlatformIO: el puerto solo lo puede usar uno. 460800 baud, telemetría a 100 Hz.

## Qué tiene

- Estado, θ, x, a en grande
- **☀ / A+** (arriba): fondo claro para proyector y letra 125 / 150 %; se recuerda en ese navegador
- «Qué está pasando»: explica el estado actual y, si hay FALLA, la causa
- Ley de control en vivo (cuánto pide cada término de K) y plano de fase θ–ω con la energía del swing-up
- «¿Cómo funciona?»: enlace a la explicación completa para compartir (https://claude.ai/artifact/5sUAgEh1iDtpwA9E1yMZru); el dashboard queda solo para operar
- Checklist «Arranque desde cero» para el día de la demo
- Referencias: onda cuadrada (`w`), rampa ±8 cm con feedforward (`v`), centro y a mano
- «Habilitar / Subir» empieza a grabar y «DESHABILITAR» detiene; «Exportar» baja la corrida (CSV) con un script de Python o MATLAB: polos, θ/a, LQR continuo y discreto, lugar de las raíces, Bode, respuestas y real contra simulación
- Gráficas en vivo (10 s): θ, x vs x_ref, a
- Ganancias K editables en vivo (la placa rechaza las inestables), slider de referencia, log de mensajes de la placa
- **Rutinas** y **Show completo**: looping, baile, traslado rápido, golpe programado, bajarlo
- **Diagnóstico**: tiempos de `control()`, ciclos y líneas perdidas, cuentas ilegales, perturbación estimada, golpes detectados y el cambio observador / derivada en vivo
- **Medir el lazo**: Bode real por inyección contra el modelo, con cruce y márgenes de fase y de retardo
- **Probar el motor**: barrido de aceleración y velocidad; propone y guarda la envolvente `M`
- **Autoajuste**: prueba 9 pesos del LQR balanceando y se queda con el de menor costo medido
- **Caja negra**: los últimos 3.5 s a 500 Hz, gráfica y CSV
- **Gemelo digital**: θ del modelo integrado con la aceleración medida, encima de θ real
- **Matrices del control**: A, B, A_d, B_d (2 ms), K de la placa, P de Riccati, L del observador y la matriz de controlabilidad, recalculadas con los α, β actuales; polos sin control y de lazo cerrado (z, s, ω_n, ζ)
- **Retardo en vivo**: deslizador 0–60 ms (`T`) que retrasa la aceleración aplicada; tiembla desde ~25 ms y se cae cerca de 40–45 ms (margen de retardo calculado ~35 ms)
- **Reto de empujones**: califica cada empujón (ω pico, tiempo de recuperación, recorrido del carro) con tabla de récords; +100 si lo atrapa el rescate
- **Prueba estadística**: N vueltas automáticas de swing-up, golpe de 2 rad/s, traslado y bajarlo; tasa de éxito, promedio ± desviación y CSV para el reporte
- **Rescate** on/off y «Golpe fuerte» en Rutinas

> El paro de emergencia **físico** sigue siendo obligatorio.

## Calibrar varilla

Al cambiar la varilla o la masa de la punta: dejarla colgando quieta y tocar **Calibrar** (~1 min).

1. El dashboard pone el encoder en cero (`c`), hace homing (`h`) y espera a que la varilla quede quieta.
2. La Creality mece la varilla ±1 cm con un barrido de 0.5 a 3 Hz durante 10 s y la deja oscilar libre 6 s (comando `y`, estado IDENT).
3. El navegador identifica α, β y la fricción del pivote por mínimos cuadrados (igual que `python/identificar.py`), diseña el LQR (igual que `python/diseno_lqr.py`), escala `FC_A` y `SU_E0` con la fricción medida y busca las ganancias del swing-up simulando el firmware con el modelo identificado.
4. **Probar** lo manda a la Creality hasta que se reinicie; **Guardar** además lo guarda en ese navegador y lo manda cada vez que se conecta o la Creality reinicia. **De fábrica** borra lo guardado y regresa a los valores compilados.
