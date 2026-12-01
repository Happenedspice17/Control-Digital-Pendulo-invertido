#include <Arduino.h>
#include "config.h"
#include "gains.h"

#define EX_MAX 0.10f

enum Estado : uint8_t { INACTIVO, HOMING, LISTO, BALANCE, FALLA, SUBIR, IDENT };
static const char *NOMBRE[] = {"INACTIVO", "HOMING", "LISTO", "BALANCE", "FALLA", "SUBIR", "IDENT"};

HardwareSerial usb(PIN_RX, PIN_TX);
static Estado est = INACTIVO;
static bool telem = false;
static uint32_t lineasPerdidas = 0;

// Arma cada línea completa; con el motor activo la manda solo si cabe en el búfer de TX (nunca bloquea el lazo)
class Salida : public Print {
  uint8_t b[128];
  uint8_t n = 0;

 public:
  size_t write(uint8_t c) override {
    if (n < sizeof(b)) b[n++] = c;
    if (c == '\n') {
      if (est == INACTIVO || est == FALLA || usb.availableForWrite() >= n) usb.write(b, n);
      else lineasPerdidas++;
      n = 0;
    }
    return 1;
  }
} ser;
HardwareTimer *tStep, *tCtl;

volatile int32_t sps = 0;
volatile int32_t posPasos = 0;
volatile int32_t encX = 0;
volatile bool tickCtl = false;
volatile uint32_t ticksPerdidos = 0;
volatile uint16_t sinCtl = 0;      // ticks de TIM2 desde el último control()
volatile bool ctlMuerto = false;
static uint32_t ctlUsMax = 0, ctlUsSum = 0, ctlN = 0;

static const float TS = 1.0f / CTL_HZ;
static const int32_t FRENO_TICK = (int32_t)(A_MAX * PASOS_M / STEP_TICK_HZ);   // Δpasos/s por tick al frenar
static bool conCero = false, ondaCuad = false, rampa = false;
static float K[4] = {K_LQR[0], K_LQR[1], K_LQR[2], K_LQR[3]};
// Lo que depende de la varilla: P<valores> los cambia en vivo (la calibración del dashboard los manda)
enum { P_ALPHA, P_BETA, P_FCA, P_E0, P_KE, P_AMAX, P_KX, P_KV, P_CAP, N_P };
static const float P_DEF[N_P] = {ALPHA_P, BETA_P, FC_A, SU_E0, SU_KE, SU_AMAX, SU_KX, SU_KV, SU_CAP};
static float prm[N_P] = {ALPHA_P, BETA_P, FC_A, SU_E0, SU_KE, SU_AMAX, SU_KX, SU_KV, SU_CAP};
static float iX = 0;   // integral del error de x (PID)
static uint8_t fHoming = 0;
static float xHoming = 0, xObj = 0;
static bool jog = false, volver = false;
static float v = 0, a = 0, xr = 0, w = 0, th = 0, x = 0;
static float xRef = 0, xA = 0, xB = 0;   // feedforward: xr va de xA a xB en FF_T s
static uint32_t tFF = 0;
static int32_t encTot = 0;
static int32_t hist[N_VEL + 1];
static uint8_t hIdx = 0;
static float sgSu = 1;
static uint32_t tSubir = 0, tArmar = 0, nCtl = 0, tRef0 = 0, tId = 0;

