#include <Arduino.h>
#include <ESP_I2S.h>
#include <arduinoFFT.h>

#define I2S_SCK 26
#define I2S_WS  25
#define I2S_SD  33

const uint16_t N = 512;
const double samplingFrequency = 16000.0;

int32_t rawSamples[N * 2];

double realData[N];
double imaginaryData[N];

I2SClass I2S;

ArduinoFFT<double> FFT(
  realData,
  imaginaryData,
  N,
  samplingFrequency
);

void setup() {
  Serial.begin(115200);
  delay(1000);

  Serial.println("Starting real audio FFT...");

  I2S.setPins(I2S_SCK, I2S_WS, -1, I2S_SD);

  if (!I2S.begin(
    I2S_MODE_STD,
    16000,
    I2S_DATA_BIT_WIDTH_32BIT,
    I2S_SLOT_MODE_STEREO
  )) {
    Serial.println("Microphone initialization failed!");
    while (true) {
      delay(1000);
    }
  }

  Serial.println("Microphone ready!");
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

    average += realData[i];
  }

  average /= N;

  for (int i = 0; i < N; i++) {
    realData[i] -= average;
    imaginaryData[i] = 0;
  }

  FFT.windowing(
    FFTWindow::Hamming,
    FFTDirection::Forward
  );

  FFT.compute(FFTDirection::Forward);

  FFT.complexToMagnitude();

  int strongestBin = 0;
  double strongestMagnitude = 0;

  for (int i = 7; i < N / 2; i++) {

    if (realData[i] > strongestMagnitude) {
      strongestMagnitude = realData[i];
      strongestBin = i;
    }
  }

  double dominantFrequency =
    strongestBin * samplingFrequency / N;

  Serial.print("Dominant Frequency: ");
  Serial.print(dominantFrequency);
  Serial.print(" Hz");

  Serial.print(" | Magnitude: ");
  Serial.println(strongestMagnitude);

  delay(100);
}