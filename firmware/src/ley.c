#include "ley.h"
#include <math.h>

#define L_PI 3.14159265f

static float lim(float v, float m) { return v > m ? m : (v < -m ? -m : v); }

float ley_envolver(float a) {
  while (a > L_PI) a -= 2 * L_PI;
  while (a <= -L_PI) a += 2 * L_PI;
  return a;
}

void obs_iniciar(Obs *o, float th) {
  o->th = th;
  o->w = o->d = o->inov = 0;
}

void obs_paso(Obs *o, float thMed, float a, float alpha, float beta, float gamma, const float L[3], float ts) {
  float th = o->th + ts * o->w;
  float w = o->w + ts * (alpha * sinf(o->th) - beta * cosf(o->th) * a - gamma * o->w + o->d);
  float e = ley_envolver(thMed - th);
  o->inov = e;
  o->th = ley_envolver(th + L[0] * e);
  o->w = w + L[1] * e;
  o->d = o->d + L[2] * e;
}

float ley_balance(const float K[4], float kix, float imax, float *iX, const float e[4], float aff,
                  float fca, float fcws, float w, float amax, float ts, int integrar) {
  float u = aff - (K[0] * e[0] + K[1] * e[1] + K[2] * e[2] + K[3] * e[3]) - K[2] * kix * *iX;
  if (fcws > 0) u -= fca * tanhf(w / fcws);
  if (integrar && fabsf(u) < amax) {
    float i = *iX + e[0] * ts;
    *iX = i > imax ? imax : (i < -imax ? -imax : i);
  }
  return lim(u, amax);
}

float ley_energia(float th, float w, float alpha) { return 0.5f * w * w + alpha * (cosf(th) - 1); }

float ley_energia_ctl(float th, float w, float x, float v, float eObj, float alpha, float e0, float ke,
                      float amaxSu, float kx, float kv, float wmin, float *sg) {
  float err = ley_energia(th, w, alpha) - eObj - e0 * fabsf(th) / L_PI;   // e0: fricción que falta recorrer
  if (fabsf(w) > wmin) *sg = w * cosf(th) >= 0 ? 1.0f : -1.0f;          // histéresis: con ω≈0 no cambia
  return lim(ke * err * *sg, amaxSu) - kx * x - kv * v;
}

float ley_bajar(float th, float w, float x, float v, float kd, float kx, float kv) {
  float a = -kx * x - kv * v;
  if (fabsf(th) > L_PI / 2) a += kd * w * cosf(th);
  return a;
}

void ley_plana(const float y[5], float alpha, float beta, Ref *r) {
  r->xr = y[0] - y[2] / alpha;
  r->vr = y[1] - y[3] / alpha;
  r->aff = y[2] - y[4] / alpha;
  r->thr = beta * y[2] / alpha;
  r->wr = beta * y[3] / alpha;
}

// s(u) = 35u⁴ − 84u⁵ + 70u⁶ − 20u⁷ y sus derivadas respecto a u
static void poli7(float u, float p[5]) {
  float u2 = u * u, u3 = u2 * u;
  p[0] = u2 * u2 * (35 - 84 * u + 70 * u2 - 20 * u3);
  p[1] = u3 * (140 - 420 * u + 420 * u2 - 140 * u3);
  p[2] = u2 * (420 - 1680 * u + 2100 * u2 - 840 * u3);
  p[3] = u * (840 - 5040 * u + 8400 * u2 - 4200 * u3);
  p[4] = 840 - 10080 * u + 25200 * u2 - 16800 * u3;
}

void ley_ff(float u, float T, float xA, float d, float alpha, float beta, Ref *r) {
  float p[5], y[5] = {xA + d, 0, 0, 0, 0}, k = 1;
  if (u >= 1) { ley_plana(y, alpha, beta, r); return; }   // terminó: quieto en xA + d
  poli7(u < 0 ? 0 : u, p);
  for (int i = 0; i < 5; i++, k /= T) y[i] = d * p[i] * k;
  y[0] += xA;
  ley_plana(y, alpha, beta, r);
}

// El gobernador corre dentro de control(), en un STM32 sin FPU: evaluar el polinomio cientos de veces tardaba
// ~10 ms y disparaba el freno de «control detenido». s, s'' y s'''' se tabulan una vez (ley_iniciar) y cada
// evaluación es un barrido de 33 multiplicaciones; ley_ff_tiempo hace a lo más 7.
#define NU 33
static float P0[NU], P1[NU], P2[NU], P3[NU], P4[NU];
static int tablas = 0;