extern "C" void SystemClock_Config(void) {
  RCC_OscInitTypeDef osc = {};
  RCC_ClkInitTypeDef clk = {};
  osc.OscillatorType = RCC_OSCILLATORTYPE_HSE;
  osc.HSEState = RCC_HSE_ON;
  osc.HSEPredivValue = RCC_HSE_PREDIV_DIV1;
  osc.PLL.PLLState = RCC_PLL_ON;
  osc.PLL.PLLSource = RCC_PLLSOURCE_HSE;
  osc.PLL.PLLMUL = RCC_PLL_MUL9;
  if (HAL_RCC_OscConfig(&osc) != HAL_OK) Error_Handler();
  clk.ClockType = RCC_CLOCKTYPE_HCLK | RCC_CLOCKTYPE_SYSCLK | RCC_CLOCKTYPE_PCLK1 | RCC_CLOCKTYPE_PCLK2;
  clk.SYSCLKSource = RCC_SYSCLKSOURCE_PLLCLK;
  clk.AHBCLKDivider = RCC_SYSCLK_DIV1;
  clk.APB1CLKDivider = RCC_HCLK_DIV2;
  clk.APB2CLKDivider = RCC_HCLK_DIV1;
  if (HAL_RCC_ClockConfig(&clk, FLASH_LATENCY_2) != HAL_OK) Error_Handler();
}

void isrPaso() {
  static bool alto = false;
  static int8_t dir = 0;
  static uint32_t acc = 0;
  bool eraAlto = alto;
  if (alto) { digitalWriteFast(PN_STEP, LOW); alto = false; }
  int32_t s = sps;
  if (sinCtl < STEP_TICK_HZ / 100) sinCtl++;   // 10 ms sin control(): frena solo a A_MAX
  else if (s) {
    s = (s > FRENO_TICK) ? s - FRENO_TICK : (s < -FRENO_TICK) ? s + FRENO_TICK : 0;
    sps = s;
    ctlMuerto = true;
  }
  if (s == 0) { acc = 0; return; }
  int8_t d = s > 0 ? 1 : -1;
  if (d != dir) {
    dir = d;
    digitalWriteFast(PN_DIR, (d * MOTOR_SIGNO) > 0 ? HIGH : LOW);
    return;
  }
  acc += (uint32_t)(s > 0 ? s : -s);
  if (acc >= STEP_TICK_HZ && !eraAlto) {
    acc -= STEP_TICK_HZ;
    digitalWriteFast(PN_STEP, HIGH);
    alto = true;
    posPasos += d;
  }
  if (acc > 2 * STEP_TICK_HZ) acc = 2 * STEP_TICK_HZ;
}

void isrCtl() {
  if (tickCtl) ticksPerdidos++;
  tickCtl = true;
}

static const int8_t QUAD[16] = {0, -1, 1, 0, 1, 0, 0, -1, -1, 0, 0, 1, 0, 1, -1, 0};

#if TH_EXTI
volatile int32_t encTh = 0;
static uint8_t abT = 0;
void isrTh() {
  abT = ((abT << 2) | (digitalReadFast(PN_TH_A) << 1) | digitalReadFast(PN_TH_B)) & 0xF;
  encTh += QUAD[abT];
}
#define PIN_THA_LEER PIN_TH_A
#define PIN_THB_LEER PIN_TH_B
#else
#define PIN_THA_LEER PIN_ENC_A
#define PIN_THB_LEER PIN_ENC_B
#endif

void encInit() {
#if TH_EXTI
  pinMode(PIN_TH_A, INPUT_PULLUP);
  pinMode(PIN_TH_B, INPUT_PULLUP);
  abT = (digitalReadFast(PN_TH_A) << 1) | digitalReadFast(PN_TH_B);
  attachInterrupt(digitalPinToInterrupt(PIN_TH_A), isrTh, CHANGE);
  attachInterrupt(digitalPinToInterrupt(PIN_TH_B), isrTh, CHANGE);
  return;
#endif
  __HAL_RCC_TIM3_CLK_ENABLE();
  pinMode(PIN_ENC_A, INPUT_PULLUP);
  pinMode(PIN_ENC_B, INPUT_PULLUP);
  TIM3->CR1 = 0;
  TIM3->SMCR = TIM_SMCR_SMS_0 | TIM_SMCR_SMS_1;
  TIM3->CCMR1 = TIM_CCMR1_CC1S_0 | TIM_CCMR1_CC2S_0 | (0x9 << TIM_CCMR1_IC1F_Pos) | (0x9 << TIM_CCMR1_IC2F_Pos);
  TIM3->CCER = 0;
  TIM3->ARR = 0xFFFF;
  TIM3->CNT = 0;
  TIM3->CR1 = TIM_CR1_CEN;
}

