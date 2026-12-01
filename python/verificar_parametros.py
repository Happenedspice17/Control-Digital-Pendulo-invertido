"""Una sola verdad: los valores repetidos en python/parametros.py, firmware (config.h, gains.h) y
matlab/parametros.m deben coincidir. Falla (código 1) si alguno se quedó atrás.

    python verificar_parametros.py
"""
import re, sys
from pathlib import Path
import parametros as p

RAIZ = Path(__file__).resolve().parent.parent


def defines(*archivos):
    d = {}
    for f in archivos:
        for n, v in re.findall(r"#define\s+(\w+)\s+([-\d.eE]+)f?", (RAIZ / f).read_text()):
            d[n] = float(v)
    return d


def matlab(f):
    d = {}
    for n, v in re.findall(r"^\s*(\w+)\s*=\s*([-\d.eE/]+)\s*;", (RAIZ / f).read_text(), re.M):
        try:
            d[n] = float(eval(v))
        except Exception:
            pass
    return d


fw = defines("firmware/include/config.h", "firmware/include/gains.h")
m = matlab("matlab/parametros.m")
pares = [
    ("A_MAX", p.a_max, fw["A_MAX"]), ("V_MAX", p.v_max, fw["V_MAX"]), ("X_SUAVE", p.x_lim, fw["X_SUAVE"]),
    ("FC_A", p.fc_a, fw["FC_A"]), ("FC_WS", p.fc_ws, fw["FC_WS"]), ("ENC_PPR", p.enc_ppr, fw["ENC_PPR"]),
    ("CTL_HZ", 1 / p.Ts, fw["CTL_HZ"]), ("ALPHA_P", p.alpha, fw["ALPHA_P"]), ("BETA_P", p.beta, fw["BETA_P"]),
    ("GAMMA_P", p.gam, fw["GAMMA_P"]), ("PID_KIX", p.Ki_x, fw["PID_KIX"]), ("PID_IMAX", p.I_max, fw["PID_IMAX"]),
    ("C_CAP", p.c_cap, fw["C_CAP"]), ("A_V0", p.a_v0, fw["A_V0"]), ("A_V1", p.a_v1, fw["A_V1"]),
    ("matlab alpha", p.alpha, m["alpha"]), ("matlab beta", p.beta, m["beta"]), ("matlab gam", p.gam, m["gam"]),
    ("matlab a_max", p.a_max, m["a_max"]), ("matlab v_max", p.v_max, m["v_max"]), ("matlab x_lim", p.x_lim, m["x_lim"]),
    ("matlab fc_a", p.fc_a, m["fc_a"]), ("matlab Ts", p.Ts, m["Ts"]), ("matlab Ki_x", p.Ki_x, m["Ki_x"]),
    ("matlab I_max", p.I_max, m["I_max"]),
    ("SU_E0", p.su_e0, fw["SU_E0"]), ("SU_KE", p.su_ke, fw["SU_KE"]), ("SU_AMAX", p.su_amax, fw["SU_AMAX"]),
    ("SU_KX", p.su_kx, fw["SU_KX"]), ("SU_KV", p.su_kv, fw["SU_KV"]), ("SU_CAP", p.su_cap, fw["SU_CAP"]),
    ("RESC_E0", p.resc_e0, fw["RESC_E0"]), ("matlab c_s", p.c_s, m["c_s"]), ("matlab su_e0", p.su_e0, m["su_e0"]),
    ("matlab su_kx", p.su_kx, m["su_kx"]), ("matlab su_kv", p.su_kv, m["su_kv"]), ("matlab su_cap", p.su_cap, m["su_cap"]),
    ("matlab a_v0", p.a_v0, m["a_v0"]), ("matlab a_v1", p.a_v1, m["a_v1"]),
]
mal = [(n, a, b) for n, a, b in pares if abs(a - b) > 1e-3 * max(1, abs(a))]
for n, a, b in mal:
    print(f"DIFIEREN {n}: parametros.py = {a}, otro = {b}")
print(f"{len(pares) - len(mal)}/{len(pares)} parámetros coinciden")
sys.exit(1 if mal else 0)