void ley_iniciar(void) {
  float p[5];
  for (int i = 0; i < NU; i++) {
    poli7(i / (NU - 1.0f), p);
    P0[i] = p[0]; P1[i] = p[1]; P2[i] = p[2]; P3[i] = p[3]; P4[i] = p[4];
  }
  tablas = 1;
}

static float pico_aff(float T, float alpha) {   // máx |s'' − s''''/α| con d = 1
  if (!tablas) ley_iniciar();
  float k = 1 / (alpha * T * T), m = 0;
  for (int i = 0; i < NU; i++) {
    float v = fabsf(P2[i] - k * P4[i]);
    if (v > m) m = v;
  }
  return 1.02f * m / (T * T);   // 2 % por el muestreo de la tabla
}

float ley_ff_tiempo(float d, float alpha, float tMin, float aMax) {
  float r = fabsf(d) * pico_aff(tMin, alpha) / aMax;
  if (r <= 1) return tMin;
  // el pico baja entre 1/T² y 1/T⁴: con tMin·r^½ seguro alcanza; con tMin·r^¼ a lo más justo
  float hi = tMin * sqrtf(r), lo = tMin * sqrtf(sqrtf(r));
  for (int i = 0; i < 6; i++) {
    float m = 0.5f * (lo + hi);
    if (fabsf(d) * pico_aff(m, alpha) > aMax) lo = m; else hi = m;
  }
  return hi;
}

float ley_ff_vpico(float d, float T, float alpha) {
  if (!tablas) ley_iniciar();
  float k = 1 / (alpha * T * T), m = 0;
  for (int i = 0; i < NU; i++) {
    float v = fabsf(P1[i] - k * P3[i]);
    if (v > m) m = v;
  }
  return 1.02f * fabsf(d) * m / T;
}

float ley_ff_exceso(float d, float T, float alpha) {
  if (!tablas) ley_iniciar();
  float k = 1 / (alpha * T * T), lo = 0, hi = 1;
  for (int i = 0; i < NU; i++) {
    float v = P0[i] - k * P2[i];
    if (v < lo) lo = v;
    if (v > hi) hi = v;
  }
  return 1.02f * fabsf(d) * fmaxf(-lo, hi - 1);
}

// s⁴ + a3 s³ + a2 s² + a1 s + a0 de det(sI − (A − BK)) con γ = 0 (sin fricción: el peor caso)
static int hurwitz(const float K[4], float al, float be) {
  float a3 = K[1] - be * K[3], a2 = K[0] - al - be * K[2], a1 = -al * K[1], a0 = -al * K[0];
  return a3 > 0 && a2 > 0 && a1 > 0 && a0 > 0 && a3 * a2 > a1 && a3 * a2 * a1 > a1 * a1 + a3 * a3 * a0;
}

int ley_k_valido(const float K[4], float alpha, float beta) {
  for (int i = 0; i < 4; i++)
    if (!isfinite(K[i]) || fabsf(K[i]) > 500) return 0;
  static const float f[3] = {0.8f, 1.0f, 1.2f};
  for (int i = 0; i < 3; i++)
    for (int j = 0; j < 3; j++)
      if (!hurwitz(K, alpha * f[i], beta * f[j])) return 0;
  return 1;
}

float ley_lyap(const float P[10], const float e[4]) {
  float v = 0;
  int k = 0;
  for (int i = 0; i < 4; i++)
    for (int j = i; j < 4; j++, k++) v += (i == j ? 1 : 2) * P[k] * e[i] * e[j];
  return v;
}

float ley_amax(float v, float a0, float a1, float vmax) {
  float r = fabsf(v) / vmax;
  return a0 + (a1 - a0) * (r > 1 ? 1 : r);
}

void bode_iniciar(Bode *b, float f) {
  b->f = f;
  b->ucs = b->ucc = b->us = b->uc = 0;
  b->n = 0;
}

void bode_acum(Bode *b, float t, float uc, float u) {
  float ph = 2 * L_PI * b->f * t, s = sinf(ph), c = cosf(ph);
  b->ucs += uc * s;
  b->ucc += uc * c;
  b->us += u * s;
  b->uc += u * c;
  b->n++;
}

void bode_resultado(const Bode *b, float *mag, float *fase) {
  // fasores Uc = ucs + j·ucc, U = us + j·uc;  L = −Uc/U
  float den = b->us * b->us + b->uc * b->uc;
  float re = -(b->ucs * b->us + b->ucc * b->uc) / den, im = -(b->ucc * b->us - b->ucs * b->uc) / den;
  *mag = sqrtf(re * re + im * im);
  *fase = atan2f(im, re) * 180 / L_PI;
}