int32_t encLeer() {
#if TH_EXTI
  static int32_t ult = 0;
  int32_t c = encTh;
  encTot += c - ult;
#else
  static uint16_t ult = 0;
  uint16_t c = TIM3->CNT;
  encTot += (int16_t)(c - ult);
#endif
  ult = c;
  return ENC_SIGNO * encTot;
}

// Cuadratura x4 por software (no quedan timers libres con pines accesibles)
static uint8_t abX = 0;

volatile uint32_t nIrqA = 0, nIrqB = 0;
void isrEncX() {
  abX = ((abX << 2) | (digitalReadFast(PN_ENCX_A) << 1) | digitalReadFast(PN_ENCX_B)) & 0xF;
  encX += QUAD[abX];
}

void encXInit() {
  pinMode(PIN_ENCX_A, INPUT_PULLUP);
  pinMode(PIN_ENCX_B, INPUT_PULLUP);
  abX = (digitalReadFast(PN_ENCX_A) << 1) | digitalReadFast(PN_ENCX_B);
  attachInterrupt(digitalPinToInterrupt(PIN_ENCX_A), [] { nIrqA++; isrEncX(); }, CHANGE);
  attachInterrupt(digitalPinToInterrupt(PIN_ENCX_B), [] { nIrqB++; isrEncX(); }, CHANGE);
}

float xEnc() { return ENCX_SIGNO * encX / (float)ENCX_M; }

void encCero() {
  encLeer();
  encTot = 0;
  for (auto &h : hist) h = 0;
}

float envolver(float ang) {
  while (ang > PI) ang -= TWO_PI;
  while (ang <= -PI) ang += TWO_PI;
  return ang;
}

bool limIzq() { return digitalRead(PIN_LIM_IZQ) == LIM_ACTIVO; }
bool limDer() { return USAR_LIM_DER && digitalRead(PIN_LIM_DER) == LIM_ACTIVO; }

void motor(bool on) { digitalWrite(PIN_EN, on ? LOW : HIGH); }

void fijarPos(float xm) {
  noInterrupts();
  posPasos = (int32_t)lroundf(xm * PASOS_M);
  encX = ENCX_SIGNO * (int32_t)lroundf(xm * ENCX_M);
  interrupts();
}

void cambiar(Estado e) {
  if (e == est) return;
  volver = (e == LISTO && (est == BALANCE || est == SUBIR || est == IDENT));
  est = e;
  jog = false;
  if (e == INACTIVO || e == FALLA) { v = 0; a = 0; sps = 0; motor(false); conCero = false; }
  if (e == BALANCE) { a = 0; iX = 0; tRef0 = millis(); xr = xRef = xA = xB = 0; tFF = 0; }
  ser.print("# estado: ");
  ser.println(NOMBRE[e]);
}

float frenar(float vel) {
  float dv = (volver ? A_MAX : A_FRENO) * TS;   // al abortar BALANCE/SUBIR frena fuerte: no llegar al switch
  if (vel > dv) return vel - dv;
  if (vel < -dv) return vel + dv;
  return 0;
}

void telemetria(Print &o) {
  o.print(millis()); o.print(',');
  o.print(x, 4);     o.print(',');
  o.print(v, 3);     o.print(',');
  o.print(th, 4);    o.print(',');
  o.print(w, 3);     o.print(',');
  o.print(a, 2);     o.print(',');
  o.print(xr, 3);    o.print(',');
  o.print((int)est); o.print(',');
  o.println((posPasos / PASOS_M - xEnc()) * 1000, 2);   // mm: pasos perdidos del motor
}

