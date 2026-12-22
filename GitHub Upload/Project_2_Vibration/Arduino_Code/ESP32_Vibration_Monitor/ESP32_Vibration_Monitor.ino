#include <Arduino.h>
#include <Wire.h>

const byte ADXL345_ADDRESS = 0x53;

void setup() {
  Serial.begin(115200);
  delay(1000);

  pinMode(5, OUTPUT);
  digitalWrite(5, HIGH);

  pinMode(19, OUTPUT);
  digitalWrite(19, LOW);

  Wire.begin(21, 22);

  Serial.println("Reading ADXL345 Device ID...");

  Wire.beginTransmission(ADXL345_ADDRESS);
  Wire.write(0x00);

  if (Wire.endTransmission(false) != 0) {
    Serial.println("I2C communication failed!");
    return;
  }

  if (Wire.requestFrom(ADXL345_ADDRESS, (uint8_t)1) != 1) {
    Serial.println("No device ID received!");
    return;
  }

  byte deviceID = Wire.read();

  Serial.print("Device ID: 0x");
  Serial.println(deviceID, HEX);

  if (deviceID == 0xE5) {
    Serial.println("ADXL345 DETECTED!");
  } else {
    Serial.println("Unexpected device ID.");
  }
}

void loop() {

}