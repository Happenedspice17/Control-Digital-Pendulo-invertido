#pragma once

// ---- Pines Creality 4.2.2 (Marlin pins_CREALITY_V4.h) ----
#define PIN_STEP      PC2        // X_STEP
#define PIN_DIR       PB9        // X_DIR
#define PIN_EN        PC3        // enable común, activo en LOW
#define PN_STEP       PC_2
#define PN_DIR        PB_9

#define PIN_ENC_A     PA6        // Y_STOP  -> TIM3_CH1
#define PIN_ENC_B     PA7        // Z_STOP  -> TIM3_CH2
#define PIN_LIM_IZQ   PA5        // X_STOP
#define PIN_LIM_DER   PB1        // BL_T OUT (pin 1 de J8); con TH_EXTI 1 lo usa el encoder θ
#define USAR_LIM_DER  0          // 1 si conectas el switch derecho (sin él, la entrada flota = activa)
#define LIM_ACTIVO    HIGH       // switch NC a GND: presionado/cable roto = HIGH

#define PIN_HOTEND    PA1        // se fuerzan a LOW
#define PIN_CAMA      PA2
#define PIN_FAN       PA0

#define PIN_RX        PA10       // USART1 -> CH340 (USB)
#define PIN_TX        PA9
#define BAUD          115200

#define PIN_ESP_RX    PB11       // USART3, conector de pantalla (DWIN)
#define PIN_ESP_TX    PB10
#define BAUD_ESP      460800

// ---- Mecánica ----
#define PASOS_REV     200
#define MICROPASOS    16         // fijo en 4.2.2 (standalone)
#define DIENTES       20
#define PASO_CORREA   0.002f
#define PASOS_M       (PASOS_REV * MICROPASOS / (DIENTES * PASO_CORREA))
#define MOTOR_SIGNO   -1         // invertir si +x va al lado contrario

// ---- Encoder ----
#define ENC_PPR       600        // E38S6G5-600B-G24N
#define ENC_CPR       (4 * ENC_PPR)
#define ENC_SIGNO     -1         // colgando: punta hacia +x -> th de 180 a ~170; acelerar a +x -> th a -170
#define TH_EXTI       1          // 1: θ por interrupciones en PB1 (BL_T OUT) y PB14 (EXP1 pin 5), sin el filtro RC
                                 // 0: θ por TIM3 en Y-/Z- (PA6/PA7): requiere quitar C12 y C13
#define PIN_TH_A      PB1
#define PIN_TH_B      PB14
#define PN_TH_A       PB_1
#define PN_TH_B       PB_14

// ---- Encoder x (es la polea loca: GT2 en su eje) ----
#define USAR_ENC_X    1          // 0 = x por pasos del motor
#define PIN_ENCX_A    PA4        // conector filamento (runout)
#define PIN_ENCX_B    PB0        // BL_T IN (pin 3 de J8, directo al MCU según el esquemático)
#define PN_ENCX_A     PA_4
#define PN_ENCX_B     PB_0
#define ENCX_SIGNO    -1         // invertir si x del encoder va contra x por pasos
#define ENCX_DIENTES  20         // dientes de la polea en el encoder x
#define ENCX_M        (4 * ENC_PPR / (ENCX_DIENTES * PASO_CORREA))   // 60000 cuentas/m
#define X_DESVIO      0.005f     // m, encoder vs pasos -> pasos perdidos

// ---- Control ----
#define STEP_TICK_HZ  100000     // máx. 50 kpasos/s = 0.625 m/s
#define A_MAX         10.0f      // m/s^2; con 15 el motor perdió pasos ante un golpe (FALLA); 9.6 probado sin perder
#define V_MAX         0.6f       // m/s
#define A_FRENO       3.0f       // m/s^2 al detenerse fuera de BALANCE
#define FC_A          1.5f       // m/s^2, compensación de fricción del pivote (0 = sin compensar)
#define FC_WD         0.1f       // rad/s, abajo de esto no compensa
#define X_SUAVE       0.15f      // m, límite por software desde el centro (+34 mm de frenado < 194 mm)
#define ANG_ARMAR     0.087f     // rad (5°) entra a BALANCE
#define T_ARMAR_MS    3000       // ms derecho y quieto antes de entrar a BALANCE
#define ANG_CAIDA     0.52f      // rad (30°) sale de BALANCE
#define N_VEL         5          // ventana derivada theta
#define TAU_W         0.004f     // s filtro omega

// ---- Swing-up (comando e con el péndulo colgando; ver python/swingup.py) ----
#define SU_KE         3.0f       // ganancia sobre la energía
#define SU_E0         30.0f      // 1/s², energía extra abajo (baja lineal a 0 arriba): la fricción del pivote se come ~15 por medio columpio
#define SU_AMAX       4.0f       // m/s^2, aceleración máx. para bombear
#define SU_KX         20.0f      // 1/s^2, resorte que lo mantiene al centro
#define SU_KV         4.0f       // 1/s, amortiguador del carro
#define SU_WMIN       0.5f       // rad/s: abajo de esto no cambia el signo (quita la vibración inicial)
#define SU_ANG        0.35f      // rad (20°): entra el LQR
#define SU_CAP        0.12f      // m: solo atrapa si |x + SU_TV·v| < SU_CAP (si no, espera el siguiente columpio)
#define SU_TV         0.0f       // s
#define SU_XMAX       0.14f      // m: si se pasa, aborta (riel ±0.194, frena en 12 mm)
#define SU_T_MS       20000      // ms sin subir -> aborta

// ---- Identificación de la varilla (comando y, botón Calibrar del dashboard) ----
#define ID_AMP        0.01f      // m, amplitud del vaivén (columpio de ~30°; con 2 cm llega a ~60°)
#define ID_F0         0.5f       // Hz, barrido de ID_F0 a ID_F1 (pasa por la frecuencia natural colgando)
#define ID_F1         3.0f
#define ID_T          10.0f      // s de barrido
#define ID_T_LIBRE    6.0f       // s de oscilación libre al final (fricción)
#define ID_XMAX       0.06f      // m, si se pasa aborta

// ---- Homing ----
#define USAR_HOMING   1
#define V_HOMING      0.05f      // m/s
#define HOMING_MAX    0.45f      // m, si avanza esto sin tocar el switch -> FALLA
#define X_SWITCH_IZQ  -0.1941f   // m, switch respecto al centro: recorrido medido 388.1 mm

// ---- Referencia tipo demo MathWorks ----
#define REF_AMP       0.04f      // m
#define REF_T         8.0f       // s
#define REF_V         0.03f      // m/s, rampa: la referencia va y viene entre ±REF_AMP a esta velocidad
#define RAMPA_AMP     0.08f      // m, la rampa va y viene ±8 cm (la onda sigue en ±REF_AMP)
#define FF_T          1.0f       // s, duración del cambio de referencia con feedforward (0 = escalón sin feedforward)

#define TELEM_DIV     10         // telemetría USB a CTL_HZ/TELEM_DIV (50 Hz)
#define TELEM_DIV_ESP 5          // telemetría ESP32 (100 Hz)
