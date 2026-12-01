#pragma once
// Ley de control en C puro: la usa el firmware y, compilada como biblioteca, la simulación SIL
// (python/sil.py). Así lo que se simula es exactamente lo que corre en la placa.
// Convenciones: θ = 0 arriba, a = aceleración del carro, θ'' = α·sin θ − β·cos θ·a − γ·ω + d.
#include <stdint.h>

#ifdef __cplusplus
extern "C" {
#endif

float ley_envolver(float ang);
void ley_iniciar(void);   // tablas del gobernador: una vez al arrancar, fuera del lazo

// Observador (Kalman estacionario) de [θ, ω, d]: d es la aceleración angular que el modelo no explica
// (fricción, golpes). Usa la aceleración que realmente se aplicó al carro, que se conoce exacta.
typedef struct { float th, w, d, inov; } Obs;
void obs_iniciar(Obs *o, float th);
void obs_paso(Obs *o, float thMed, float a, float alpha, float beta, float gamma, const float L[3], float ts);

// Balance: e = [x − xr, v − vr, θ − θr, ω − ωr]. Integral de x con integración condicional (anti-windup):
// solo integra si integrar != 0 y la salida no está saturada. Fricción seca compensada con tanh (sin saltos).
float ley_balance(const float K[4], float kix, float imax, float *iX, const float e[4], float aff,
                  float fca, float fcws, float w, float amax, float ts, int integrar);

// Energía: 0 arriba quieto, −2α colgando quieto.
float ley_energia(float th, float w, float alpha);
// Lleva la energía a eObj: 0 sube (swing-up), > 0 da vueltas completas (looping).
float ley_energia_ctl(float th, float w, float x, float v, float eObj, float alpha, float e0, float ke,
                      float amaxSu, float kx, float kv, float wmin, float *sg);
// Bajarlo: arriba solo centra el carro y lo deja caer; abajo a = kd·ω·cos θ quita energía
// (dE/dt = −β·kd·ω²·cos²θ ≤ 0) hasta que cuelga quieto.
float ley_bajar(float th, float w, float x, float v, float kd, float kx, float kv);

// Feedforward por salida plana y = x + θ/β: con y y sus 4 derivadas da la referencia completa.
typedef struct { float xr, vr, thr, wr, aff; } Ref;
void ley_plana(const float y[5], float alpha, float beta, Ref *r);
// Cambio de xA a xA + d en T s con un polinomio de grado 7 (u = t/T en [0, 1]).
void ley_ff(float u, float T, float xA, float d, float alpha, float beta, Ref *r);
// Gobernador de referencia: T mínimo (≥ tMin) con el que la aceleración del feedforward no pasa de aMax,
// y el recorrido extra que hace xr fuera del tramo [xA, xA + d] (por la fase no mínima).
float ley_ff_tiempo(float d, float alpha, float tMin, float aMax);
float ley_ff_exceso(float d, float T, float alpha);
// Velocidad pico de vr (baja al menos como 1/T: multiplicar T por vpico/vmax siempre alcanza).
float ley_ff_vpico(float d, float T, float alpha);

// K se acepta solo si el lazo cerrado es estable (Routh-Hurwitz) con α y β ±20 % y |K| razonable.
int ley_k_valido(const float K[4], float alpha, float beta);
// V = eᵀ·P·e (P simétrica, empacada por renglones del triángulo superior: 10 números).
float ley_lyap(const float P[10], const float e[4]);
// Aceleración máxima del motor según la velocidad (el par de un motor a pasos baja con la velocidad).
float ley_amax(float v, float a0, float a1, float vmax);

// Medición del lazo: se inyecta r = A·sin(2πft) a la entrada de la planta; L(jω) = −Uc/U,
// con uc lo que pide el control y u lo que se aplica (uc + r).
typedef struct { float f, ucs, ucc, us, uc; uint32_t n; } Bode;
void bode_iniciar(Bode *b, float f);
void bode_acum(Bode *b, float t, float uc, float u);
void bode_resultado(const Bode *b, float *mag, float *faseGrados);

#ifdef __cplusplus
}
#endif