void control() {
  int32_t c = encLeer();
  th = envolver(c * (TWO_PI / ENC_CPR) + PI);
  hIdx = (hIdx + 1) % (N_VEL + 1);
  hist[hIdx] = c;
  int32_t cViejo = hist[(hIdx + 1) % (N_VEL + 1)];
  float wRaw = (c - cViejo) * (TWO_PI / ENC_CPR) / (N_VEL * TS);
  w += (TS / (TS + TAU_W)) * (wRaw - w);
  float xp = posPasos / PASOS_M;
  x = USAR_ENC_X ? xEnc() : xp;
  if (ctlMuerto) {
    ctlMuerto = false;
    if (est != INACTIVO && est != FALLA) { ser.println("# control detenido >10 ms: el carro frenó solo"); cambiar(FALLA); }
  }
  if (USAR_ENC_X && conCero && est != FALLA && est != INACTIVO && fabsf(x - xp) > X_DESVIO) {
    ser.println("# encoder x y pasos no coinciden (pasos perdidos o correa floja)");
    cambiar(FALLA);
  }

  bool li = limIzq(), ld = limDer();
  if (est != INACTIVO && est != FALLA && est != HOMING && (li || ld)) {
    ser.println("# final de carrera activado");
    cambiar(FALLA);
  }

  switch (est) {
    case HOMING:
      if (ld) { cambiar(FALLA); break; }
      if (fHoming == 0) {
        v = -V_HOMING;
        if (fabsf(posPasos / PASOS_M - xHoming) > HOMING_MAX) { ser.println("# homing: recorrió HOMING_MAX sin tocar el switch (¿MOTOR_SIGNO?)"); cambiar(FALLA); break; }
        if (li) { v = 0; fijarPos(X_SWITCH_IZQ); fHoming = 1; }
      } else {
        v = x < 0 ? V_HOMING : 0;
        if (x >= 0) { v = 0; conCero = true; cambiar(LISTO); }
      }
      break;

    case LISTO:
      if (jog) {
        float e = xObj - x;
        if (fabsf(e) < 0.0003f) { v = 0; jog = false; ser.print("# x="); ser.println(x, 4); }
        else v = e > 0 ? V_HOMING : -V_HOMING;
      } else {
        if (fabsf(x) <= 0.002f) volver = false;
        float vObj = volver ? (x > 0 ? -V_HOMING : V_HOMING) : 0;   // tras BALANCE regresa solo al centro
        v = vObj + frenar(v - vObj);
      }
      if (fabsf(th) < ANG_ARMAR && v == 0 && fabsf(x) < 0.003f) {
        if (!tArmar) tArmar = millis();
        if (millis() - tArmar > T_ARMAR_MS) cambiar(BALANCE);
      } else {
        tArmar = 0;
      }
      break;

    case BALANCE: {
      if (fabsf(th) > ANG_CAIDA || fabsf(x) > X_SUAVE) {
        ser.println(fabsf(th) > ANG_CAIDA ? "# péndulo caído" : "# límite de software");
        tArmar = 0;
        cambiar(LISTO);
        break;
      }
      if (ondaCuad) xRef = ((millis() - tRef0) % (uint32_t)(REF_T * 1000) < REF_T * 500) ? REF_AMP : -REF_AMP;
      float Tm = rampa ? 2 * RAMPA_AMP / REF_V : FF_T;   // rampa: cada tramo va de un extremo al otro a REF_V
      if (rampa && (xRef == 0 || millis() - tFF >= Tm * 1000.0f)) xRef = xRef == 0 ? RAMPA_AMP : -xRef;
      if (xRef != xB) { xA = xr; xB = xRef; tFF = millis(); }
      // feedforward por salida plana y = x + θ/β: trayectoria suave (polinomio grado 7) que el modelo puede seguir
      float vr = 0, thr = 0, wr = 0, aff = 0, u = (millis() - tFF) / (1000.0f * Tm);
      if (Tm > 0 && u < 1) {
        float d = xB - xA, u2 = u * u, u3 = u2 * u, T = Tm;
        float s0 = u2 * u2 * (35 - 84 * u + 70 * u2 - 20 * u3);
        float s1 = u3 * (140 - 420 * u + 420 * u2 - 140 * u3) / T;
        float s2 = u2 * (420 - 1680 * u + 2100 * u2 - 840 * u3) / (T * T);
        float s3 = u * (840 - 5040 * u + 8400 * u2 - 4200 * u3) / (T * T * T);
        float s4 = (840 - 10080 * u + 25200 * u2 - 16800 * u3) / (T * T * T * T);
        xr = xA + d * (s0 - s2 / prm[P_ALPHA]); vr = d * (s1 - s3 / prm[P_ALPHA]); aff = d * (s2 - s4 / prm[P_ALPHA]);
        thr = prm[P_BETA] * d * s2 / prm[P_ALPHA]; wr = prm[P_BETA] * d * s3 / prm[P_ALPHA];
      } else {
        xr = xB;
      }
      float ex = constrain(x - xr, -EX_MAX, EX_MAX);
      if (CONTROL_PID) iX = constrain(iX + ex * TS, -PID_IMAX, PID_IMAX);   // PID en cascada = LQR + integral de x
      a = aff - (K[0] * ex + K[1] * (v - vr) + K[2] * (th - thr) + K[3] * (w - wr)) - K[2] * PID_KIX * iX;
      if (fabsf(w) > FC_WD) a -= w > 0 ? prm[P_FCA] : -prm[P_FCA];   // compensa la fricción seca del pivote (quita el ciclo límite)
      a = constrain(a, -A_MAX, A_MAX);
      v = constrain(v + a * TS, -V_MAX, V_MAX);
      break;
    }

    case SUBIR: {   // swing-up por energía (python/swingup.py)
      if (fabsf(th) < SU_ANG && fabsf(x + SU_TV * v) < prm[P_CAP]) { xr = 0; cambiar(BALANCE); break; }
      if (fabsf(x) > SU_XMAX || millis() - tSubir > SU_T_MS) {
        ser.println(fabsf(x) > SU_XMAX ? "# swing-up: se salió del riel" : "# swing-up: no subió a tiempo");
        cambiar(LISTO);
        break;
      }
      float E = 0.5f * w * w + prm[P_ALPHA] * (cosf(th) - 1) - prm[P_E0] * fabsf(th) / PI;   // extra solo por la fricción que falta recorrer: 0 arriba
      if (fabsf(w) > SU_WMIN) sgSu = w * cosf(th) >= 0 ? 1.0f : -1.0f;   // histéresis: con ω≈0 el ruido no cambia el signo
      a = constrain(prm[P_KE] * E * sgSu, -prm[P_AMAX], prm[P_AMAX]) - prm[P_KX] * x - prm[P_KV] * v;
      a = constrain(a, -A_MAX, A_MAX);
      v = constrain(v + a * TS, -V_MAX, V_MAX);
      if (nCtl % 10 == 0) {   // debug a 50 Hz: s,t_ms,x,v,th_grados,w,E,a
        ser.print("s,"); ser.print(millis() - tSubir); ser.print(',');
        ser.print(x, 4); ser.print(','); ser.print(v, 3); ser.print(',');
        ser.print(th * 57.3f, 1); ser.print(','); ser.print(w, 2); ser.print(',');
        ser.print(E, 1); ser.print(','); ser.println(a, 1);
      }
      break;
    }

    case IDENT: {   // identificación de la varilla: barrido de frecuencia con ella colgando y luego oscilación libre
      float t = (millis() - tId) / 1000.0f;
      if (fabsf(x) > ID_XMAX) { ser.println("# ident: se salió"); cambiar(LISTO); break; }
      if (t < ID_T) {
        float f = ID_F0 + (ID_F1 - ID_F0) * t / ID_T, ph = TWO_PI * (ID_F0 * t + (ID_F1 - ID_F0) * t * t / (2 * ID_T));
        float amp = ID_AMP * (t < 1 ? t : 1);   // rampa de 1 s
        float vObj = amp * TWO_PI * f * cosf(ph) + 10 * (amp * sinf(ph) - x);
        v = constrain(vObj, v - A_MAX * TS, v + A_MAX * TS);
      } else {
        v = frenar(v);
        if (t > ID_T + ID_T_LIBRE) { ser.println("# ident: fin"); cambiar(LISTO); }
      }
      break;
    }

    default:
      v = 0;
      break;
  }

  sps = (int32_t)lroundf(v * PASOS_M);
  sinCtl = 0;

  ++nCtl;
  if (telem && nCtl % TELEM_DIV == 0) telemetria(ser);
}

