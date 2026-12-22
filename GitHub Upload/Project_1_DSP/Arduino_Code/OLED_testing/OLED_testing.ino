#include <Wire.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>

#define SCREEN_WIDTH 128
#define SCREEN_HEIGHT 64
#define OLED_RESET -1
#define SCREEN_ADDRESS 0x3C

Adafruit_SSD1306 display(
  SCREEN_WIDTH,
  SCREEN_HEIGHT,
  &Wire,
  OLED_RESET
);


void setup() {
  // put your setup code here, to run once:
  Serial.begin(115200);
  delay(1000);

  Wire.begin(21,22);

  if(!display.begin(
    SSD1306_SWITCHCAPVCC,
    SCREEN_ADDRESS)) {
    Serial.println("OLED initialization failed!");
    while(true){
      delay(1000);
    }
  }

  Serial.println("OLED initialized!");

  display.clearDisplay();
  display.setTextSize(1);
  display.setTextColor(SSD1306_WHITE);

  display.setCursor(10, 12);
  display.println("PROJECT #1");

  display.setCursor(10, 28);
  display.println("ESP32 OLED WORKS!");

  display.setCursor(10, 44);
  display.println("DSP PROJECT");

  display.display();
}

void loop() {
  // put your main code here, to run repeatedly:

}
