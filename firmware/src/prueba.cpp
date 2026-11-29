// Firmware mínimo para probar la carga por SD: imprime "vivo N" y hace parpadear la salida del ventilador.
#include <Arduino.h>

HardwareSerial usb(PA10, PA9);

void setup() {
  pinMode(PA0, OUTPUT);
  usb.begin(115200);
}

void loop() {
  static uint32_t n = 0;
  usb.print("vivo ");
  usb.println(n++);
  digitalWrite(PA0, n & 1);
  while (usb.available()) usb.write(usb.read());
  delay(500);
}