void ayuda() {
  ser.println(F("# Comandos:"));
  ser.println(F("#  h  homing          z  x=0 aquí (sin homing)"));
  ser.println(F("#  e  empezar: colgando y al centro sube solo (swing-up); si no, LISTO"));
  ser.println(F("#  d  deshabilitar"));
  ser.println(F("#  c  encoder: péndulo colgando = abajo"));
  ser.println(F("#  w  onda cuadrada on/off   v  rampa on/off   r<m>  referencia (ej. r0.05)"));
  ser.println(F("#  t  telemetría on/off (t1/t0)  i  info   ?  ayuda"));
  ser.println(F("#  k<k1>,<k2>,<k3>,<k4>  ganancias LQR en vivo"));
  ser.println(F("#  P<alpha>,<beta>,<fc_a>,<su_e0>,<su_ke>,<su_amax>,<su_kx>,<su_kv>,<su_cap>  parámetros de la varilla"));
  ser.println(F("#  P  muestra los parámetros   Pd  vuelve a los de fábrica (también K)"));
  ser.println(F("#  y  identificar la varilla: colgando quieta y al centro (después de h)"));
  ser.println(F("#  m<mm>  mover el carro (ej. m10, m-1), en LISTO"));
  ser.println(F("#  p  pines de los encoders y cuentas de interrupciones"));
  ser.println(F("#  B  modo carga (lo usa Upload)"));
  ser.println(F("# telemetría: t_ms,x,v,theta,omega,a,x_ref,estado,dpasos_mm"));
}

