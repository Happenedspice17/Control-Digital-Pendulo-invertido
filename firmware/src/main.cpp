#include <Arduino.h>
#include "config.h"
#include "gains.h"
#include "ley.h"
#ifndef FW_VER
#define FW_VER "?"   // lo pone version.py: commit y fecha de compilación
#endif

enum Estado : uint8_t { INACTIVO, HOMING, LISTO, BALANCE, FALLA, SUBIR, IDENT, BAJAR, PRUEBA };
static const char *NOMBRE[] = {"INACTIVO", "HOMING", "LISTO", "BALANCE", "FALLA", "SUBIR", "IDENT", "BAJAR", "PRUEBA"};
#define B_(e) (1u << (e))
static const uint16_t ACTIVO = B_(BALANCE) | B_(SUBIR) | B_(BAJAR) | B_(PRUEBA);   // la caja negra se dispara al salir de estos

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
volatile uint32_t nIlegTh = 0, nIlegX = 0;   // transiciones de cuadratura imposibles (los dos canales a la vez)
static uint32_t ctlUsMax = 0, ctlUsSum = 0, ctlN = 0;

static const float TS = 1.0f / CTL_HZ;
static const int32_t FRENO_TICK = (int32_t)(A_MAX * PASOS_M / STEP_TICK_HZ);   // Δpasos/s por tick al frenar
static bool conCero = false, ondaCuad = false, rampa = false, usarObs = true;   // o0: ω por derivada (lo probado antes en la placa)
static float K[4] = {K_LQR[0], K_LQR[1], K_LQR[2], K_LQR[3]};
// Lo que depende de la varilla: P<valores> los cambia en vivo (la calibración del dashboard los manda)
enum { P_ALPHA, P_BETA, P_FCA, P_E0, P_KE, P_AMAX, P_KX, P_KV, P_CAP, N_P };
static const float P_DEF[N_P] = {ALPHA_P, BETA_P, FC_A, SU_E0, SU_KE, SU_AMAX, SU_KX, SU_KV, SU_CAP};
static float prm[N_P] = {ALPHA_P, BETA_P, FC_A, SU_E0, SU_KE, SU_AMAX, SU_KX, SU_KV, SU_CAP};
static float aV0 = A_V0, aV1 = A_V1;   // envolvente del motor (comando M)
static float iX = 0;
static uint8_t fHoming = 0;
static float xHoming = 0, xObj = 0;
static bool jog = false, volver = false;
static float v = 0, a = 0, aApl = 0, xr = 0, w = 0, th = 0, x = 0, wDer = 0, thMed = 0;
static Obs obs;
static float xRef = 0, xA = 0, xB = 0, tMinRef = FF_T, tFFdur = FF_T;   // feedforward: xr va de xA a xB en tFFdur s
static uint32_t tFF = 0;
static int32_t encTot = 0;
static int32_t hist[N_VEL + 1];
static uint8_t hIdx = 0;
static float sgSu = 1, eObj = 0, thAnt = 0;
static uint8_t vueltasObj = 0, vueltas = 0;
static uint32_t tSubir = 0, tArmar = 0, nCtl = 0, tRef0 = 0, tId = 0, tBajar = 0, tQuieto = 0, tGolpeMsg = 0;
// Rutinas
static bool baile = false;
static uint32_t tBaile = 0, tBaileFin = 0;
static float baileAmp = 0, baileOm = 0;
static uint16_t golpeN = 0;
static bool rescate = RESCATE, enRescate = false;   // rescate: si un golpe lo saca de la región de captura
static uint16_t malo = 0, nRescates = 0;
static uint32_t tCap = 0;
static float aRet[RET_MAX];   // retardo artificial: la aceleración se aplica nRet ciclos tarde (demo del margen de retardo)
static uint8_t nRet = 0, iRet = 0;
static float golpeA = 0;
// Medición del lazo (comando n)
static const float BODE_F[] = {1, 1.5f, 2, 3, 4, 5, 6, 8, 10, 14};
static int8_t bodeI = -1;
static uint32_t bodeT0 = 0, bodeN1 = 0;
static Bode bd;
// Prueba del motor (comando A)
static float prA = 0, prV = 0, prObj = 0, prDev = 0, prD0 = 0, prX0 = 0;
static uint16_t prQuieto = 0;
static float prT[4];   // enc − pasos al final de cada tramo (mm): 1 y 3 van en un sentido, 2 y 4 en el otro
static uint32_t prIleg0 = 0;
static uint8_t prTramo = 0;
// Caja negra: 500 Hz, se congela CAJA_POST muestras después de una caída o falla
static int16_t caja[N_CAJA][8];
static uint16_t cajaI = 0, cajaPost = 0, dumpI = 0;
static bool cajaCongelada = false, cajaDisparada = false, dumpOn = false;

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
static inline bool ilegal(uint8_t q) { return q == 3 || q == 6 || q == 9 || q == 12; }

