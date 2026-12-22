#include <Arduino.h>
#include <Wire.h>

const uint8_t ADXL345 = 0x53;

void writeRegister(uint8_t reg, uint8_t value) {
  Wire.beginTransmission(ADXL345);
  Wire.write(reg);
  Wire.write(value);
  Wire.endTransmission();
}

void setup() {
  Serial.begin(115200);
  delay(1000);

  pinMode(5, OUTPUT);
  digitalWrite(5, HIGH);

  pinMode(19, OUTPUT);
  digitalWrite(19, LOW);


  Wire.begin(21, 22);


  Wire.setClock(100000);


  writeRegister(0x31, 0x08);
  writeRegister(0x2C, 0x0A);
  writeRegister(0x2D, 0x08);

  delay(100);

  Serial.println("time_ms,ax_g,ay_g,az_g");
}

void loop() {

  Wire.beginTransmission(ADXL345);
  Wire.write(0x32);

  if (Wire.endTransmission(false) != 0) {
    Serial.println("I2C read error");
    delay(500);
    return;
  }

  if (Wire.requestFrom(ADXL345, (uint8_t)6) != 6) {
    Serial.println("Sensor data unavailable");
    delay(500);
    return;
  }

  uint8_t xLow  = Wire.read();
  uint8_t xHigh = Wire.read();

  uint8_t yLow  = Wire.read();
  uint8_t yHigh = Wire.read();

  uint8_t zLow  = Wire.read();
  uint8_t zHigh = Wire.read();

  int16_t rawX = (int16_t)((xHigh << 8) | xLow);
  int16_t rawY = (int16_t)((yHigh << 8) | yLow);
  int16_t rawZ = (int16_t)((zHigh << 8) | zLow);

  float ax = rawX * 0.0039;
  float ay = rawY * 0.0039;
  float az = rawZ * 0.0039;

  Serial.print(millis());
  Serial.print(",");

  Serial.print(ax, 4);
  Serial.print(",");

  Serial.print(ay, 4);
  Serial.print(",");

  Serial.println(az, 4);

  delay(10);
}
