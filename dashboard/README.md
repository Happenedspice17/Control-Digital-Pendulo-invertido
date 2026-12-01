# Dashboard (USB)

Página única que lee la Creality por el cable USB con Web Serial. El control corre en la placa; el dashboard nunca entra al lazo.

## Uso

Con la Creality conectada a la PC, abrir `dashboard/index.html` con doble clic en **Chrome o Edge**, tocar «toca aquí para conectar USB» y elegir el puerto de la Creality (USB-SERIAL CH340). Cerrar antes el monitor serie de PlatformIO: el puerto solo lo puede usar uno. Telemetría a 50 Hz.

## Qué tiene

- Estado, θ, x, a en grande
- «Qué está pasando»: explica el estado actual y, si hay FALLA, la causa
- Ley de control en vivo (cuánto pide cada término de K) y plano de fase θ–ω con la energía del swing-up
- «¿Cómo funciona?»: diagrama, modelo con los α y β actuales, LQR, swing-up, calibración y seguridad
- Checklist «Arranque desde cero» para el día de la demo
- Referencias: onda cuadrada (`w`), rampa ±8 cm con feedforward (`v`), centro y a mano
- «Habilitar / Subir» empieza a grabar y «DESHABILITAR» detiene; «Exportar» baja la corrida (CSV) con un script de Python o MATLAB: polos, θ/a, LQR continuo y discreto, lugar de las raíces, Bode, respuestas y real contra simulación
- Gráficas en vivo (10 s): θ, x vs x_ref, a
- Ganancias K editables en vivo, slider de referencia, log de mensajes de la placa

> El paro de emergencia **físico** sigue siendo obligatorio.

## Calibrar varilla

Al cambiar la varilla o la masa de la punta: dejarla colgando quieta y tocar **Calibrar** (~1 min).

1. El dashboard pone el encoder en cero (`c`), hace homing (`h`) y espera a que la varilla quede quieta.
2. La Creality mece la varilla ±1 cm con un barrido de 0.5 a 3 Hz durante 10 s y la deja oscilar libre 6 s (comando `y`, estado IDENT).
3. El navegador identifica α, β y la fricción del pivote por mínimos cuadrados (igual que `python/identificar.py`), diseña el LQR (igual que `python/diseno_lqr.py`), escala `FC_A` y `SU_E0` con la fricción medida y busca las ganancias del swing-up simulando el firmware con el modelo identificado.
4. **Probar** lo manda a la Creality hasta que se reinicie; **Guardar** además lo guarda en ese navegador y lo manda cada vez que se conecta o la Creality reinicia. **De fábrica** borra lo guardado y regresa a los valores compilados.
