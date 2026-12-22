#include <arduinoFFT.h>

#include <Arduino.h>
#include <arduinoFFT.h>

const uint16_t N = 512;
const double samplingFrequency = 16000.0;

double realData[N];
double imaginaryData[N];

ArduinoFFT<double> FFT(
  realData,
  imaginaryData,
  N,
  samplingFrequency
);

void setup() {
  Serial.begin(115200);
  delay(1500);

  for (int i = 0; i < N; i++) {

    double t = (double)i / samplingFrequency;

    realData[i] =
      1000 * sin(2 * PI * 500 * t) +
       700 * sin(2 * PI * 2000 * t);

    imaginaryData[i] = 0;
  }

  FFT.windowing(FFTWindow::Hamming,
                FFTDirection::Forward);

  FFT.compute(FFTDirection::Forward);
  FFT.complexToMagnitude();

  Serial.print("500 Hz - Bin 16 magnitude: ");
  Serial.println(realData[16]);

  Serial.print("2000 Hz - Bin 64 magnitude: ");
  Serial.println(realData[64]);
}

void loop() {
}