#if TH_EXTI
volatile int32_t encTh = 0;
static uint8_t abT = 0;
void isrTh() {
  abT = ((abT << 2) | (digitalReadFast(PN_TH_A) << 1) | digitalReadFast(PN_TH_B)) & 0xF;
  encTh += QUAD[abT];
  if (ilegal(abT)) nIlegTh++;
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
  if (ilegal(abX)) nIlegX++;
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
  obs_iniciar(&obs, PI);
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
  if (((B_(est) & ACTIVO) && est != PRUEBA && e != BALANCE) || e == FALLA) {   // caja negra: guarda lo que pasó alrededor de la salida (la prueba del motor no es una caída)
    cajaDisparada = true;
    cajaCongelada = false;
    cajaPost = CAJA_POST;
  } else if ((B_(e) & ACTIVO) && !(B_(est) & ACTIVO) && !dumpOn) {
    cajaCongelada = false;   // empieza otra corrida: graba desde ya para que el «antes» de la próxima caída sea de esta
  }
  volver = (e == LISTO && (B_(est) & (ACTIVO | B_(IDENT))));
  est = e;
  jog = false;
  bodeI = -1;
  baile = false;
  golpeN = 0;
  if (e == INACTIVO || e == FALLA) { v = 0; a = 0; sps = 0; motor(false); conCero = false; }
  if (est == BALANCE && e != BALANCE && nRet) {   // se cayó con retardo: lo quita para que el rescate o el swing-up funcionen
    ser.print("# retardo: se cayó con "); ser.print(nRet * 2); ser.println(" ms; vuelve a 0 ms");
    nRet = 0;
  }
  if (e != SUBIR) enRescate = false;
  if (e == BALANCE) { malo = 0; tCap = nCtl; a = 0; iX = 0; tRef0 = nCtl; xr = xRef = xA = xB = 0; tFF = nCtl; tFFdur = 0; tMinRef = FF_T; }
  ser.print("# estado: ");
  ser.println(NOMBRE[e]);
}

float frenar(float vel) {
  float dv = (volver ? A_MAX : A_FRENO) * TS;   // al abortar BALANCE/SUBIR frena fuerte: no llegar al switch
  if (vel > dv) return vel - dv;
  if (vel < -dv) return vel + dv;
  return 0;
}

// Rescate: el balance ya no lo puede recuperar (V = eᵀPe > C_CAP varios ciclos, o pasó de ANG_CAIDA). En vez de
// pelear con el carro hasta el límite, lo deja caer: el control de energía le quita o le da lo que le sobra o le
// falta y lo vuelve a atrapar arriba, del lado que llegue. Si se sale del riel o tarda, SUBIR aborta a LISTO como siempre.
void rescatar() {
  nRescates++;
  ser.print("# rescate "); ser.print(nRescates); ser.print(": th="); ser.print(th * RAD_TO_DEG, 0);
  ser.print(" w="); ser.print(w, 1); ser.println(" -> lo deja caer y lo vuelve a atrapar");
  tSubir = millis(); vueltas = vueltasObj = 0; eObj = 0; thAnt = th; sgSu = w * cosf(th) >= 0 ? 1 : -1;
  cambiar(SUBIR);
  enRescate = true;
}

// Gobernador de referencia: el cambio de xr a objetivo dura lo necesario para que el feedforward no pida más de
// AFF_MAX (ni más de lo que da el motor a toda velocidad), ni una velocidad mayor a VFF_MAX, y para que el sobrepaso de fase no mínima no se acerque al límite de software.
void planear(float objetivo, float tMin) {
  const float lim = XR_LIM;
  float al = prm[P_ALPHA], T = ley_ff_tiempo(objetivo - xr, al, tMin, fminf(AFF_MAX, 0.8f * aV1));
  float vp = ley_ff_vpico(objetivo - xr, T, al);
  if (vp > VFF_MAX) T *= vp / VFF_MAX;
  float m = fmaxf(fabsf(xr), fabsf(objetivo)), ex = ley_ff_exceso(objetivo - xr, T, al), pedido = objetivo;
  if (m + ex > lim && lim > m) {   // el sobrepaso baja como 1/T²: se alarga T de una vez
    T = fminf(4, T * sqrtf(ex / (lim - m)));
    ex = ley_ff_exceso(objetivo - xr, T, al);
  }
  if (fabsf(objetivo) + ex > lim) objetivo = copysignf(fmaxf(lim - ex, 0), objetivo);
  if (T > tMin * 1.05f || objetivo != pedido) {
    ser.print("# gobernador: "); ser.print(xr * 1000, 0); ser.print(" -> "); ser.print(objetivo * 1000, 0);
    ser.print(" mm en "); ser.print(T, 2); ser.println(" s");
  }
  xA = xr;
  xB = xRef = objetivo;
  tFFdur = T;
  tFF = nCtl;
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
  o.print((posPasos / PASOS_M - xEnc()) * 1000, 2); o.print(',');   // mm: pasos perdidos del motor
  o.print(obs.inov * 1000, 2); o.print(',');                         // mrad: lo que el modelo no predijo
  o.println(obs.d, 1);                                               // rad/s²: perturbación estimada
}

#define STR_(s) #s
#define STR(s) STR_(s)
static inline uint32_t bodeTicks(float f) { return lroundf(fmaxf(3, roundf(2 * f)) / f * CTL_HZ); }   // periodos enteros, ~2 s
static inline int16_t q16(float v, float k) { return (int16_t)constrain(lroundf(v * k), -32767, 32767); }

