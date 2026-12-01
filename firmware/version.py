# Mete en el firmware de qué commit salió (FW_VER), para verlo al arrancar, con 'i' y en el dashboard.
# "+" al final = había cambios sin commit al compilar.
Import("env")
import datetime
import subprocess


def git(*a):
    try:
        return subprocess.check_output(["git", *a], cwd=env["PROJECT_DIR"], stderr=subprocess.DEVNULL).decode().strip()
    except Exception:
        return ""


ver = (git("rev-parse", "--short", "HEAD") or "sin-git") + ("+" if git("status", "--porcelain", "--untracked-files=no") else "")
ver += " " + datetime.date.today().isoformat()
env.Append(CPPDEFINES=[("FW_VER", env.StringifyMacro(ver))])
print("Firmware", ver)