// Salta al cargador de fábrica del STM32 (USART1 = el USB de la placa) para subir código con stm32flash.
void aBootloader() {
  ser.println("# bootloader: sube con la flecha Upload");
  usb.flush();
  motor(false);
  delay(20);
  __disable_irq();
  HAL_RCC_DeInit();
  HAL_DeInit();
  SysTick->CTRL = 0; SysTick->LOAD = 0; SysTick->VAL = 0;
  for (uint8_t i = 0; i < 8; i++) { NVIC->ICER[i] = 0xFFFFFFFF; NVIC->ICPR[i] = 0xFFFFFFFF; }
  __enable_irq();
  const uint32_t base = 0x1FFFF000;
  __set_MSP(*(volatile uint32_t *)base);
  ((void (*)())(*(volatile uint32_t *)(base + 4)))();
}

void infoK() {
  ser.print("#K=");
  for (int i = 0; i < 4; i++) { ser.print(K[i], 4); ser.print(i < 3 ? ',' : '\n'); }
}

bool leerN(char *q, float *dst, int n) {
  for (int i = 0; i < n; i++) {
    char *e;
    dst[i] = strtof(q, &e);
    if (e == q || !isfinite(dst[i])) return false;
    q = (*e == ',') ? e + 1 : e;
  }
  return *q == 0;
}

bool leerK(char *q) {
  float nk[4];
  if (!leerN(q, nk, 4)) return false;
  memcpy(K, nk, sizeof(K));
  return true;
}

void infoP() {
  ser.print("#P=");
  for (int i = 0; i < N_P; i++) { ser.print(prm[i], 4); ser.print(i < N_P - 1 ? ',' : '\n'); }
}

