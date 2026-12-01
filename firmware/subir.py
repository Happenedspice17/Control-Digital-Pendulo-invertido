# Upload por el USB de la placa sin SD: manda 'B' al firmware (se reinicia y salta al cargador de fábrica del STM32)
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
    # El firmware nuevo habla a 460800 y con 'B' se reinicia antes de saltar al cargador (el watchdog no se apaga);
    # el anterior hablaba a 115200 y saltaba directo. Se pregunta con 'i' para saber cuál está cargado.
    for baud, espera in ((460800, 2.0), (115200, 0.5)):
        with serial.Serial(p, baud, timeout=0.4) as s:
            s.reset_input_buffer()
            s.write(b"\ni\n")
            if b"# est=" in s.read(400):
                s.write(b"d\nB\n")
                time.sleep(0.3)
                break
    else:
        print("La placa no respondió a 'i' (¿ya está en el cargador?); se intenta cargar igual")
        espera = 0.5
    time.sleep(espera)


env.AddPreAction("upload", entrar)
env.Replace(UPLOADERFLAGS=["-S", "0x08007000", "-g", "0x08007000", "-b", "115200", "-w"])
