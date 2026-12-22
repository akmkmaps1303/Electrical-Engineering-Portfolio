#include <Arduino.h>
#include <Wire.h>
#include <ESP_I2S.h>
#include <arduinoFFT.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>
#include <math.h>

#define I2S_SCK 26
#define I2S_WS 25
#define I2S_SD 33

#define SCREEN_WIDTH 128
#define SCREEN_HEIGHT 64

Adafruit_SSD1306 display(
  SCREEN_WIDTH,
  SCREEN_HEIGHT,
  &Wire,
  -1
);

const uint16_t N = 512;
const double SAMPLE_RATE = 16000.0;

int32_t rawSamples[N * 2];

double realData[N];
double imaginaryData[N];

I2SClass I2S;

ArduinoFFT<double> FFT(
  realData,
  imaginaryData,
  N,
  SAMPLE_RATE
);

const int NUM_BANDS = 16;
const double NOISE_THRESHOLD = 2000.0;

const int bandEdges[17] = {
  4, 6, 8, 11,
  14, 18, 23, 30,
  39, 50, 64, 82,
  105, 135, 174, 222, 256
};

float barHeights[NUM_BANDS] = {0};

void setup() {

  Serial.begin(115200);
  delay(1000);

  Wire.begin(21, 22);

  if (!display.begin(
    SSD1306_SWITCHCAPVCC,
    0x3C
  )) {
    Serial.println("OLED initialization failed!");
    while (true) delay(1000);
  }

  display.clearDisplay();
  display.setTextSize(1);
  display.setTextColor(SSD1306_WHITE);

  display.setCursor(0, 0);
  display.println("AUDIO SPECTRUM");
  display.println("INITIALIZING...");
  display.display();

  I2S.setPins(
    I2S_SCK,
    I2S_WS,
    -1,
    I2S_SD
  );

  if (!I2S.begin(
    I2S_MODE_STD,
    16000,
    I2S_DATA_BIT_WIDTH_32BIT,
    I2S_SLOT_MODE_STEREO
  )) {
    Serial.println("Microphone failed!");
    while (true) delay(1000);
  }

  Serial.println("Spectrum analyzer ready!");

  delay(500);
}

void loop() {


  size_t bytesNeeded = sizeof(rawSamples);
  size_t bytesRead = 0;

  while (bytesRead < bytesNeeded) {

    size_t received = I2S.readBytes(
      (char*)rawSamples + bytesRead,
      bytesNeeded - bytesRead
    );

    if (received == 0) {
      Serial.println("Audio read failed!");
      return;
    }

    bytesRead += received;
  }


  double average = 0;

  for (int i = 0; i < N; i++) {

    int32_t sample = rawSamples[i * 2] >> 8;

    realData[i] = sample / 256.0;
    imaginaryData[i] = 0;

    average += realData[i];
  }


  average /= N;

  for (int i = 0; i < N; i++) {
    realData[i] -= average;
  }


  FFT.windowing(
    FFTWindow::Hamming,
    FFTDirection::Forward
  );

  FFT.compute(FFTDirection::Forward);

  FFT.complexToMagnitude();


  int strongestBin = 3;
  double strongestMagnitude = 0;

  for (int i = 3; i < N / 2; i++) {

    if (realData[i] > strongestMagnitude) {
      strongestMagnitude = realData[i];
      strongestBin = i;
    }
  }

  double dominantFrequency =
    strongestBin * SAMPLE_RATE / N;


  double bandMagnitudes[NUM_BANDS];
  double maximumMagnitude = 0;

  for (int band = 0; band < NUM_BANDS; band++) {

    double bandMax = 0;

    for (
      int i = bandEdges[band];
      i < bandEdges[band + 1];
      i++
    ) {

      if (realData[i] > bandMax) {
        bandMax = realData[i];
      }
    }

    bandMagnitudes[band] = bandMax;

    if (bandMax > maximumMagnitude) {
      maximumMagnitude = bandMax;
    }
  }


  display.clearDisplay();

  display.setCursor(0, 0);
  display.setCursor(0, 0);

  if (strongestMagnitude > NOISE_THRESHOLD) {
    display.print("Peak: ");
    display.print(dominantFrequency, 1);
    display.print(" Hz");
  }
  else {
    display.print("Listening...");
  }

  display.drawLine(
    0, 12, 127, 12,
    SSD1306_WHITE
  );

  for (int band = 0; band < NUM_BANDS; band++) {

    float targetHeight = 0;

    if (strongestMagnitude > NOISE_THRESHOLD &&
    maximumMagnitude > 0) {

      double ratio =
      bandMagnitudes[band] / maximumMagnitude;

    if (ratio > 0.08) {
      targetHeight = 42.0 * sqrt(ratio);
    }
  }

    barHeights[band] =
      0.5 * barHeights[band] +
      0.5 * targetHeight;

    int height = (int)barHeights[band];

    if (height > 0) {
      display.fillRect(
        band * 8 + 1,
        64 - height,
        6,
        height,
        SSD1306_WHITE
      );
    }
  }

  display.display();

  Serial.print("Peak frequency: ");
  Serial.println(dominantFrequency);

  Serial.print(" Hz | Peak magnitude: ");
  Serial.println(strongestMagnitude);

  delay(20);
}