bool leerP(char *q) {
  float np[N_P];
  if (!leerN(q, np, N_P)) return false;
  for (int i = 0; i < N_P; i++) if (np[i] < 0) return false;
  if (np[P_ALPHA] <= 0 || np[P_BETA] <= 0) return false;
  memcpy(prm, np, sizeof(prm));
  return true;
}

void info() {
  ser.print("# est="); ser.print(NOMBRE[est]);
  ser.print(" x="); ser.print(x, 4);
  ser.print(" x_pasos="); ser.print(posPasos / PASOS_M, 4);
  ser.print(" x_enc="); ser.print(xEnc(), 4);
  ser.print(" th[deg]="); ser.print(th * RAD_TO_DEG, 2);
  ser.print(" limI="); ser.print(limIzq());
  ser.print(" limD="); ser.print(limDer());
  ser.print(" cero="); ser.println(conCero);
  ser.print("# ctl_us max="); ser.print(ctlUsMax);
  ser.print(" prom="); ser.print(ctlN ? ctlUsSum / ctlN : 0);
  ser.print(" ticks_perdidos="); ser.print(ticksPerdidos);
  ser.print(" lineas_perdidas="); ser.println(lineasPerdidas);
  ctlUsMax = ctlUsSum = ctlN = 0;
  infoK();
}

void comando(char *l) {
  switch (l[0]) {
    case 'h':
      if (!USAR_HOMING) { ser.println("# homing desactivado"); break; }
      if (limIzq()) { ser.println("# switch ya activo: aleja el carro o revisa que esté en C + NC"); break; }
      if (USAR_ENC_X) fijarPos(xEnc());
      fHoming = 0; xHoming = posPasos / PASOS_M; motor(true); cambiar(HOMING); break;
    case 'z': fijarPos(0); conCero = true; ser.println("# x = 0"); break;
    case 'e':
      if (!conCero) { ser.println("# primero h o z"); break; }
      if (limIzq() || limDer()) { ser.println("# final de carrera activo"); break; }
      if (USAR_ENC_X) fijarPos(xEnc());   // el carro pudo moverse a mano con el motor apagado
      motor(true);
      if (fabsf(th) > ANG_CAIDA && fabsf(x) < 0.01f) { tSubir = millis(); sgSu = 1; ser.println("# s,t_ms,x,v,th,w,E,a"); cambiar(SUBIR); }   // colgando y al centro: sube solo
      else cambiar(LISTO);
      break;
    case 'd': cambiar(INACTIVO); break;
    case 'c': encCero(); ser.println("# encoder en cero (abajo)"); break;
    case 'w': ondaCuad = !ondaCuad; rampa = false; if (!ondaCuad) xRef = 0; tRef0 = millis(); break;
    case 'v': rampa = !rampa; ondaCuad = false; xRef = rampa ? RAMPA_AMP : 0; tRef0 = millis(); break;
    case 'r': xRef = constrain(atof(l + 1), -X_SUAVE, X_SUAVE); ondaCuad = rampa = false; break;
    case 't':
      telem = l[1] ? l[1] == '1' : !telem;
      if (telem) ser.println("#t_ms,x,v,theta,omega,a,x_ref,estado,dpasos_mm");
      break;
    case 'k':
      if (!leerK(l + 1)) ser.println("# formato: k<k1>,<k2>,<k3>,<k4>");
      infoK();
      break;
    case 'i': info(); infoP(); break;
    case 'P':
      if (est == BALANCE || est == SUBIR || est == IDENT) { ser.println("# P: primero d"); break; }
      if (l[1] == 'd') { memcpy(prm, P_DEF, sizeof(prm)); memcpy(K, K_LQR, sizeof(K)); infoK(); }
      else if (l[1] && !leerP(l + 1)) ser.println("# formato: P<alpha>,<beta>,<fc_a>,<su_e0>,<su_ke>,<su_amax>,<su_kx>,<su_kv>,<su_cap>");
      infoP();
      break;
    case 'y':
      if (!conCero) { ser.println("# primero h"); break; }
      if (est != LISTO && est != INACTIVO) { ser.println("# ident: primero d"); break; }
      if (USAR_ENC_X) fijarPos(xEnc());
      if (fabsf(th) < PI - 0.35f || fabsf(w) > 0.3f || fabsf(x) > 0.01f) { ser.println("# ident: la varilla debe colgar quieta y el carro al centro"); break; }
      motor(true); v = 0; tId = millis(); ser.println("# ident: inicio"); cambiar(IDENT);
      break;
    case 'm':
      if (est != LISTO) { ser.println("# primero h (o z y e)"); break; }
      xObj = x + atof(l + 1) / 1000; jog = true; volver = false; break;
    case 'p':
      ser.print("# pines: thA="); ser.print(digitalRead(PIN_THA_LEER));
      ser.print(" thB="); ser.print(digitalRead(PIN_THB_LEER));
      ser.print(" xA="); ser.print(digitalRead(PIN_ENCX_A));
      ser.print(" xB="); ser.print(digitalRead(PIN_ENCX_B));
      ser.print(" irqA="); ser.print(nIrqA);
      ser.print(" irqB="); ser.print(nIrqB);
      ser.print(" cnt="); ser.println(encX);
      break;
    case '?': ayuda(); break;
    case 'B':
      if (est == INACTIVO || est == FALLA) aBootloader();
      else ser.println("# primero d");
      break;
  }
}

