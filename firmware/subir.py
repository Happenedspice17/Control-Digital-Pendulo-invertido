# Upload por el USB de la placa sin SD: manda 'B' al firmware (salta al cargador de fábrica del STM32)
# y luego stm32flash escribe desde 0x08007000, sin tocar el bootloader de Creality.
Import("env")
import time
import serial
from serial.tools import list_ports


def puerto(env):
    p = env.GetProjectOption("upload_port", "")
    if p:
        return p
    for q in list_ports.comports():
        if q.vid == 0x1A86:   # CH340
            return q.device
    return ""


def entrar(source, target, env):
    p = puerto(env)
    if not p:
        print("No encontré la placa (CH340)")
        env.Exit(1)
    env.Replace(UPLOAD_PORT=p)
    with serial.Serial(p, 115200, timeout=0.5) as s:
        s.write(b"\nd\nB\n")
        time.sleep(0.3)
    time.sleep(0.5)


env.AddPreAction("upload", entrar)
env.Replace(UPLOADERFLAGS=["-S", "0x08007000", "-g", "0x08007000", "-b", "115200", "-w"])
