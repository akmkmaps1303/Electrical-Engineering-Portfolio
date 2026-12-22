#include <Arduino.h>
#include <ESP_I2S.h>


#define I2S_SCK 26
#define I2S_WS 25
#define I2S_SD 33

I2SClass I2S;


int32_t samples[256];

void setup() {
  Serial.begin(115200);
  delay(1000);

  Serial.println("Starting microphone test...");

  
  I2S.setPins(I2S_SCK, I2S_WS, -1, I2S_SD);

  
  if (!I2S.begin(
        I2S_MODE_STD,
        16000,
        I2S_DATA_BIT_WIDTH_32BIT,
        I2S_SLOT_MODE_STEREO)) {

    Serial.println("Microphone initialization failed!");

    while (true) {
      delay(1000);
    }
  }

  Serial.println("Microphone initialized!");
  Serial.println("Speak near the microphone.");
}

void loop() {

  size_t bytesRead = I2S.readBytes(
    (char*)samples,
    sizeof(samples)
  );

  int frames = bytesRead / 8;

  if (frames == 0) {
    Serial.println("No microphone data!");
    delay(200);
    return;
  }

  int64_t total = 0;

  for (int i = 0; i < frames; i++) {

    int32_t sample = samples[i * 2] >> 8;

    if (sample < 0) {
      sample = -sample;
    }

    total += sample;
  }

  int32_t soundLevel = total / frames;

  Serial.print("Sound Level: ");
  Serial.println(soundLevel);

  delay(150);
}