void leerSerie() {
  static char buf[64];
  static uint8_t n = 0;
  while (usb.available()) {
    char ch = usb.read();
    if (ch == '\n' || ch == '\r') {
      if (n) { buf[n] = 0; comando(buf); n = 0; }
    } else if (n < sizeof(buf) - 1) {
      buf[n++] = ch;
    }
  }
}

void setup() {
  usb.begin(BAUD);
  usb.println("# arranque 1/3");
  for (uint32_t p : {PIN_HOTEND, PIN_CAMA, PIN_FAN}) { pinMode(p, OUTPUT); digitalWrite(p, LOW); }
  pinMode(PIN_EN, OUTPUT);
  motor(false);
  pinMode(PIN_STEP, OUTPUT);
  pinMode(PIN_DIR, OUTPUT);
  pinMode(PIN_LIM_IZQ, INPUT_PULLUP);
  pinMode(PIN_LIM_DER, INPUT_PULLUP);

  encInit();
  encCero();
  encXInit();
  usb.println("# arranque 2/3");

  tStep = new HardwareTimer(TIM2);
  tStep->setOverflow(STEP_TICK_HZ, HERTZ_FORMAT);
  tStep->attachInterrupt(isrPaso);
  tStep->setInterruptPriority(0, 0);
  tStep->resume();

  tCtl = new HardwareTimer(TIM4);
  tCtl->setOverflow(CTL_HZ, HERTZ_FORMAT);
  tCtl->attachInterrupt(isrCtl);
  tCtl->setInterruptPriority(2, 0);
  tCtl->resume();
  CoreDebug->DEMCR |= CoreDebug_DEMCR_TRCENA_Msk;   // contador de ciclos para medir control()
  DWT->CYCCNT = 0;
  DWT->CTRL |= DWT_CTRL_CYCCNTENA_Msk;
  usb.println("# arranque 3/3");

  ser.println("# Péndulo invertido - Creality 4.2.2");
  ser.println("# Arranque con el péndulo colgando (abajo) y quieto");
  ayuda();
}

void loop() {
  leerSerie();
  if (tickCtl) {
    tickCtl = false;
    uint32_t c0 = DWT->CYCCNT;
    control();
    uint32_t us = (DWT->CYCCNT - c0) / (SystemCoreClock / 1000000);
    if (us > ctlUsMax) ctlUsMax = us;
    ctlUsSum += us;
    ctlN++;
  }
}