void control() {
  int32_t c = encLeer();
  thMed = ley_envolver(c * (TWO_PI / ENC_CPR) + PI);
  hIdx = (hIdx + 1) % (N_VEL + 1);
  hist[hIdx] = c;
  int32_t cViejo = hist[(hIdx + 1) % (N_VEL + 1)];
  wDer += (TS / (TS + TAU_W)) * ((c - cViejo) * (TWO_PI / ENC_CPR) / (N_VEL * TS) - wDer);
  obs_paso(&obs, thMed, aApl, prm[P_ALPHA], prm[P_BETA], GAMMA_P, L_OBS, TS);
  th = usarObs ? obs.th : thMed;
  w = usarObs ? obs.w : wDer;
  float xp = posPasos / PASOS_M, vAnt = v;
  x = USAR_ENC_X ? xEnc() : xp;

  if (ctlMuerto) {
    ctlMuerto = false;
    if (est != INACTIVO && est != FALLA) { ser.println("# control detenido >10 ms: el carro frenó solo"); cambiar(FALLA); }
  }
  float dPr = fabsf((xp - x) * 1000 - prD0);   // mm, encoder − pasos desde que empezó la prueba
  if (USAR_ENC_X && conCero && est == PRUEBA && dPr > PR_TRABA * 1000) {
    // en la prueba del motor perder pasos es el resultado, no una falla: se detiene, resincroniza y sigue con la siguiente
    ser.print("# motor a="); ser.print(prA, 1); ser.print(" v="); ser.print(prV, 2);
    ser.print(" pico="); ser.print(dPr, 2); ser.print(" deriva="); ser.print(dPr, 2);
    ser.print(" mm ileg_x=+"); ser.print(nIlegX - prIleg0); ser.print(" PIERDE se trabo enc="); ser.print(x * 1000, 1);
    ser.print(" pasos="); ser.println(xp * 1000, 1);
    v = 0; sps = 0;
    fijarPos(x);
    xp = x;
    cambiar(LISTO);
  }
  if (USAR_ENC_X && conCero && est != FALLA && est != INACTIVO && fabsf(x - xp) > X_DESVIO) {
    ser.print("# encoder x y pasos no coinciden: enc="); ser.print(x * 1000, 1); ser.print(" pasos="); ser.print(xp * 1000, 1);
    ser.print(" mm v="); ser.print(v, 2); ser.print(" est="); ser.print(NOMBRE[est]); ser.print(" ileg_x="); ser.println(nIlegX);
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
      if (rescate && (fabsf(th) > ANG_CAIDA || malo >= RESC_N) && fabsf(x) < SU_XMAX) { rescatar(); break; }
      if (fabsf(th) > ANG_CAIDA || fabsf(x) > X_SUAVE) {
        ser.println(fabsf(th) > ANG_CAIDA ? "# péndulo caído" : "# límite de software");
        tArmar = 0;
        cambiar(LISTO);
        break;
      }
      if (fabsf(obs.inov) > INOV_GOLPE && nCtl - tGolpeMsg > CTL_HZ / 2) { tGolpeMsg = nCtl; ser.println("# golpe detectado"); }
      Ref r = {xB, 0, 0, 0, 0};
      bool integrar = true;
      if (baile) {   // y = xB + A·env·sin(Ωt): θ se mece ±BAILE_GRADOS mientras el carro lo sigue
        float t = (nCtl - tBaile) * TS, env = fminf(1, t / BAILE_RAMPA);
        if (tBaileFin) env = fminf(env, fmaxf(0, 1 - (nCtl - tBaileFin) * TS / BAILE_RAMPA));
        env = env * env * (3 - 2 * env);
        float A = baileAmp * env, O = baileOm, s = sinf(O * t), co = cosf(O * t);
        float y[5] = {xB + A * s, A * O * co, -A * O * O * s, -A * O * O * O * co, A * O * O * O * O * s};
        ley_plana(y, prm[P_ALPHA], prm[P_BETA], &r);
        integrar = false;
        if (tBaileFin && env == 0) { baile = false; ser.println("# baile: fin"); }
      } else {
        if (ondaCuad) xRef = ((nCtl - tRef0) % (uint32_t)(REF_T * CTL_HZ) < REF_T * CTL_HZ / 2) ? REF_AMP : -REF_AMP;
        if (rampa && (xRef == 0 || (nCtl - tFF) * TS >= tFFdur)) xRef = xRef == 0 ? RAMPA_AMP : -xRef;
        if (xRef != xB) planear(xRef, rampa ? 2 * RAMPA_AMP / REF_V : tMinRef);
        float u = tFFdur > 0 ? (nCtl - tFF) * TS / tFFdur : 1;
        if (u < 1) { ley_ff(u, tFFdur, xA, xB - xA, prm[P_ALPHA], prm[P_BETA], &r); integrar = false; }
      }
      xr = r.xr;
      float e[4] = {constrain(x - r.xr, -EX_MAX, EX_MAX), v - r.vr, th - r.thr, w - r.wr};
      malo = (ley_lyap(P_LYAP, e) > RESC_FV * C_CAP && !golpeN && nCtl - tCap > RESC_GRACIA * CTL_HZ) ? malo + 1 : 0;
      float amax = ley_amax(v, aV0, aV1, V_MAX);
      a = ley_balance(K, PID_KIX, PID_IMAX, &iX, e, r.aff, prm[P_FCA], FC_WS, w, amax, TS, integrar);
      if (golpeN) { a = golpeA; golpeN--; }
      if (bodeI >= 0) {   // medición del lazo: seno a la entrada de la planta, correlación con lo que pide el control
        uint32_t k = nCtl - bodeT0;
        float t = k * TS, uc = a;
        a = constrain(uc + BODE_AMP * sinf(TWO_PI * bd.f * t), -amax, amax);
        if (k >= CTL_HZ) bode_acum(&bd, t, uc, a);
        if (k >= CTL_HZ + bodeN1) {
          float mag, fase;
          bode_resultado(&bd, &mag, &fase);
          ser.print("# bode f="); ser.print(bd.f, 2); ser.print(" mag="); ser.print(mag, 3); ser.print(" fase="); ser.println(fase, 1);
          if (++bodeI >= (int8_t)(sizeof(BODE_F) / sizeof(BODE_F[0]))) { bodeI = -1; ser.println("# bode fin"); }
          else { bode_iniciar(&bd, BODE_F[bodeI]); bodeT0 = nCtl; bodeN1 = bodeTicks(bd.f); }
        }
      }
      if (nRet) {   // retardo artificial: aplica lo que el control pidió hace nRet ciclos
        uint8_t j = (iRet + RET_MAX - nRet) % RET_MAX;
        aRet[iRet] = a;
        a = aRet[j];
        iRet = (iRet + 1) % RET_MAX;
      }
      v = constrain(v + a * TS, -V_MAX, V_MAX);
      break;
    }

    case SUBIR: {   // swing-up por energía (python/swingup.py); con vueltasObj > 0 primero da vueltas completas
      if (vueltasObj && fabsf(th) < 0.5f && (th > 0) != (thAnt > 0) && fabsf(w) > 1) {
        if (++vueltas >= vueltasObj) { vueltasObj = 0; eObj = 0; ser.println("# looping: a atrapar"); }
      }
      thAnt = th;
      float ec[4] = {enRescate ? x : 0, v, th, w};   // en el rescate solo atrapa cerca del centro
      if (eObj == 0 && fabsf(th) < SU_ANG && ley_lyap(P_LYAP, ec) < (enRescate ? RESC_FCAP * C_CAP : C_CAP) && fabsf(x + SU_TV * v) < prm[P_CAP]) {
        cambiar(BALANCE);
        xr = xA = xB = x;   // captura sin salto: la referencia sale de donde está el carro y va al centro
        tMinRef = FF_T_CAPTURA;
        break;
      }
      if (fabsf(x) > SU_XMAX || millis() - tSubir > SU_T_MS) {
        ser.println(fabsf(x) > SU_XMAX ? "# swing-up: se salió del riel" : "# swing-up: no subió a tiempo");
        cambiar(LISTO);
        break;
      }
      if (enRescate)   // viene de arriba: menos energía extra (la fricción de medio columpio) y el carro más amarrado al centro
        a = ley_energia_ctl(th, w, x, v, 0, prm[P_ALPHA], prm[P_E0] * (RESC_E0 / SU_E0), prm[P_KE], prm[P_AMAX],
                            RESC_KX, RESC_KV, SU_WMIN, &sgSu);
      else
        a = ley_energia_ctl(th, w, x, v, eObj, prm[P_ALPHA], prm[P_E0], prm[P_KE], prm[P_AMAX],
                            prm[P_KX], prm[P_KV], SU_WMIN, &sgSu);
      a = constrain(a, -A_MAX, A_MAX);
      v = constrain(v + a * TS, -V_MAX, V_MAX);
      if (nCtl % 10 == 0) {   // debug a 50 Hz: s,t_ms,x,v,th_grados,w,E,a
        ser.print("s,"); ser.print(millis() - tSubir); ser.print(',');
        ser.print(x, 4); ser.print(','); ser.print(v, 3); ser.print(',');
        ser.print(th * 57.3f, 1); ser.print(','); ser.print(w, 2); ser.print(',');
        ser.print(ley_energia(th, w, prm[P_ALPHA]) - prm[P_E0] * fabsf(th) / PI, 1); ser.print(','); ser.println(a, 1);
      }
      break;
    }

    case BAJAR: {   // de arriba a colgando quieto: empujoncito, cae, y a = BJ_KD·ω·cos θ le quita la energía
      if (fabsf(x) > SU_XMAX || millis() - tBajar > BJ_T_MS) { ser.println("# bajar: se abortó"); cambiar(LISTO); break; }
      a = millis() - tBajar < 20 ? 1.0f : ley_bajar(th, w, x, v, BJ_KD, prm[P_KX], prm[P_KV]);   // empujoncito y luego frena
      a = constrain(a, -prm[P_AMAX], prm[P_AMAX]);
      v = constrain(v + a * TS, -V_MAX, V_MAX);
      if (fabsf(th) > PI - 0.05f && fabsf(w) < 0.2f) {
        if (!tQuieto) tQuieto = millis();
        if (millis() - tQuieto > 500) { ser.println("# bajar: colgando quieto"); cambiar(LISTO); }
      } else {
        tQuieto = 0;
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

    case PRUEBA: {   // va y viene ±PR_X con aceleración prA y velocidad prV, regresa, se detiene y mide si quedó corrido
      float d = (xp - x) * 1000;
      prDev = fmaxf(prDev, fabsf(d - prD0));   // pico en movimiento: incluye el retraso del carro (~3.2 mm por m/s)
      if (prTramo < 4) {
        float e = prObj - x;
        v = constrain(copysignf(fminf(prV, sqrtf(2 * prA * fabsf(e))), e), v - prA * TS, v + prA * TS);
        if (fabsf(e) < 0.002f) {
          prT[prTramo] = d - prD0;
          ser.print("# tramo "); ser.print(prTramo + 1); ser.print(": enc-pasos="); ser.print(d - prD0, 2);
          ser.print(" mm pico="); ser.print(prDev, 2); ser.print(" ileg_x=+"); ser.println(nIlegX - prIleg0);
          if (++prTramo < 4) prObj = -prObj;
        }
      } else {   // regreso suave al punto de partida y 0.3 s quieto
        float e = prX0 - x;
        v = constrain(constrain(4 * e, -0.05f, 0.05f), v - prA * TS, v + prA * TS);
        prQuieto = (fabsf(e) < 0.0005f && fabsf(v) < 0.005f) ? prQuieto + 1 : 0;
        if (prQuieto > CTL_HZ * 3 / 10) {
          // «caliente»: lo que se pierde en los tramos 2–4, ya en movimiento (mismo sentido: el juego de la correa se cancela).
          // «frío»: el resto, al arrancar desde el reposo (el driver baja la corriente con el motor quieto).
          float der = fabsf(d - prD0), cal = fmaxf(fabsf(prT[2] - prT[0]), fabsf(prT[3] - prT[1]));
          ser.print("# motor a="); ser.print(prA, 1); ser.print(" v="); ser.print(prV, 2);
          ser.print(" pico="); ser.print(prDev, 2); ser.print(" deriva="); ser.print(der, 2);
          ser.print(" mm ileg_x=+"); ser.print(nIlegX - prIleg0); ser.print(" frio="); ser.print(fmaxf(0, der - cal), 2);
          ser.print(" caliente="); ser.print(cal, 2); ser.println(cal < PR_DERIVA_OK ? " OK" : " PIERDE");
          v = 0;
          cambiar(LISTO);
        }
      }
      break;
    }

    default:
      v = 0;
      break;
  }

  sps = (int32_t)lroundf(v * PASOS_M);
  sinCtl = 0;
  aApl = (v - vAnt) / TS;   // lo que realmente se aplicó (con los topes de v): entra al observador en el siguiente ciclo

  if (!cajaCongelada && !dumpOn) {
    int16_t *m = caja[cajaI];
    m[0] = q16(x, 1e4f); m[1] = q16(v, 1e4f); m[2] = q16(th, 1e4f); m[3] = q16(w, 1e2f);
    m[4] = q16(a, 1e2f); m[5] = q16(est == PRUEBA ? xp : xr, 1e4f);   // en la prueba del motor: x según los pasos
    m[6] = q16(thMed, 1e4f); m[7] = est;
    cajaI = (cajaI + 1) % N_CAJA;
    if (cajaDisparada && !--cajaPost) { cajaDisparada = false; cajaCongelada = true; ser.println("# caja negra: guardada (x la descarga)"); }
  }

  ++nCtl;
  if (telem && nCtl % TELEM_DIV == 0) telemetria(ser);
}

// Descarga la caja negra sin frenar el lazo: una línea por vuelta de loop() y solo si cabe en el búfer de TX
void cajaDescargar() {
  if (!dumpOn || usb.availableForWrite() < 96) return;
  if (dumpI == 0) { ser.println("#caja,n=" STR(N_CAJA) ",ts_ms=2,x:1e-4m,v:1e-4m/s,th:1e-4rad,w:1e-2rad/s,a:1e-2m/s2,xr:1e-4m,thmed:1e-4rad,est"); }
  int16_t *m = caja[(cajaI + dumpI) % N_CAJA];
  ser.print("c,"); ser.print(dumpI);
  for (int j = 0; j < 8; j++) { ser.print(','); ser.print(m[j]); }
  ser.println();
  if (++dumpI >= N_CAJA) { dumpOn = false; cajaCongelada = false; ser.println("#caja fin"); }
}

void ayuda() {
  ser.println(F("# Comandos (entre [] el estado en que se aceptan):"));
  ser.println(F("#  h homing  z x=0 aquí  c θ=180° colgando  [INACTIVO/LISTO]"));
  ser.println(F("#  e swing-up (colgando y al centro) o LISTO   L<n> swing-up con n vueltas antes   d deshabilitar"));
  ser.println(F("#  w onda □  v rampa  r<m> referencia  f<m> traslado rápido  b[grados,Hz] baile  b0 fin  [BALANCE]"));
  ser.println(F("#  g<rad/s> golpe programado  D bajarlo y dejarlo colgando  n medir el lazo (Bode)  [BALANCE]"));
  ser.println(F("#  k<k1>,<k2>,<k3>,<k4> ganancias (solo si el lazo cerrado es estable con α, β ±20 %)"));
  ser.println(F("#  P<alpha>,<beta>,<fc_a>,<su_e0>,<su_ke>,<su_amax>,<su_kx>,<su_kv>,<su_cap>  P muestra  Pd fábrica"));
  ser.println(F("#  M<a0>,<a1> aceleración máx. del motor a v=0 y a v máx   A<a>,<v> probar el motor  [LISTO]"));
  ser.println(F("#  y identificar la varilla  m<mm> mover el carro  x descargar la caja negra"));
  ser.println(F("#  T<ms> retardo artificial de la salida, 0–78 ms (vuelve a 0 si se cae)"));
  ser.println(F("#  R rescate on/off (R1/R0): si un golpe lo tumba, lo deja caer y lo vuelve a atrapar"));
  ser.println(F("#  o observador on/off (o1/o0)  t telemetría (t1/t0)  i info  p pines  ?  ayuda  B cargar firmware"));
  ser.println(F("# telemetría: t_ms,x,v,theta,omega,a,x_ref,estado,dpasos_mm,inov_mrad,d"));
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

// El IWDG no se puede detener: para subir firmware se marca un registro de respaldo (sobrevive al reset),
// se reinicia, y en setup() se salta al cargador antes de encender el watchdog.
#define BKP_MAGIA 0xB007
void bkpAcceso() {
  RCC->APB1ENR |= RCC_APB1ENR_PWREN | RCC_APB1ENR_BKPEN;
  PWR->CR |= PWR_CR_DBP;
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

void infoP() {
  ser.print("#P=");
  for (int i = 0; i < N_P; i++) { ser.print(prm[i], 4); ser.print(i < N_P - 1 ? ',' : '\n'); }
  ser.print("#M="); ser.print(aV0, 2); ser.print(','); ser.println(aV1, 2);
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
  ser.println("# firmware " FW_VER);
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
  ser.print(" lineas_perdidas="); ser.print(lineasPerdidas);
  ser.print(" ileg_th="); ser.print(nIlegTh);
  ser.print(" ileg_x="); ser.print(nIlegX);
  ser.print(" obs="); ser.print(usarObs);
  ser.print(" rescate="); ser.print(rescate); ser.print(" rescates="); ser.print(nRescates);
  ser.print(" retardo_ms="); ser.println(nRet * 2);
  ctlUsMax = ctlUsSum = ctlN = 0;
  infoK();
}

// Qué comando se acepta en qué estado: lo que mueve referencias solo balanceando; lo que cambia ceros,
// parámetros o mueve el carro, nunca con el motor haciendo algo.
static const uint16_t S_TODOS = 0xFFFF, S_QUIETO = B_(INACTIVO) | B_(LISTO) | B_(FALLA), S_BAL = B_(BALANCE);
struct Permiso { char c; uint16_t m; };
static const Permiso PERMISOS[] = {
    {'d', S_TODOS}, {'t', S_TODOS}, {'i', S_TODOS}, {'?', S_TODOS}, {'p', S_TODOS}, {'o', S_TODOS},
    {'h', B_(INACTIVO) | B_(LISTO)}, {'z', B_(INACTIVO) | B_(LISTO)}, {'e', B_(INACTIVO) | B_(LISTO)},
    {'L', B_(INACTIVO) | B_(LISTO)}, {'y', B_(INACTIVO) | B_(LISTO)}, {'c', S_QUIETO}, {'P', S_QUIETO},
    {'M', S_QUIETO}, {'x', S_QUIETO}, {'k', S_QUIETO | S_BAL}, {'m', B_(LISTO)}, {'A', B_(LISTO)},
    {'B', B_(INACTIVO) | B_(FALLA)}, {'w', S_BAL}, {'v', S_BAL}, {'r', S_BAL}, {'f', S_BAL}, {'b', S_BAL},
    {'g', S_BAL}, {'D', S_BAL}, {'n', S_BAL}, {'R', S_TODOS}, {'T', S_TODOS}};

bool permitido(char c) {
  for (const auto &p : PERMISOS)
    if (p.c == c) {
      if (p.m & B_(est)) return true;
      ser.print("# '"); ser.print(c); ser.print("' no se acepta en "); ser.println(NOMBRE[est]);
      return false;
    }
  ser.print("# comando desconocido: "); ser.println(c);
  return false;
}

bool colgandoAlCentro() {
  if (USAR_ENC_X) fijarPos(xEnc());   // el carro pudo moverse a mano con el motor apagado
  return fabsf(th) > ANG_CAIDA && fabsf(xEnc()) < 0.01f;
}

void comando(char *l) {
  if (!permitido(l[0])) return;
  switch (l[0]) {
    case 'h':
      if (!USAR_HOMING) { ser.println("# homing desactivado"); break; }
      if (limIzq()) { ser.println("# switch ya activo: aleja el carro o revisa que esté en C + NC"); break; }
      if (USAR_ENC_X) fijarPos(xEnc());
      fHoming = 0; xHoming = posPasos / PASOS_M; motor(true); cambiar(HOMING); break;
    case 'z': fijarPos(0); conCero = true; ser.println("# x = 0"); break;
    case 'e':
    case 'L': {
      int n = l[0] == 'L' ? constrain(atoi(l + 1), 1, LOOP_MAX) : 0;
      if (!conCero) { ser.println("# primero h o z"); break; }
      if (limIzq() || limDer()) { ser.println("# final de carrera activo"); break; }
      if (colgandoAlCentro()) {
        motor(true);
        tSubir = millis(); sgSu = 1; vueltas = 0; vueltasObj = n; eObj = n ? LOOP_E * prm[P_ALPHA] : 0; thAnt = th;
        ser.println("# s,t_ms,x,v,th,w,E,a"); cambiar(SUBIR);
      } else if (l[0] == 'e') { motor(true); cambiar(LISTO); }
      else ser.println("# L: la varilla debe colgar y el carro estar al centro");
      break;
    }
    case 'd': cambiar(INACTIVO); break;
    case 'c': encCero(); ser.println("# encoder en cero (abajo)"); break;
    case 'w': ondaCuad = !ondaCuad; rampa = false; if (!ondaCuad) xRef = 0; tRef0 = nCtl; tMinRef = FF_T; break;
    case 'v': rampa = !rampa; ondaCuad = false; xRef = rampa ? RAMPA_AMP : 0; tRef0 = nCtl; break;
    case 'r':
    case 'f':
      xRef = constrain(atof(l + 1), -XREF_MAX, XREF_MAX); ondaCuad = rampa = false;
      tMinRef = l[0] == 'f' ? FF_T_RAPIDO : FF_T;
      break;
    case 'b': {
      float pv[2] = {BAILE_GRADOS, BAILE_HZ};
      if ((l[1] == '0' && l[2] == 0) || (!l[1] && baile)) { if (baile && !tBaileFin) tBaileFin = nCtl; break; }
      if (l[1] && !leerN(l + 1, pv, 2)) { ser.println("# formato: b<grados>,<Hz>"); break; }
      float al = prm[P_ALPHA], O = TWO_PI * constrain(pv[1], 0.5f, 2.5f), th0 = radians(constrain(pv[0], 1, 12));
      float A = th0 * al / (prm[P_BETA] * O * O), k = 1 + O * O / al;
      A = fminf(A, fminf(0.08f / k, 0.5f * aV0 / (O * O * k)));   // xr ≤ 8 cm y feedforward ≤ la mitad del motor
      ondaCuad = rampa = false; xRef = xB;
      baile = true; tBaile = nCtl; tBaileFin = 0; baileAmp = A; baileOm = O;
      ser.print("# baile: θ ±"); ser.print(degrees(A * prm[P_BETA] * O * O / al), 1); ser.print("° a "); ser.print(O / TWO_PI, 2);
      ser.print(" Hz, x ±"); ser.print(A * k * 1000, 0); ser.println(" mm");
      break;
    }
    case 'g': {
      float dw = constrain(atof(l + 1), -GOLPE_MAX, GOLPE_MAX);
      golpeA = -copysignf(GOLPE_A, dw);   // Δω = −β·a·t
      golpeN = lroundf(fabsf(dw) / (prm[P_BETA] * GOLPE_A) * CTL_HZ);
      ser.print("# golpe: Δω="); ser.println(dw, 2);
      break;
    }
    case 'D': tBajar = millis(); tQuieto = 0; cambiar(BAJAR); break;
    case 'n':
      if (baile || ondaCuad || rampa) { ser.println("# n: primero detén la rutina"); break; }
      bodeI = 0; bode_iniciar(&bd, BODE_F[0]); bodeT0 = nCtl; bodeN1 = bodeTicks(bd.f);
      ser.println("# bode inicio (~40 s; L = -Uc/U)");
      break;
    case 't':
      telem = l[1] ? l[1] == '1' : !telem;
      if (telem) ser.println("#t_ms,x,v,theta,omega,a,x_ref,estado,dpasos_mm,inov_mrad,d");
      break;
    case 'T':
      nRet = constrain(lroundf(atof(l + 1) / (1000.0f / CTL_HZ)), 0, RET_MAX - 1);
      memset(aRet, 0, sizeof(aRet)); iRet = 0;
      ser.print("# retardo: "); ser.print(nRet * 2); ser.println(" ms");
      break;
    case 'R':
      rescate = l[1] ? l[1] == '1' : !rescate;
      ser.println(rescate ? "# rescate: on" : "# rescate: off");
      break;
    case 'o':
      usarObs = l[1] ? l[1] == '1' : !usarObs;
      ser.println(usarObs ? "# ω del observador" : "# ω por derivada + filtro (como antes)");
      break;
    case 'k': {
      float nk[4];
      if (!leerN(l + 1, nk, 4)) ser.println("# formato: k<k1>,<k2>,<k3>,<k4>");
      else if (!ley_k_valido(nk, prm[P_ALPHA], prm[P_BETA])) ser.println("# K rechazada: el lazo cerrado no es estable con α, β ±20 %");
      else memcpy(K, nk, sizeof(K));
      infoK();
      break;
    }
    case 'i': info(); infoP(); break;
    case 'P':
      if (l[1] == 'd') { memcpy(prm, P_DEF, sizeof(prm)); memcpy(K, K_LQR, sizeof(K)); aV0 = A_V0; aV1 = A_V1; infoK(); }
      else if (l[1] && !leerP(l + 1)) ser.println("# formato: P<alpha>,<beta>,<fc_a>,<su_e0>,<su_ke>,<su_amax>,<su_kx>,<su_kv>,<su_cap>");
      if (!ley_k_valido(K, prm[P_ALPHA], prm[P_BETA])) ser.println("# ojo: la K actual no es estable con estos α, β: manda otra K");
      infoP();
      break;
    case 'M': {
      float m[2];
      if (!leerN(l + 1, m, 2) || m[0] < 1 || m[0] > 20 || m[1] < 1 || m[1] > m[0]) ser.println("# formato: M<a0>,<a1> con 1 ≤ a1 ≤ a0 ≤ 20");
      else { aV0 = m[0]; aV1 = m[1]; }
      infoP();
      break;
    }
    case 'A': {
      float pa[2];
      if (!leerN(l + 1, pa, 2) || pa[0] < 1 || pa[0] > 20 || pa[1] < 0.05f || pa[1] > V_MAX) { ser.println("# formato: A<a>,<v> (a 1–20 m/s², v 0.05–0.6 m/s)"); break; }
      if (fabsf(x) > 0.01f) { ser.println("# A: el carro debe estar al centro"); break; }
      prA = pa[0]; prV = pa[1]; prObj = x + PR_X; prTramo = 0; prDev = 0; prQuieto = 0;
      prX0 = x; prD0 = (posPasos / PASOS_M - x) * 1000; prIleg0 = nIlegX; cambiar(PRUEBA);
      break;
    }
    case 'y':
      if (!conCero) { ser.println("# primero h"); break; }
      if (USAR_ENC_X) fijarPos(xEnc());
      if (fabsf(th) < PI - 0.35f || fabsf(w) > 0.3f || fabsf(x) > 0.01f) { ser.println("# ident: la varilla debe colgar quieta y el carro al centro"); break; }
      motor(true); v = 0; tId = millis(); ser.println("# ident: inicio"); cambiar(IDENT);
      break;
    case 'm': xObj = x + atof(l + 1) / 1000; jog = true; volver = false; break;
    case 'x':
      if (!cajaCongelada) ser.println("# caja negra: sin caída guardada, se descargan los últimos 3.5 s");
      dumpOn = true; dumpI = 0; cajaCongelada = true;
      break;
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
      ser.println("# reiniciando al cargador");
      usb.flush();
      bkpAcceso();
      BKP->DR1 = BKP_MAGIA;
      NVIC_SystemReset();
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
  bkpAcceso();
  if (BKP->DR1 == BKP_MAGIA) { BKP->DR1 = 0; aBootloader(); }
  usb.println("# arranque 1/3");
  for (uint32_t p : {PIN_HOTEND, PIN_CAMA, PIN_FAN}) { pinMode(p, OUTPUT); digitalWrite(p, LOW); }
  pinMode(PIN_EN, OUTPUT);
  motor(false);
  pinMode(PIN_STEP, OUTPUT);
  pinMode(PIN_DIR, OUTPUT);
  pinMode(PIN_LIM_IZQ, INPUT_PULLUP);
  pinMode(PIN_LIM_DER, INPUT_PULLUP);

  ley_iniciar();
  encInit();
  encCero();
  encXInit();
  usb.println("# arranque 2/3");

  tStep = new HardwareTimer(TIM2);
  tStep->setOverflow(STEP_TICK_HZ, HERTZ_FORMAT);
  tStep->attachInterrupt(isrPaso);
  // Los encoders van por encima de los pasos: a 0.6 m/s el encoder x da un flanco cada ~28 µs y, con la prioridad
  // de fábrica (6, debajo del timer de pasos), algunos se leían tarde y contaban como transición ilegal. Retrasar un
  // paso 2–3 µs no le hace nada al motor; perder una cuenta sí mueve x.
  tStep->setInterruptPriority(1, 0);
  HAL_NVIC_SetPriority(EXTI0_IRQn, 0, 0);       // PB0  encoder x B
  HAL_NVIC_SetPriority(EXTI4_IRQn, 0, 0);       // PA4  encoder x A
  HAL_NVIC_SetPriority(EXTI1_IRQn, 0, 0);       // PB1  encoder θ A
  HAL_NVIC_SetPriority(EXTI15_10_IRQn, 0, 0);   // PB14 encoder θ B
  tStep->resume();

  tCtl = new HardwareTimer(TIM4);
  tCtl->setOverflow(CTL_HZ, HERTZ_FORMAT);
  tCtl->attachInterrupt(isrCtl);
  tCtl->setInterruptPriority(2, 0);
  tCtl->resume();
  CoreDebug->DEMCR |= CoreDebug_DEMCR_TRCENA_Msk;   // contador de ciclos para medir control()
  DWT->CYCCNT = 0;
  DWT->CTRL |= DWT_CTRL_CYCCNTENA_Msk;
  IWDG->KR = 0x5555;                                // watchdog: LSI 40 kHz / 64 = 625 Hz
  IWDG->PR = 4;
  IWDG->RLR = WDT_MS * 625 / 1000;
  IWDG->KR = 0xAAAA;
  IWDG->KR = 0xCCCC;
  usb.println("# arranque 3/3");

  ser.println("# Péndulo invertido - Creality 4.2.2");
  ser.println("# firmware " FW_VER);
  ser.println("# Arranque con el péndulo colgando (abajo) y quieto");
  if (RCC->CSR & RCC_CSR_IWDGRSTF) ser.println("# ojo: el arranque anterior terminó por el watchdog");
  RCC->CSR |= RCC_CSR_RMVF;
  ayuda();
}

void loop() {
  IWDG->KR = 0xAAAA;
  leerSerie();
  cajaDescargar();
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
