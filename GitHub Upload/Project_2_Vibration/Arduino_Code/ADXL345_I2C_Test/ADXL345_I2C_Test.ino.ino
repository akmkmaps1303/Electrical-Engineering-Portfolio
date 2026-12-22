#include <Arduino.h>
#include <Wire.h>

void setup() {
  Serial.begin(115200);
  delay(1000);

  // Select I2C mode
  pinMode(5, OUTPUT);
  digitalWrite(5, HIGH);

  // Select I2C address 0x53
  pinMode(19, OUTPUT);
  digitalWrite(19, LOW);

  delay(100);

  Wire.begin(21, 22);

  Serial.println("Starting ADXL345 I2C test...");

  Wire.beginTransmission(0x53);
  byte result = Wire.endTransmission();

  if (result == 0) {
    Serial.println("ADXL345 responding at 0x53!");
  } else {
    Serial.println("No response at 0x53.");
  }
}

void loop() {
  
}