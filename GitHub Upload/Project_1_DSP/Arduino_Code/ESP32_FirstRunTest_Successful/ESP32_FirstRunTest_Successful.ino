void setup() {
  // put your setup code here, to run once:
  Serial.begin(115200);
  delay(1000);
  Serial.println("ESP32 connected successfully");
}

void loop() {
  // put your main code here, to run repeatedly:
  Serial.println("Hello from my ESP32!");
  delay(1000);
}
